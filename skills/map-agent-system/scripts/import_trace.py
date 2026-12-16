"""Convert OpenTelemetry GenAI spans or OpenAI/Anthropic request logs into Agent Atlas runs JSON."""
import argparse
import json
from pathlib import Path
import sys


def _parse_otel_attr(attr):
    val = attr.get('value') or {}
    for key in ('stringValue', 'intValue', 'doubleValue', 'boolValue'):
        if key in val:
            return val[key]
    if 'arrayValue' in val:
        return [_parse_otel_attr({'value': v}) for v in val['arrayValue'].get('values', [])]
    return val


def _extract_otel_requests(data, default_step, step_map):
    requests = []
    for res in data.get('resourceSpans', []):
        for scope in res.get('scopeSpans', []):
            for span in scope.get('spans', []):
                attrs = {a['key']: _parse_otel_attr(a) for a in span.get('attributes', []) if 'key' in a}
                messages = []
                # Support gen_ai.input.messages (JSON string) or standard span events.
                raw_in = attrs.get('gen_ai.input.messages') or attrs.get('llm.input_messages')
                if isinstance(raw_in, str):
                    try:
                        parsed = json.loads(raw_in)
                        if isinstance(parsed, list):
                            messages.extend(parsed)
                    except json.JSONDecodeError:
                        pass
                if not messages:
                    for ev in span.get('events', []):
                        ev_name = ev.get('name', '')
                        ev_attrs = {a['key']: _parse_otel_attr(a) for a in ev.get('attributes', []) if 'key' in a}
                        if ev_name in ('gen_ai.system.message', 'gen_ai.user.message', 'gen_ai.assistant.message', 'gen_ai.tool.message'):
                            role = ev_name.split('.')[1]
                            content = ev_attrs.get('content') or ev_attrs.get('gen_ai.prompt') or ''
                            messages.append({'role': role, 'content': content})
                if not messages:
                    continue
                usage = {}
                in_tok = attrs.get('gen_ai.usage.input_tokens') or attrs.get('gen_ai.usage.prompt_tokens')
                out_tok = attrs.get('gen_ai.usage.output_tokens') or attrs.get('gen_ai.usage.completion_tokens')
                if in_tok is not None:
                    try:
                        usage['input_tokens'] = int(in_tok)
                    except (TypeError, ValueError):
                        pass
                if out_tok is not None:
                    try:
                        usage['output_tokens'] = int(out_tok)
                    except (TypeError, ValueError):
                        pass
                span_name = span.get('name', '')
                step_id = step_map.get(span_name) or attrs.get('atlas.step_id') or default_step
                req = {
                    'id': span.get('spanId') or f'req-{len(requests) + 1}',
                    'stepId': step_id,
                    'messages': messages,
                }
                if usage:
                    req['usage'] = usage
                requests.append(req)
    return requests


def _normalize_api_entry(entry, default_step, step_map, idx):
    messages = []
    if isinstance(entry.get('system'), str):
        messages.append({'role': 'system', 'content': entry['system']})
    elif isinstance(entry.get('system'), list):
        messages.append({'role': 'system', 'content': entry['system']})
    for m in entry.get('messages', []):
        if isinstance(m, dict) and 'role' in m and ('content' in m or 'tool_calls' in m):
            messages.append(m)
    if not messages:
        return None
    raw_step = entry.get('stepId') or entry.get('step') or entry.get('name') or ''
    step_id = step_map.get(raw_step, raw_step) if raw_step else default_step
    req = {
        'id': str(entry.get('id') or f'req-{idx + 1}'),
        'stepId': step_id,
        'messages': messages,
    }
    if entry.get('tools') is not None:
        req['tools'] = entry['tools']
    if isinstance(entry.get('usage'), dict):
        req['usage'] = entry['usage']
    if entry.get('roleId'):
        req['roleId'] = entry['roleId']
    return req


def convert_trace(raw_text, model_doc, run_id='imported-run', role_id=None, scenario_id=None,
                  default_step=None, step_map=None, complete=True):
    step_map = step_map or {}
    scenarios = model_doc['scenarios']
    scenario = next((s for s in scenarios if s['id'] == scenario_id), scenarios[0])
    chosen_scenario = scenario['id']
    chosen_role = role_id or (scenario.get('roles') or [model_doc['roles'][0]['id']])[0]
    req_steps = [r['step'] for r in model_doc['requests']]
    chosen_step = default_step or next((s for s in scenario['steps'] if s in req_steps), scenario['steps'][0])

    stripped = raw_text.strip()
    if not stripped:
        raise ValueError('输入轨迹文件为空')

    requests = []
    if stripped.startswith('{'):
        try:
            data = json.loads(stripped)
        except json.JSONDecodeError:
            data = None
        if isinstance(data, dict) and 'resourceSpans' in data:
            requests = _extract_otel_requests(data, chosen_step, step_map)
        elif isinstance(data, dict) and 'messages' in data:
            item = _normalize_api_entry(data, chosen_step, step_map, 0)
            if item:
                requests.append(item)
        elif isinstance(data, dict) and isinstance(data.get('requests'), list):
            for idx, entry in enumerate(data['requests']):
                item = _normalize_api_entry(entry, chosen_step, step_map, idx)
                if item:
                    requests.append(item)
        else:
            # Fallback to JSONL
            for idx, line in enumerate(stripped.splitlines()):
                line = line.strip()
                if not line:
                    continue
                item = _normalize_api_entry(json.loads(line), chosen_step, step_map, idx)
                if item:
                    requests.append(item)
    elif stripped.startswith('['):
        arr = json.loads(stripped)
        if arr and isinstance(arr[0], dict) and 'role' in arr[0] and ('content' in arr[0] or 'tool_calls' in arr[0]):
            requests.append({'id': 'req-1', 'stepId': chosen_step, 'messages': arr})
        else:
            for idx, entry in enumerate(arr):
                if isinstance(entry, dict):
                    item = _normalize_api_entry(entry, chosen_step, step_map, idx)
                    if item:
                        requests.append(item)
    else:
        raise ValueError('无法识别的输入格式，请提供 OTLP JSON、OpenAI/Anthropic JSON 或 JSONL')

    if not requests:
        raise ValueError('未从输入文件中提取到任何模型请求消息')

    return {
        'revision': model_doc['project']['revision'],
        'runs': [{
            'id': run_id,
            'roleId': chosen_role,
            'scenarioId': chosen_scenario,
            'complete': bool(complete),
            'requests': requests,
        }],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('trace', type=Path, help='Path to OTLP JSON, OpenAI/Anthropic JSON, or JSONL log')
    parser.add_argument('--model', type=Path, required=True, help='Target agent-atlas.json model')
    parser.add_argument('-o', '--output', type=Path, default=Path('runs.json'))
    parser.add_argument('--run-id', default='imported-run')
    parser.add_argument('--role', default=None, help='Override run.roleId')
    parser.add_argument('--scenario', default=None, help='Override run.scenarioId')
    parser.add_argument('--step', default=None, help='Default stepId for unmapped spans/entries')
    parser.add_argument('--step-map', action='append', default=[],
                        help='Map span/entry name to atlas stepId, format: span_name=step_id')
    parser.add_argument('--incomplete', action='store_true', help='Mark run as complete=false')
    args = parser.parse_args()

    step_map = {}
    for pair in args.step_map:
        if '=' not in pair:
            parser.error(f'Invalid --step-map value: {pair} (expected name=step_id)')
        k, v = pair.split('=', 1)
        step_map[k] = v

    model_doc = json.loads(args.model.read_text(encoding='utf-8-sig'))
    raw_text = args.trace.read_text(encoding='utf-8-sig')
    result = convert_trace(
        raw_text,
        model_doc,
        run_id=args.run_id,
        role_id=args.role,
        scenario_id=args.scenario,
        default_step=args.step,
        step_map=step_map,
        complete=not args.incomplete,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(f"{args.output} ({len(result['runs'][0]['requests'])} requests)")


if __name__ == '__main__':
    main()

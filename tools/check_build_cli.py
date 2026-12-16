"""Regression tests for build.py (--repo, --hydrate, --lint, --strict-secrets) and import_trace.py."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / 'skills' / 'map-agent-system' / 'scripts' / 'build.py'
IMPORT_TRACE = ROOT / 'skills' / 'map-agent-system' / 'scripts' / 'import_trace.py'


def run_cmd(*args, expect_ok=True):
    proc = subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True)
    if expect_ok and proc.returncode != 0:
        raise AssertionError(f'Command failed: {args}\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}')
    if not expect_ok and proc.returncode == 0:
        raise AssertionError(f'Command unexpectedly succeeded: {args}\nSTDOUT:\n{proc.stdout}')
    return proc


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        repo = tmp_path / 'sample-repo'
        (repo / 'src').mkdir(parents=True)
        (repo / 'src' / 'agent.py').write_text(
            'def run(task):\n    prompt = f"Solve: {task}"\n    return call_llm(prompt)\n',
            encoding='utf-8',
        )

        model = {
            'schemaVersion': 'agent-atlas/2',
            'project': {
                'name': 'SampleAgent',
                'revision': 'local-test',
                'scope': 'unit test',
                'analyzedAt': '2026-12-16',
                'skillVersion': '0.4.0',
            },
            'roles': [{'id': 'worker', 'name': '执行者', 'mission': '执行任务', 'source': 'entry'}],
            'steps': [{'id': 'call', 'label': '调用', 'action': '调用模型', 'actor': 'worker', 'refs': ['entry']}],
            'scenarios': [{'id': 'main', 'label': '主路径', 'steps': ['call']}],
            'requests': [{
                'step': 'call',
                'role': 'worker',
                'systemKind': 'template',
                'system': 'You are a worker.',
                'segments': [{'key': 'task', 'title': '任务', 'kind': 'input', 'source': 'entry'}],
            }],
            'sources': {
                'entry': {'path': 'src/agent.py', 'line': 1, 'end': 3},
            },
        }
        model_file = tmp_path / 'atlas.json'
        model_file.write_text(json.dumps(model, ensure_ascii=False, indent=2), encoding='utf-8')

        # 1. Lint + hydrate + write-json
        proc = run_cmd(BUILD, model_file, '--repo', repo, '--hydrate', '--write-json', '--lint', '--json-report')
        rep = json.loads(proc.stdout)
        assert rep['ok'] is True
        assert rep['models'][0]['hydrated'] == 1
        hydrated = json.loads(model_file.read_text(encoding='utf-8'))
        assert 'return call_llm(prompt)' in hydrated['sources']['entry']['text']

        # 2. Drift detection fails cleanly when text does not match repo
        bad_model = json.loads(json.dumps(hydrated))
        bad_model['sources']['entry']['text'] = 'hallucinated code()'
        bad_file = tmp_path / 'bad.json'
        bad_file.write_text(json.dumps(bad_model), encoding='utf-8')
        proc = run_cmd(BUILD, bad_file, '--repo', repo, '--lint', expect_ok=False)
        assert '内嵌原文与 src/agent.py:1-3 不一致' in proc.stderr

        # 3. Secret detection blocks when --strict-secrets is set
        secret_model = json.loads(json.dumps(hydrated))
        secret_model['requests'][0]['system'] = 'Use key sk-proj-abcdefghijklmnopqrstuvwxyz123456'
        secret_file = tmp_path / 'secret.json'
        secret_file.write_text(json.dumps(secret_model), encoding='utf-8')
        proc = run_cmd(BUILD, secret_file, '--lint', '--strict-secrets', expect_ok=False)
        assert '疑似敏感信息' in proc.stderr

        # 4. OTLP trace import produces valid runs.json
        otlp = {
            'resourceSpans': [{
                'scopeSpans': [{
                    'spans': [{
                        'spanId': 'sp-1',
                        'name': 'llm.worker',
                        'attributes': [
                            {'key': 'gen_ai.usage.input_tokens', 'value': {'intValue': 42}},
                        ],
                        'events': [
                            {'name': 'gen_ai.system.message', 'attributes': [{'key': 'content', 'value': {'stringValue': 'You are a worker.'}}]},
                            {'name': 'gen_ai.user.message', 'attributes': [{'key': 'content', 'value': {'stringValue': 'Solve: 2+2'}}]},
                        ],
                    }],
                }],
            }],
        }
        otlp_file = tmp_path / 'otlp.json'
        otlp_file.write_text(json.dumps(otlp), encoding='utf-8')
        runs_out = tmp_path / 'runs.json'
        run_cmd(IMPORT_TRACE, otlp_file, '--model', model_file, '--step-map', 'llm.worker=call', '-o', runs_out)
        runs = json.loads(runs_out.read_text(encoding='utf-8'))
        assert runs['revision'] == 'local-test'
        assert len(runs['runs']) == 1
        assert runs['runs'][0]['requests'][0]['usage']['input_tokens'] == 42
        assert len(runs['runs'][0]['requests'][0]['messages']) == 2

    print('Build CLI & Trace Importer OK: repo verification, hydration, secret scan, and OTLP conversion passed.')


if __name__ == '__main__':
    main()

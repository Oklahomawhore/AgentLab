"""Package, verify, and hydrate a local Agent Atlas JSON document without executing target code."""
import argparse
import json
from pathlib import Path
import re
import sys

SLOT = '<script id="atlas" type="application/json">null</script>'
ASSETS = Path(__file__).resolve().parent.parent / 'assets'
IDENT_RE = re.compile(r'^[a-zA-Z_0-9][a-zA-Z0-9_.:-]*$')
BAD_KEYS = {'constructor', '__proto__', 'prototype'}
UNSAFE_PATH_CHARS = re.compile(r'[\\:\x00-\x1f\x7f]')

# Conservative secret patterns to guard against accidental leakage into shareable HTML.
SECRET_PATTERNS = (
    ('OpenAI / Stripe-style key', re.compile(r'\bsk-(?:proj-|live-|test-)?[A-Za-z0-9_-]{20,}\b')),
    ('Anthropic API key', re.compile(r'\bsk-ant-[A-Za-z0-9_-]{20,}\b')),
    ('GitHub token', re.compile(r'\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b')),
    ('AWS access key', re.compile(r'\bAKIA[0-9A-Z]{16}\b')),
    ('Private key block', re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----')),
    ('Bearer token literal', re.compile(r'Bearer\s+[A-Za-z0-9._-]{32,}')),
)


def _ok(cond, detail):
    if not cond:
        raise ValueError(f'数据格式错误 · {detail}')


def _is_ident(value):
    return isinstance(value, str) and bool(IDENT_RE.match(value)) and value not in BAD_KEYS


def _is_coord(value):
    return isinstance(value, int) and not isinstance(value, bool) and 1 <= value <= 2147483647


def _safe_path(value):
    if not isinstance(value, str) or UNSAFE_PATH_CHARS.search(value):
        return False
    return all(seg and seg not in ('.', '..') and not seg.endswith(('.', ' ')) for seg in value.split('/'))


def _obj(value, label):
    _ok(isinstance(value, dict), label)
    return value


def _arr(value, label):
    _ok(isinstance(value, list), label)
    return value


def _req_str(value, label):
    _ok(isinstance(value, str) and bool(value), label)
    return value


def _context_keys(req, ref):
    keys = {'system'} if req.get('system') or req.get('systemSource') else set()
    _ok(req.get('coverage', 'partial') in ('partial', 'complete'), '请求覆盖范围')
    _ok(req.get('systemKind', 'unknown') in ('template', 'summary', 'unknown'), '系统提示词类型')
    for seg in req['segments']:
        if 'key' in seg:
            key = seg['key']
            _ok(_is_ident(key) and key != 'system' and key not in keys, '分区标识无效或重复')
            keys.add(key)
        for part in (seg, *seg.get('overrides', {}).values()):
            if 'tokens' in part:
                n = part['tokens']
                _ok(type(n) is int and 0 <= n <= 9007199254740991, '分区 token 量')
            if 'condition' in part:
                _req_str(part['condition'], '分区条件')
    for change in _arr(req.get('contextChanges', []), 'contextChanges'):
        _obj(change, '上下文变化')
        _ok(change.get('op') in ('keep', 'compress', 'truncate', 'drop', 'filter', 'derive'), '变化操作')
        _req_str(change.get('title'), '变化标题')
        _req_str(change.get('detail'), '变化说明')
        ref(change.get('source'))
        _ok(change.get('phase', 'input') in ('input', 'output'), '变化时机')
        if 'to' in change:
            _ok(change['op'] != 'drop' and _is_ident(change['to']) and change['to'] in keys, '目标分区')
        if 'from' in change:
            ids = _arr(change['from'], '来源分区')
            _ok(ids and all(_is_ident(x) for x in ids) and len(ids) == len(set(ids)), '来源分区')
    return keys


def _validate_context(doc, ref):
    # Resolve inputs in path order, not in declaration order.
    lookup = {(r.get('role'), r['step']): r for r in doc['requests']}
    keys = {id(r): _context_keys(r, ref) for r in doc['requests']}
    actors = {s['id']: s.get('actor') for s in doc['steps']}
    for path in doc['scenarios']:
        roles = [None] if any(actors.values()) else path.get('roles') or [a['id'] for a in doc['roles']]
        for role in roles:
            previous, frames = None, {}
            for step in path['steps']:
                req = lookup.get((actors[step] or role, step)) or lookup.get((None, step))
                if not req:
                    continue
                base = req.get('baseStep', previous)
                _ok(base is None or (_is_ident(base) and base in frames), '比较基准应为当前轨迹的较早请求')
                for event in req.get('contextChanges', []):
                    _ok(all(k in frames.get(base, ()) for k in event.get('from', [])), '找不到上次请求的来源分区')
                previous, frames[step] = step, keys[id(req)]


def validate_document(doc):
    """Validate structure, IDs, paths, and cross-references using only stdlib."""
    _obj(doc, '文档')
    _ok(doc.get('schemaVersion') == 'agent-atlas/2', 'Expected agent-atlas/2')
    proj = _obj(doc.get('project'), 'project')
    _req_str(proj.get('name'), 'project.name')
    _req_str(proj.get('revision'), 'project.revision')
    for field in ('scope', 'analyzedAt', 'skillVersion'):
        _ok(isinstance(proj.get(field), str), f'project.{field}')

    sources = _obj(doc.get('sources'), 'sources')

    def ref(key):
        _ok(_is_ident(key) and key in sources, f'未知原文 {key}')

    for key, src in sources.items():
        _obj(src, f'源码引用 {key}')
        _ok(
            _is_ident(key)
            and _safe_path(src.get('path'))
            and _is_coord(src.get('line'))
            and _is_coord(src.get('column', 1))
            and ('end' not in src or (_is_coord(src['end']) and src['end'] >= src['line'])),
            f'源码引用 {key}',
        )
        if 'text' in src:
            _ok(isinstance(src['text'], str), '原文应为文本')

    def collect_ids(items, name):
        seq = _arr(items, name)
        _ok(len(seq) > 0, f'{name} 不能为空')
        keys = [_obj(item, name).get('id') for item in seq]
        _ok(all(_is_ident(k) for k in keys) and len(set(keys)) == len(keys), f'{name} ID 无效或重复')
        return set(keys)

    roles = collect_ids(doc.get('roles'), 'roles')
    steps = collect_ids(doc.get('steps'), 'steps')
    collect_ids(doc.get('scenarios'), 'scenarios')

    for role in doc['roles']:
        _req_str(role.get('name'), '角色名称')
        _req_str(role.get('mission'), '角色职责')
        if role.get('source'):
            ref(role['source'])

    for step in doc['steps']:
        _req_str(step.get('label'), '步骤标签')
        _req_str(step.get('action'), '步骤动作')
        for src_id in step.get('refs') or []:
            ref(src_id)

    used_requests = set()
    for req in _arr(doc.get('requests'), 'requests'):
        _obj(req, 'requests')
        _ok(req.get('step') in steps, '请求没有对应步骤')
        if req.get('role'):
            _ok(req['role'] in roles, '请求角色')
        pair = (req.get('role'), req['step'])
        _ok(pair not in used_requests, '重复请求定义')
        used_requests.add(pair)
        if req.get('systemSource'):
            ref(req['systemSource'])
        if req.get('userSource'):
            ref(req['userSource'])
        for seg in _arr(req.get('segments'), 'segments'):
            _obj(seg, 'segments')
            _req_str(seg.get('title'), '分区名')
            if seg.get('source'):
                ref(seg['source'])
            for src_id in seg.get('extra') or []:
                ref(src_id)
            for role_id, over in _obj(seg.get('overrides', {}), 'overrides').items():
                _obj(over, f'override {role_id}')
                _ok(role_id in roles, '分区角色')
                if over.get('source'):
                    ref(over['source'])
                for src_id in over.get('extra') or []:
                    ref(src_id)

    for scenario in doc['scenarios']:
        _req_str(scenario.get('label'), '轨迹标签')
        sc_steps = _arr(scenario.get('steps'), '轨迹步骤')
        _ok(len(sc_steps) > 0 and all(s in steps for s in sc_steps), '轨迹步骤')
        for row in _arr(scenario.get('events', []), 'events'):
            _obj(row, '时序事件')
            _ok(
                row.get('step') in sc_steps
                and row.get('from') in (0, 1, 2, 3)
                and row.get('to') in (0, 1, 2, 3)
                and row.get('kind') in ('control', 'data', 'memory', 'async')
                and isinstance(row.get('label'), str)
                and bool(row.get('label')),
                '时序事件',
            )

    for role in doc['roles']:
        _ok(any(not s.get('roles') or role['id'] in s['roles'] for s in doc['scenarios']), f"没有适用轨迹 {role['id']}")

    for group in ('tools', 'skills', 'memory', 'transfers', 'scenarios'):
        for item in _arr(doc.get(group, []), group):
            _obj(item, group)
            if group == 'tools':
                _req_str(item.get('name'), '工具名称')
            elif group == 'skills':
                _req_str(item.get('name'), '技能名称')
                _req_str(item.get('status'), '技能状态')
                ref(item.get('source'))
            elif group == 'memory':
                _ok(_is_ident(item.get('id')), '记忆 ID')
                _req_str(item.get('label'), '记忆名称')
                _req_str(item.get('kind'), '记忆类型')
                _req_str(item.get('scope'), '记忆范围')
            elif group == 'transfers':
                _req_str(item.get('title'), '传递标题')
                _req_str(item.get('detail'), '传递说明')
                if item.get('from'):
                    _ok(item['from'] in roles, '传递来源角色')
                if item.get('to'):
                    _ok(item['to'] in roles, '传递目标角色')
            if item.get('roles') is not None:
                _ok(isinstance(item['roles'], list) and all(r in roles for r in item['roles']), '角色范围')
            for field in ('source', 'reader', 'writer', 'implementation', 'instructions', 'activation'):
                if item.get(field):
                    ref(item[field])
            if 'entries' in item and item['entries'] is not None:
                for rec in _arr(item['entries'], 'entries'):
                    _obj(rec, '记忆条目')
                    _ok(isinstance(rec.get('key'), str) and 'content' in rec, '记忆条目')
                    if rec.get('source'):
                        ref(rec['source'])

    for src_id in doc.get('evidence') or []:
        ref(src_id)

    arch = _obj(doc['architecture'], 'architecture') if doc.get('architecture') is not None else {}
    if arch.get('hub'):
        _ok(arch['hub'] in roles, '中心角色')
    if arch.get('shared') is not None:
        shared = _obj(arch['shared'], 'shared')
        _req_str(shared.get('title'), '共享区标题')
        fields = _arr(shared.get('fields'), '共享区')
        _ok(all(isinstance(row, list) and len(row) >= 2 and all(isinstance(v, str) for v in row)
                for row in fields), '共享区字段')
        for key in ('source', 'readSource', 'writeSource'):
            if key in shared:
                ref(shared[key])
        for key in ('readLabel', 'writeLabel'):
            if key in shared:
                _req_str(shared[key], '共享区读写说明')
    if arch.get('links') is not None:
        for link in _arr(arch['links'], 'links'):
            _obj(link, 'links')
            _ok(link.get('from') in roles and link.get('to') in roles, '架构连线角色')
            _req_str(link.get('label'), '架构连线标签')
    if doc.get('lanes') is not None:
        lanes = _arr(doc['lanes'], '泳道')
        _ok(len(lanes) == 4 and all(isinstance(r, list) and len(r) >= 3 for r in lanes), '泳道')
    _validate_context(doc, ref)


def scan_secrets(doc):
    """Scan embedded text fields for likely secret literals and return warning dicts."""
    findings = []

    def inspect_text(location, text):
        if not isinstance(text, str) or not text:
            return
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                findings.append({'location': location, 'kind': label})

    for key, src in (doc.get('sources') or {}).items():
        if isinstance(src, dict):
            inspect_text(f'sources.{key}.text', src.get('text'))
    for idx, req in enumerate(doc.get('requests') or []):
        if not isinstance(req, dict):
            continue
        inspect_text(f'requests[{idx}].system', req.get('system'))
        inspect_text(f'requests[{idx}].user', req.get('user'))
        for s_idx, seg in enumerate(req.get('segments') or []):
            if isinstance(seg, dict):
                inspect_text(f'requests[{idx}].segments[{s_idx}].raw', seg.get('raw'))
    return findings


def verify_and_hydrate_sources(doc, repo_root, hydrate=False):
    """Verify every source path/line/text against a local checkout; optionally hydrate missing text."""
    root = Path(repo_root).resolve()
    if not root.is_dir():
        raise ValueError(f'仓库目录不存在 · {root}')
    errors = []
    hydrated = 0
    file_cache = {}
    for key, src in doc.get('sources', {}).items():
        rel = src['path']
        target = (root / rel).resolve()
        try:
            target.relative_to(root)
        except ValueError:
            errors.append(f'sources.{key}: 路径越界 ({rel})')
            continue
        if not target.is_file():
            errors.append(f'sources.{key}: 找不到文件 ({rel})')
            continue
        if target not in file_cache:
            try:
                raw = target.read_text(encoding='utf-8')
            except UnicodeDecodeError:
                raw = target.read_text(encoding='utf-8', errors='replace')
            file_cache[target] = (raw, raw.splitlines())
        raw, lines = file_cache[target]
        start = src['line']
        end = src.get('end', start)
        if start < 1 or end > len(lines):
            errors.append(f'sources.{key}: 行号越界 ({rel}:{start}-{end}, 文件共 {len(lines)} 行)')
            continue
        excerpt = raw if rel.endswith('/SKILL.md') and start == 1 and end == len(lines) else '\n'.join(lines[start - 1:end])
        if 'text' in src and src['text'] is not None:
            expected = raw if rel.endswith('/SKILL.md') and src['text'] == raw else excerpt
            if src['text'].replace('\r\n', '\n') != expected.replace('\r\n', '\n'):
                errors.append(
                    f'sources.{key}: 内嵌原文与 {rel}:{start}-{end} 不一致'
                    '（请核对行号，或使用 --hydrate 自动回填原文）'
                )
        elif hydrate:
            src['text'] = excerpt
            hydrated += 1
    return errors, hydrated


def package(document, viewer, others=()):
    documents = [document, *others]
    for d in documents:
        validate_document(d)
        actors = {step['id']: step.get('actor') for step in d['steps']}
        if any(actors.values()):
            roles = {role['id'] for role in d['roles']}
            _ok(all(actor in roles for actor in actors.values()), '步骤角色')
            _ok(all(not c.get('roles') for c in d['scenarios']), '带角色的步骤应使用共享轨迹')
            _ok({actors[s] for c in d['scenarios'] for s in c['steps']} == roles, '角色没有对应步骤')
            _ok(all(not r.get('role') or actors[r['step']] == r['role'] for r in d['requests']), '请求与步骤角色不同')
        for link in (d.get('architecture') or {}).get('links', []):
            _ok(link.get('kind', 'control') in ('control', 'data', 'memory', 'async', 'conditional'), '角色连接类型')
    if others:
        slugs = [d['project'].get('slug', f'project-{i+1}') for i, d in enumerate(documents)]
        if len(slugs) != len(set(slugs)):
            raise ValueError('Duplicate project slug in comparison')
        document = {'catalog': documents}
    if viewer.count(SLOT) != 1:
        raise ValueError('Unexpected viewer template')
    # Non-executable data block. Never interpolate raw HTML or script end tags.
    text = json.dumps(document, ensure_ascii=False, allow_nan=False, separators=(',', ':'))
    text = text.replace('<', r'\u003c').replace('>', r'\u003e').replace('&', r'\u0026')
    return viewer.replace(SLOT, SLOT.replace('>null<', '>' + text + '<'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model', type=Path)
    parser.add_argument('--compare', type=Path, nargs='+', default=[],
                        help='Package more Atlas models in the same offline page')
    parser.add_argument('-o', '--output', type=Path, default=Path('index.html'))
    parser.add_argument('--check-schema', action='store_true',
                        help='Use the optional jsonschema library before packaging')
    parser.add_argument('--repo', type=Path, default=None,
                        help='Verify sources paths, line bounds, and embedded excerpts against a local checkout')
    parser.add_argument('--hydrate', action='store_true',
                        help='Populate missing sources[].text from --repo (prevents transcription drift)')
    parser.add_argument('--write-json', action='store_true',
                        help='Write hydrated JSON back to the input model file when used with --hydrate')
    parser.add_argument('--lint', action='store_true',
                        help='Validate only without writing HTML output')
    parser.add_argument('--strict-secrets', action='store_true',
                        help='Fail if potential API keys or private keys are detected in embedded text')
    parser.add_argument('--json-report', action='store_true',
                        help='Emit machine-readable lint/build summary to stdout')
    args = parser.parse_args()

    if args.hydrate and not args.repo:
        parser.error('--hydrate requires --repo <path>')
    if args.write_json and not args.hydrate:
        parser.error('--write-json requires --hydrate')

    viewer = ASSETS / 'viewer.html'
    paths = [args.model, *args.compare]
    if not args.lint:
        if args.output.suffix.lower() != '.html' or args.output.resolve() in {p.resolve() for p in [*paths, viewer]}:
            parser.error('Use a separate HTML output path')

    docs = [json.loads(p.read_text(encoding='utf-8-sig')) for p in paths]
    if args.check_schema:
        from jsonschema import Draft202012Validator
        schema = json.loads((ASSETS / 'atlas.schema.json').read_text(encoding='utf-8'))
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        for doc in docs:
            validator.validate(doc)

    report = {'ok': True, 'models': [], 'warnings': [], 'errors': []}
    for path, doc in zip(paths, docs):
        validate_document(doc)
        hydrated_count = 0
        if args.repo:
            repo_errors, hydrated_count = verify_and_hydrate_sources(doc, args.repo, hydrate=args.hydrate)
            if repo_errors:
                report['errors'].extend(f'{path.name}: {err}' for err in repo_errors)
            if args.write_json and hydrated_count:
                path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
        secret_hits = scan_secrets(doc)
        for hit in secret_hits:
            msg = f"{path.name}: 检测到疑似敏感信息 ({hit['kind']}) 位于 {hit['location']}"
            if args.strict_secrets:
                report['errors'].append(msg)
            else:
                report['warnings'].append(msg)
        report['models'].append({
            'file': str(path),
            'project': doc['project']['name'],
            'roles': len(doc['roles']),
            'steps': len(doc['steps']),
            'requests': len(doc['requests']),
            'sources': len(doc['sources']),
            'hydrated': hydrated_count,
        })

    if report['errors']:
        report['ok'] = False
        if args.json_report:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            for err in report['errors']:
                print(f'ERROR: {err}', file=sys.stderr)
        sys.exit(1)

    if not args.lint:
        html = package(docs[0], viewer.read_text(encoding='utf-8'), docs[1:])
        args.output.parent.mkdir(exist_ok=True, parents=True)
        args.output.write_text(html, encoding='utf-8', newline='\n')
        report['output'] = str(args.output)

    if args.json_report:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for warn in report['warnings']:
            print(f'WARNING: {warn}', file=sys.stderr)
        if args.lint:
            summary = ', '.join(f"{m['project']} ({m['roles']} roles, {m['sources']} sources)" for m in report['models'])
            print(f'OK: {summary}')
        else:
            print(args.output)


if __name__ == '__main__':
    main()

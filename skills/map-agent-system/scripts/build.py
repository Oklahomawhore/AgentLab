"""Package a local Agent Atlas JSON document without executing target code."""
import argparse
import json
from pathlib import Path

SLOT = '<script id="atlas" type="application/json">null</script>'
ASSETS = Path(__file__).resolve().parent.parent / 'assets'


def package(document, viewer):
    if document.get('schemaVersion') != 'agent-atlas/2':
        raise ValueError('Expected agent-atlas/2')
    if viewer.count(SLOT) != 1:
        raise ValueError('Unexpected viewer template')
    # Non-executable data block. Never interpolate raw HTML or script end tags.
    text = json.dumps(document, ensure_ascii=False, allow_nan=False, separators=(',', ':'))
    text = text.replace('<', r'\u003c').replace('>', r'\u003e').replace('&', r'\u0026')
    return viewer.replace(SLOT, SLOT.replace('>null<', '>' + text + '<'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model', type=Path)
    parser.add_argument('-o', '--output', type=Path, default=Path('index.html'))
    parser.add_argument('--check-schema', action='store_true',
                        help='Use the optional jsonschema library before packaging')
    args = parser.parse_args()
    viewer = ASSETS / 'viewer.html'
    if args.output.suffix.lower() != '.html' or args.output.resolve() in (args.model.resolve(), viewer.resolve()):
        parser.error('Use a separate HTML output path')
    doc = json.loads(args.model.read_text(encoding='utf-8-sig'))
    if args.check_schema:
        from jsonschema import Draft202012Validator
        schema = json.loads((ASSETS / 'atlas.schema.json').read_text(encoding='utf-8'))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(doc)
    html = package(doc, viewer.read_text(encoding='utf-8'))
    args.output.parent.mkdir(exist_ok=True, parents=True)
    args.output.write_text(html, encoding='utf-8', newline='\n')
    print(args.output)


if __name__ == '__main__':
    main()

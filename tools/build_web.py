"""Inline fonts + pixel layers into a single portable HTML page."""
from pathlib import Path
import base64, json

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets'

def b64(path):
    return base64.b64encode(Path(path).read_bytes()).decode('ascii')

def main():
    template = (ROOT / 'tools' / 'web-template.html').read_text(encoding='utf-8')
    meta = json.loads((ASSETS / 'musk-scene.json').read_text(encoding='utf-8'))
    replacements = {
        '__FONT_REGULAR__': b64(ASSETS / 'fonts' / 'Silkscreen-Regular.ttf'),
        '__FONT_BOLD__': b64(ASSETS / 'fonts' / 'Silkscreen-Bold.ttf'),
        '__BG_PNG__': 'data:image/png;base64,' + b64(ASSETS / 'musk-bg-80x90.png'),
        '__SUBJECT_PNG__': 'data:image/png;base64,' + b64(ASSETS / 'musk-subject.png'),
        '__ROCKET_PNG__': 'data:image/png;base64,' + b64(ASSETS / 'musk-rocket.png'),
        '__META_JSON__': json.dumps(meta, ensure_ascii=False, separators=(',', ':')),
    }
    html = template
    for key, value in replacements.items():
        if key not in html:
            raise SystemExit('missing placeholder ' + key)
        html = html.replace(key, value)
    out = ROOT / 'index.html'
    out.write_text(html, encoding='utf-8')
    print('wrote', out, out.stat().st_size, 'bytes')

if __name__ == '__main__':
    main()

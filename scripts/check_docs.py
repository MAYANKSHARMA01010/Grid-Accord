#!/usr/bin/env python3
"""Check local inline Markdown destinations in tracked repository documentation.

Skips fenced examples, external URLs and same-page anchors. Does not validate
remote URLs, heading anchors or reference-style links. Preserved upstream
SOURCE_* documents are excluded because their links describe upstream layouts.
"""
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


def main():
    tracked = subprocess.check_output(['git', 'ls-files', '--cached', '--others', '--exclude-standard'], cwd=ROOT, text=True).splitlines()
    files = sorted({ROOT / name for name in tracked if name.endswith('.md') and not Path(name).name.startswith('SOURCE_') and (ROOT / name).is_file()})
    errors = []
    count = 0
    pattern = re.compile(r'!?\[[^\]\n]*\]\(\s*(<[^>]+>|[^\s)]+)(?:\s+"[^"\n]*")?\s*\)')
    for file in files:
        fence = None
        for number, line in enumerate(file.read_text(encoding='utf-8').splitlines(), 1):
            marker = re.match(r'^\s*(`{3,}|~{3,})', line)
            if marker:
                token = marker.group(1)
                if fence is None:
                    fence = token[0]
                elif fence == token[0]:
                    fence = None
                continue
            if fence:
                continue
            for match in pattern.finditer(line):
                raw = match.group(1).strip('<>')
                parsed = urlsplit(raw)
                if parsed.scheme or parsed.netloc or not parsed.path:
                    continue
                path = unquote(parsed.path)
                # Site-absolute URLs are runtime routes, not repository links.
                if path.startswith('/'):
                    continue
                count += 1
                target = file.parent / path
                if not target.exists():
                    errors.append(f'{file.relative_to(ROOT)}:{number}: missing {raw}')
    for error in errors:
        print(error, file=sys.stderr)
    print(f'Checked {count} local destinations in {len(files)} Markdown files; {len(errors)} missing.')
    return bool(errors)


if __name__ == '__main__':
    sys.exit(main())

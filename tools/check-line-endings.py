#!/usr/bin/env python3
"""Check that every tracked text file uses the line ending set in .editorconfig.

Only the end_of_line property and the glob syntax used in this repository's
.editorconfig ("*", "**", "{a,b}") are supported.
"""

import re
import subprocess
import sys
from pathlib import Path


def glob_to_regex(pattern):
    if '/' in pattern:
        pattern = pattern.lstrip('/')
        prefix = ''
    else:
        prefix = '(?:.*/)?'
    out = []
    i = 0
    while i < len(pattern):
        c = pattern[i]
        if pattern.startswith('**', i):
            out.append('.*')
            i += 2
            continue
        if c == '*':
            out.append('[^/]*')
        elif c == '?':
            out.append('[^/]')
        elif c == '{':
            end = pattern.index('}', i)
            out.append('(?:' + '|'.join(re.escape(s) for s in pattern[i + 1:end].split(',')) + ')')
            i = end
        else:
            out.append(re.escape(c))
        i += 1
    return re.compile(prefix + ''.join(out) + '$')


def load_rules(path):
    rules = []
    section = None
    for line in path.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line or line[0] in '#;':
            continue
        if line.startswith('[') and line.endswith(']'):
            section = glob_to_regex(line[1:-1])
            continue
        key, _, value = line.partition('=')
        if section is not None and key.strip() == 'end_of_line':
            rules.append((section, value.strip().lower()))
    return rules


def detect(data):
    lines = data.count(b'\n')
    crlf = data.count(b'\r\n')
    if lines == 0:
        return None
    if crlf == lines:
        return 'crlf'
    if crlf == 0 and b'\r' not in data:
        return 'lf'
    return 'mixed'


def main():
    root = Path(subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], text=True).strip())
    rules = load_rules(root / '.editorconfig')
    files = subprocess.check_output(['git', 'ls-files', '-z'], cwd=root).decode('utf-8').split('\0')
    errors = []
    checked = 0
    for name in filter(None, files):
        want = None
        for regex, value in rules:
            if regex.match(name):
                want = value
        data = (root / name).read_bytes()
        if want is None or b'\0' in data:
            continue
        checked += 1
        got = detect(data)
        if got is not None and got != want:
            errors.append(f'{name}: expected {want.upper()}, found {got.upper()}')
    for e in errors:
        print(e)
    print(f'{checked} files checked, {len(errors)} with wrong line endings')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())

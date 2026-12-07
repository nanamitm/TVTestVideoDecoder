#!/usr/bin/env python3
"""Make the binary release package (TVTestVideoDecoder_<version>_bin.zip).

Layout of the zip file:
    x86/TVTestVideoDecoder.ax
    x64/TVTestVideoDecoder.ax
    TVTestVideoDecoder.txt
    License.txt
"""

import argparse
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ['doc/TVTestVideoDecoder.txt', 'doc/License.txt']


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--version', required=True, help='e.g. 0.4.0 or 0.4.0-beta4')
    parser.add_argument('--x86', required=True, type=Path, help='Win32 TVTestVideoDecoder.ax')
    parser.add_argument('--x64', required=True, type=Path, help='x64 TVTestVideoDecoder.ax')
    parser.add_argument('--output', required=True, type=Path, help='output directory')
    args = parser.parse_args()

    if not re.fullmatch(r'[0-9A-Za-z][0-9A-Za-z._-]*', args.version):
        sys.exit(f'invalid version: {args.version}')

    entries = [(args.x86, 'x86/TVTestVideoDecoder.ax'), (args.x64, 'x64/TVTestVideoDecoder.ax')]
    entries += [(ROOT / doc, Path(doc).name) for doc in DOCS]
    for src, _ in entries:
        if not src.is_file():
            sys.exit(f'file not found: {src}')

    args.output.mkdir(parents=True, exist_ok=True)
    zip_path = args.output / f'TVTestVideoDecoder_{args.version}_bin.zip'
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for src, name in entries:
            zf.write(src, name)

    print(zip_path)
    for info in zipfile.ZipFile(zip_path).infolist():
        print(f'  {info.filename} ({info.file_size} bytes)')


if __name__ == '__main__':
    main()

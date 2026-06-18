"""Fix pdftotext font-mapping bug: some kanji got extracted as Kangxi Radicals
(U+2F00-2FDF) instead of CJK Unified Ideographs. NFKC-normalize only chars in
that block; leave everything else (fullwidth punctuation, ＿＿＿ blanks, etc)
untouched since blanket NFKC would mangle those too.
"""
import sys
import unicodedata
from pathlib import Path

KANGXI_LO, KANGXI_HI = 0x2F00, 0x2FDF


def fix(text):
    return ''.join(
        unicodedata.normalize('NFKC', c) if KANGXI_LO <= ord(c) <= KANGXI_HI else c
        for c in text
    )


def main():
    txt_dir = Path(__file__).parent.parent / 'txt'
    for path in sorted(txt_dir.glob('*.txt')):
        original = path.read_text(encoding='utf-8')
        fixed = fix(original)
        n = sum(1 for c in original if KANGXI_LO <= ord(c) <= KANGXI_HI)
        if fixed != original:
            path.write_text(fixed, encoding='utf-8')
        print(f'{path.name}: fixed {n} chars')


if __name__ == '__main__':
    main()

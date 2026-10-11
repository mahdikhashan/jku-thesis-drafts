#!/usr/bin/env python3
"""Check the LaTeX log of the thesis for problems that do not stop the build.

Usage (from src): python3 tools/check_log.py thesis.log

Exit 1 if the log has one of these problems:
- an undefined reference or citation,
- an overfull line that is more than 1pt too wide,
- a glyph that is missing in a font,
- a request to run LaTeX or biber again.
"""
import re
import sys

MAX_OVERFULL_PT = 1.0

CHECKS = [
    ('undefined reference', re.compile(r"LaTeX Warning: Reference [`'].*' on page \d+ undefined")),
    ('undefined citation', re.compile(r"(LaTeX|Package biblatex) Warning: Citation [`'].*' on page \d+ undefined")),
    ('undefined references', re.compile(r'LaTeX Warning: There were undefined references')),
    ('missing glyph', re.compile(r'Missing character: There is no')),
    ('rerun needed', re.compile(r'Rerun to get|Please \(re\)run Biber|Label\(s\) may have changed')),
]
OVERFULL = re.compile(r'^Overfull \\hbox \((\d+(?:\.\d+)?)pt too wide\)(.*)$')


def main(path):
    with open(path, encoding='utf-8', errors='replace') as f:
        lines = f.read().splitlines()
    problems = []
    for number, line in enumerate(lines, 1):
        for name, pattern in CHECKS:
            if pattern.search(line):
                problems.append(f'{path}:{number}: {name}: {line.strip()}')
        match = OVERFULL.match(line)
        if match and float(match.group(1)) > MAX_OVERFULL_PT:
            problems.append(f'{path}:{number}: overfull line: {line.strip()}')
    for problem in problems:
        print(problem)
    print(f'{len(problems)} problems in {path}')
    return 1 if problems else 0


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))

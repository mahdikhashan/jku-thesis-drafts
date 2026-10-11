#!/usr/bin/env python3
"""Write the release notes of a thesis revision to stdout.

The release workflow runs this script. It reads these environment variables:
  TEXT      the revision text, for example "October 11, 2026"
  PREVIOUS  the tag of the previous release (empty for the first release)
  NOTES     optional text from the person who starts the workflow
  GITHUB_SHA, GITHUB_SERVER_URL, GITHUB_REPOSITORY (set by GitHub Actions)

The notes list the entries of CHANGELOG.md that are new since the previous release.
An entry starts with a level-3 heading ("### ...") below the heading "## Entries".
"""
import os
import pathlib
import subprocess

MARKER = '## Entries'


def entries(text):
    """Return the entries of a CHANGELOG.md text as a list of (heading, block) pairs."""
    lines = text.splitlines()
    if MARKER not in lines:
        return []
    result = []
    for line in lines[lines.index(MARKER) + 1:]:
        if line.startswith('## '):
            break
        if line.startswith('### '):
            result.append((line.strip(), [line]))
        elif result:
            result[-1][1].append(line)
    return [(heading, '\n'.join(block).strip()) for heading, block in result]


def previous_headings(tag):
    if not tag:
        return set()
    shown = subprocess.run(['git', 'show', f'{tag}:CHANGELOG.md'], capture_output=True, text=True)
    if shown.returncode != 0:
        return set()
    return {heading for heading, _ in entries(shown.stdout)}


def main():
    sha = os.environ.get('GITHUB_SHA', '')
    url = f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/{os.environ.get('GITHUB_REPOSITORY', '')}"
    previous = os.environ.get('PREVIOUS', '').strip()
    notes = os.environ.get('NOTES', '').strip()

    print(f"Thesis revision {os.environ.get('TEXT', '')}, built from commit [`{sha[:7]}`]({url}/commit/{sha}).")
    print()
    if notes:
        print(notes)
        print()
    old = previous_headings(previous)
    new = [block for heading, block in entries(pathlib.Path('CHANGELOG.md').read_text()) if heading not in old]
    print(f'## Changes since {previous}' if previous else '## Changes')
    print()
    print('\n\n'.join(new) if new else 'No new entries in CHANGELOG.md.')


if __name__ == '__main__':
    main()

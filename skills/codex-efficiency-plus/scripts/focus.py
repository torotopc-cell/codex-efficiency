#!/usr/bin/env python3
"""Run a predictable noisy command once; retain raw logs and return bounded excerpts."""
import argparse
from collections import deque
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile


def preview(number, raw, width):
    text = raw.rstrip(b'\r\n').decode('utf-8', errors='replace')
    return {'line': number, 'text': text[:width], 'clipped': len(text) > width}


def excerpts(path, patterns, limit=20, tail=8, width=500):
    """Explicit matches and tail; report omissions instead of implying completeness."""
    matches, end = [], deque(maxlen=tail)
    lines = count = 0
    with Path(path).open('rb') as stream:
        for lines, raw in enumerate(stream, 1):
            if patterns and any(p.search(raw.decode('utf-8', errors='replace')) for p in patterns):
                count += 1
                if len(matches) < limit:
                    matches.append(preview(lines, raw, width))
            if tail:
                end.append((lines, raw[:width * 4 + 8], len(raw)))
    selected = {item['line']: item for item in matches}
    for number, raw, length in end:
        if number not in selected:
            item = preview(number, raw, width)
            item['clipped'] |= length > len(raw)
            selected[number] = item
    return {'lines': lines, 'matching_lines': count, 'matches_omitted_from_match_selection': max(0, count - len(matches)),
            'excerpt_lines': len(selected), 'lines_not_shown': lines - len(selected),
            'excerpts': [selected[n] for n in sorted(selected)]}


def run(argv, patterns, limit=20, tail=8, width=500, directory=None):
    if not argv:
        raise ValueError('missing command')
    fd, filename = tempfile.mkstemp(prefix='codex-efficiency-', suffix='.log', dir=directory)
    try:
        with os.fdopen(fd, 'wb') as log:
            proc = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=log,
                                  stderr=subprocess.STDOUT, shell=False, check=False)
    except OSError as error:
        return {'log': filename, 'launch_failed': True, 'error': str(error), 'returncode': 125}
    report = {'log': filename, 'bytes': Path(filename).stat().st_size, 'returncode': proc.returncode,
              'note': 'Excerpts are not complete evidence; UTF-8 previews may replace invalid bytes. Inspect relevant raw output; delete private log when finished.'}
    try:
        report.update(excerpts(filename, patterns, limit, tail, width))
    except (OSError, ValueError) as error:
        report['excerpt_error'] = str(error)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--match', action='append', default=[], help='Regex to select relevant lines (repeatable)')
    parser.add_argument('--limit', type=int, default=20, help='Maximum matched lines to preview')
    parser.add_argument('--tail', type=int, default=8, help='Number of final lines to preview')
    parser.add_argument('--width', type=int, default=500, help='Maximum characters per preview line')
    parser.add_argument('--directory', help='Existing private log directory; defaults to OS temp')
    parser.add_argument('command', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if not (0 <= args.limit <= 200 and 0 <= args.tail <= 200 and 1 <= args.width <= 4000):
        parser.error('limit/tail must be 0..200; width must be 1..4000')
    try:
        patterns = [re.compile(value) for value in args.match]
    except re.error as error:
        parser.error(str(error))
    argv = args.command[1:] if args.command[:1] == ['--'] else args.command
    try:
        report = run(argv, patterns, args.limit, args.tail, args.width, args.directory)
    except (ValueError, OSError) as error:
        parser.exit(125, f'capture failed: {error}\n')
    print(json.dumps(report, ensure_ascii=True))
    rc = report['returncode']
    raise SystemExit(128 - rc if rc < 0 else rc)


if __name__ == '__main__':
    main()

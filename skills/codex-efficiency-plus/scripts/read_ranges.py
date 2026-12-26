#!/usr/bin/env python3
"""Read exact, explicitly selected UTF-8 line ranges in one operation; never edit files."""
import argparse
import json
import os
from pathlib import Path
import stat

MAX_FILE_BYTES = 32 * 1024 * 1024


def merge(ranges):
    out = []
    for first, last in sorted(ranges):
        if first < 1 or last < first:
            raise ValueError('ranges must be positive, inclusive and ordered')
        if out and first <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(last, out[-1][1]))
        else:
            out.append((first, last))
    return out


def signature(s):
    return (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)


def read_ranges(requests, max_bytes=65536):
    """Return exact text (including CRLF), not a claim that selected ranges suffice."""
    if not requests or not 1 <= max_bytes <= 1024 * 1024:
        raise ValueError('supply ranges and a byte budget of 1..1048576')
    grouped = {}
    for name, first, last in requests:
        key = Path(name).resolve(strict=True)
        grouped.setdefault(key, []).append((int(first), int(last)))
    selected = 0
    blocks = []
    for path, spans in grouped.items():
        spans = merge(spans)
        before = path.stat()
        if not stat.S_ISREG(before.st_mode) or before.st_size > MAX_FILE_BYTES:
            raise ValueError('unsupported file type or size; use native reader')
        with path.open('rb') as f:
            opened = os.fstat(f.fileno())
            # Windows may expose different ctime values via path and handle APIs.
            if signature(before)[:4] != signature(opened)[:4]:
                raise ValueError('file changed before reading; retry with native reader')
            i = 0
            data = bytearray()
            for n, line in enumerate(f, 1):
                first, last = spans[i]
                if n < first:
                    continue
                if selected + len(line) > max_bytes:
                    raise ValueError('selected bytes exceed budget; nothing returned; narrow deliberately or use native reader')
                data.extend(line)
                selected += len(line)
                if n == last:
                    blocks.append({'file': str(path), 'first': first, 'last': last,
                                   'text': data.decode('utf-8', errors='strict')})
                    data.clear()
                    i += 1
                    if i == len(spans):
                        break
            if i != len(spans):
                raise ValueError('range extends beyond end of file; nothing returned')
            if signature(opened) != signature(os.fstat(f.fileno())) or signature(before) != signature(path.stat()):
                raise ValueError('file changed during reading; nothing returned')
    return {'selected_bytes': selected, 'blocks': blocks}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--range', action='append', nargs=3, metavar=('FILE', 'FIRST', 'LAST'), required=True)
    parser.add_argument('--max-bytes', type=int, default=65536, help='Fail, never truncate, if selected raw bytes exceed this')
    args = parser.parse_args()
    try:
        result = read_ranges(args.range, args.max_bytes)
    except (OSError, ValueError, UnicodeError) as error:
        parser.exit(2, f'read_ranges: {error}\n')
    print(json.dumps(result, ensure_ascii=True, separators=(',', ':')))


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Index explicitly selected screenshot files; never resize, modify or discard evidence."""
import argparse
import hashlib
import json
from pathlib import Path


def index(paths):
    groups = {}
    files = []
    for i, name in enumerate(paths, 1):
        path = Path(name)
        h = hashlib.sha256()
        size = 0
        with path.open('rb') as f:
            before = path.stat()
            for chunk in iter(lambda: f.read(1024 * 1024), b''):
                h.update(chunk)
                size += len(chunk)
            after = path.stat()
        if (before.st_size, before.st_mtime_ns, before.st_ino) != (after.st_size, after.st_mtime_ns, after.st_ino) or size != after.st_size:
            raise ValueError(f'file {i} changed while being read')
        key = (size, h.digest())
        group = groups.setdefault(key, [])
        group.append(i)
        files.append({'index': i, 'bytes': size})
    return {'files': files, 'identical_content_groups': [g for g in groups.values() if len(g) > 1],
            'distinct_byte_contents': len(groups),
            'note': 'Indices follow supplied order. Byte-identical files only; different states may have identical images. No visual or gameplay assertion, no image deletion, and no automatic skipping.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('images', nargs='+')
    a = p.parse_args()
    try:
        print(json.dumps(index(a.images), separators=(',', ':')))
    except (OSError, ValueError):
        p.exit(2, 'error: unable to index all selected files; inspect normally\n')


if __name__ == '__main__':
    main()

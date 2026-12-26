#!/usr/bin/env python3
"""Index selected captures and optionally save their fingerprints in a new report."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys


def fingerprint(path):
    """Hash bytes once and reject changes noticed during the read."""
    def stamp(info):
        return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns

    initial = stamp(path.stat())
    h = hashlib.sha256()
    size = 0
    with path.open('rb') as f:
        before = stamp(os.fstat(f.fileno()))
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
            size += len(chunk)
        # Windows can expose different ctime values through the two stat APIs.
        if (before != stamp(os.fstat(f.fileno())) or initial != stamp(path.stat())
                or before[:4] != initial[:4] or size != before[2]):
            raise ValueError(f'file changed while being read: {path}')
    return size, h.hexdigest()


def index(paths):
    groups = {}
    files = []
    for i, name in enumerate(paths, 1):
        key = fingerprint(Path(name))
        size = key[0]
        group = groups.setdefault(key, [])
        group.append(i)
        files.append({'index': i, 'bytes': size})
    return {'files': files, 'identical_content_groups': [g for g in groups.values() if len(g) > 1],
            'distinct_byte_contents': len(groups),
            'note': 'Indices follow supplied order. Byte-identical files only; different states may have identical images. No visual or gameplay assertion, no image deletion, and no automatic skipping.'}


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError('duplicate field in evidence report')
    return fields


def read_baseline(path):
    data = json.loads(path.read_text(encoding='utf-8-sig'), object_pairs_hook=unique_fields)
    if (not isinstance(data, dict) or set(data) != {'schema', 'files'}
            or data['schema'] != 'captures-1' or not isinstance(data['files'], dict)
            or not data['files']):
        raise ValueError('invalid evidence report')
    for name, digest in data['files'].items():
        if not name or not isinstance(digest, str) or not re.fullmatch('[a-f0-9]{64}', digest):
            raise ValueError('invalid evidence entry')
    return data['files']


def record(root, names, report, previous=None):
    """Use stable relative capture names across runs, including overwritten files."""
    root = root.resolve(strict=True)
    if not root.is_dir() or not names:
        raise ValueError('expected a capture directory and at least one relative name')
    old = read_baseline(previous) if previous is not None else {}
    files = {}
    selected = set()
    for name in names:
        rel = Path(name)
        if rel.anchor or '..' in rel.parts or rel in selected:
            raise ValueError(f'expected distinct relative paths: {name!r}')
        selected.add(rel)
        path = (root / rel).resolve(strict=True)
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError(f'expected a file within the capture directory: {name!r}')
        files[rel.as_posix()] = fingerprint(path)[1]
    summary = {'files': len(files), 'distinct_byte_contents': len(set(files.values()))}
    if previous is not None:
        changed = sorted(k for k in files.keys() & old.keys() if old[k] != files[k])
        summary.update(changed=changed, added=sorted(files.keys() - old.keys()),
                       omitted=sorted(old.keys() - files.keys()),
                       same_bytes=len(files.keys() & old.keys()) - len(changed))
    with report.open('x', encoding='utf-8') as out:
        json.dump({'schema': 'captures-1', 'files': files}, out, sort_keys=True, separators=(',', ':'))
    return summary


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('images', nargs='*')
    p.add_argument('--root', type=Path, help='Directory for stable relative names')
    p.add_argument('--report-new', type=Path, help='Save hashes at a new path')
    p.add_argument('--previous', type=Path, help='Compare with a saved report')
    p.add_argument('--list', type=Path, help='UTF-8 file of relative names, one per line')
    a = p.parse_args(argv)
    if bool(a.images) == bool(a.list):
        p.error('supply capture names or --list')
    if any((a.root, a.report_new, a.previous, a.list)) and not (a.root and a.report_new):
        p.error('report mode requires --root and --report-new')
    try:
        if a.report_new:
            names = a.list.read_text(encoding='utf-8-sig').splitlines() if a.list else a.images
            result = record(a.root, names, a.report_new, a.previous)
        else:
            result = index(a.images)
        print(json.dumps(result, separators=(',', ':')))
        return 1 if result.get('omitted') else 0
    except (OSError, ValueError, RuntimeError) as error:
        print(f'visual_evidence: {error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())

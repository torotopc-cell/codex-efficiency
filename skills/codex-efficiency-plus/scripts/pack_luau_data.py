#!/usr/bin/env python3
"""Encode explicitly selected local bytes in a deterministic Luau string module.
No network, engine operations, interpretation of the input, or precision changes.
"""
import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path


# Three decimal digits prevent ambiguity with following ASCII digits.
ESCAPES = tuple(chr(b) if 32 <= b <= 126 and b not in (34, 92)
                else '\\%03d' % b for b in range(256))


def encode_module(data, chunk_size=4096):
    if type(chunk_size) is not int or chunk_size < 1:
        raise ValueError('chunk size must be a positive integer')
    pieces = ['-- Generated data; edit the original input, not this file.\n',
              'return table.concat({\n']
    for i in range(0, len(data), chunk_size):
        pieces.append('    "' + ''.join(ESCAPES[b] for b in data[i:i+chunk_size]) + '",\n')
    pieces.append('})\n')
    return ''.join(pieces).encode('ascii')


def pack(source, destination, replace=False):
    source, destination = Path(source), Path(destination)
    if (destination.suffix.lower() not in ('.lua', '.luau') or
            destination.stem.lower().endswith(('.client', '.server'))):
        raise ValueError('destination must be a module .lua or .luau file')
    if source.resolve() == destination.resolve() or (destination.exists() and source.samefile(destination)):
        raise ValueError('source and destination must differ')
    if destination.is_symlink():
        raise ValueError('destination must not be a symlink')
    with source.open('rb') as f:
        before = os.fstat(f.fileno())
        data = f.read()
        after = os.fstat(f.fileno())
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns) or len(data) != after.st_size:
        raise ValueError('source changed while reading')
    module = encode_module(data)
    state = 'created'
    if destination.exists():
        if destination.read_bytes() == module:
            state = 'unchanged'
        elif not replace:
            raise FileExistsError('destination differs; explicit replacement required')
        else:
            state = 'replaced'
    if state != 'unchanged':
        # Complete temp output first; exclusive creation or explicit atomic replacement.
        temp = None
        try:
            with tempfile.NamedTemporaryFile(dir=destination.parent, prefix='.payload-', delete=False) as f:
                temp = Path(f.name)
                f.write(module)
            if replace:
                os.replace(temp, destination)
            else:
                # Hard-link publishes complete contents and fails if destination exists.
                os.link(temp, destination)
        finally:
            if temp is not None:
                temp.unlink(missing_ok=True)
    return {'state': state, 'input_bytes': len(data), 'module_bytes': len(module),
            'input_sha256': hashlib.sha256(data).hexdigest(),
            'module_sha256': hashlib.sha256(module).hexdigest()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source')
    p.add_argument('destination')
    p.add_argument('--replace', action='store_true', help='Explicitly replace an existing differing generated module')
    args = p.parse_args()
    try:
        print(json.dumps(pack(args.source, args.destination, args.replace), indent=2))
    except (OSError, ValueError) as e:
        p.exit(2, f'error: {e}\n')


if __name__ == '__main__':
    main()

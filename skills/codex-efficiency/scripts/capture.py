#!/usr/bin/env python3
"""Optional one-shot capture of noisy, noninteractive commands. No shell or filtering."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile


def capture(argv, directory=None):
    if not argv:
        raise ValueError('missing command')
    # Unique file; mkstemp uses restricted permissions where supported.
    fd, filename = tempfile.mkstemp(prefix='codex-efficiency-', suffix='.log', dir=directory)
    with os.fdopen(fd, 'wb') as out:
        try:
            proc = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=out,
                                  stderr=subprocess.STDOUT, shell=False, check=False)
        except OSError:
            # Keep even partial output; never retry the command automatically.
            print(json.dumps({'log': filename, 'launch_failed': True}))
            raise
    return {'log': filename, 'bytes': Path(filename).stat().st_size, 'returncode': proc.returncode}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', help='Existing private log directory; default OS temp')
    parser.add_argument('command', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ['--'] else args.command
    try:
        report = capture(command, args.directory)
    except (OSError, ValueError) as error:
        parser.exit(125, f'capture failed: {error}\n')
    print(json.dumps(report))
    rc = report['returncode']
    raise SystemExit(128 - rc if rc < 0 else rc)


if __name__ == '__main__':
    main()

"""Group exact repeated diagnostic lines in a completed local UTF-8 log."""
import argparse
import json
import re
from pathlib import Path


def group(path, pattern, limit=12, width=240):
    path = Path(path)
    before = path.stat()
    rows = {}
    count = 0
    with path.open(encoding='utf-8-sig', newline='') as stream:
        for i, line in enumerate(stream, 1):
            line = line.rstrip('\r\n')
            if pattern.search(line):
                count += 1
                entry = rows.setdefault(line, {'first':i, 'last':i, 'count':0})
                entry['last'] = i
                entry['count'] += 1
    after = path.stat()
    if (before.st_size,before.st_mtime_ns,before.st_ino) != (after.st_size,after.st_mtime_ns,after.st_ino):
        raise ValueError('log changed')
    return {'matched':count, 'distinct':len(rows), 'omitted_groups':max(0,len(rows)-limit),
            'groups':[dict(row, text=line[:width], clipped=len(line)>width)
                      for line,row in list(rows.items())[:limit]]}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('log')
    p.add_argument('--match', required=True)
    p.add_argument('--limit', type=int, default=12)
    a = p.parse_args()
    if a.limit < 1:
        p.error('positive limit required')
    try:
        print(json.dumps(group(a.log, re.compile(a.match), a.limit),separators=(',',':')))
    except (ValueError, OSError, re.error):
        p.exit(2, 'Read original log directly.\n')

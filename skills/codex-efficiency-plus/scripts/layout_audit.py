#!/usr/bin/env python3
"""Check explicit, axis-aligned UI layout contracts from settled engine snapshots."""
import argparse
import json
import math
from pathlib import Path


def rect(value):
    if not isinstance(value, list) or len(value) != 4 or any(type(v) not in (int, float) or not math.isfinite(v) for v in value):
        raise ValueError('rectangle must contain four finite numbers')
    x, y, w, h = value
    if w < 0 or h < 0 or not math.isfinite(x+w) or not math.isfinite(y+h):
        raise ValueError('invalid rectangle extents')
    return x, y, w, h


def audit(snapshot):
    viewport = rect(snapshot['viewport'])
    elements = snapshot['elements']
    checks = snapshot['checks']
    if not isinstance(elements, dict) or not isinstance(checks, list) or not checks:
        raise ValueError('explicit elements and nonempty checks required')
    results = []
    for i, check in enumerate(checks):
        kind = check['kind']
        expected = 2 if kind == 'disjoint' or kind == 'inside' else 1
        ids = check['ids']
        if not isinstance(ids, list) or len(ids) != expected or any(not isinstance(n, str) for n in ids):
            raise ValueError('invalid check IDs')
        if kind not in ('visible', 'text_fits', 'viewport', 'inside', 'disjoint'):
            raise ValueError('unsupported check')
        if any(n not in elements for n in ids):
            results.append({'index': i, 'status': 'unverified', 'reason': 'missing element'})
            continue
        selected = [elements[n] for n in ids]
        if any(not isinstance(e, dict) for e in selected):
            raise ValueError('invalid element')
        if any(type(e.get('visible')) is not bool for e in selected):
            results.append({'index': i, 'status': 'unverified', 'reason': 'visibility not known'})
            continue
        if not all(e['visible'] for e in selected):
            results.append({'index': i, 'status': 'fail', 'reason': 'required element hidden'})
            continue
        if kind == 'visible':
            passed = True
        elif kind == 'text_fits':
            fit = selected[0].get('text_fits')
            if type(fit) is not bool:
                results.append({'index': i, 'status': 'unverified', 'reason': 'text fit not known'})
                continue
            passed = fit
        else:
            if any(type(e.get('axis_aligned')) is not bool or not e['axis_aligned'] for e in selected):
                results.append({'index': i, 'status': 'unverified', 'reason': 'axis alignment not verified'})
                continue
            a = rect(selected[0]['rect'])
            b = viewport if kind == 'viewport' else rect(selected[1]['rect'])
            x,y,w,h = a
            X,Y,W,H = b
            if min(w,h,W,H) <= 0:
                results.append({'index': i, 'status': 'fail', 'reason': 'zero-area rectangle'})
                continue
            if kind == 'disjoint':
                passed = min(x+w,X+W) <= max(x,X) or min(y+h,Y+H) <= max(y,Y)
            else:
                passed = x >= X and y >= Y and x+w <= X+W and y+h <= Y+H
        results.append({'index': i, 'status': 'pass' if passed else 'fail'})
    return {'pass': sum(r['status']=='pass' for r in results),
            'fail': sum(r['status']=='fail' for r in results),
            'unverified': sum(r['status']=='unverified' for r in results),
            'issues': [r for r in results if r['status']!='pass'],
            'note': 'Explicit geometry and text checks only, zero-based check indices. Does not verify occlusion, stacking, touch behavior, safe area, animation or art quality.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('snapshots', nargs='+')
    a = p.parse_args()
    try:
        reports = [audit(json.loads(Path(s).read_text(encoding='utf-8-sig'))) for s in a.snapshots]
        print(json.dumps({'snapshots': reports}, separators=(',', ':')))
    except (OSError, ValueError, TypeError, KeyError, OverflowError):
        p.exit(2, 'error: invalid or unavailable layout evidence; use ordinary verification\n')
    if any(r['fail'] or r['unverified'] for r in reports):
        raise SystemExit(1)


if __name__ == '__main__':
    main()

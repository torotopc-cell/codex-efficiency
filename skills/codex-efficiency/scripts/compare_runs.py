#!/usr/bin/env python3
"""Compare matched coding runs; no network, writes, or dependencies."""
import argparse
import csv
import json
import math
import statistics
from pathlib import Path

FIELDS = {'task', 'repeat', 'variant', 'usage', 'seconds', 'passed', 'quality'}

def number(value, name, upper=None):
    n = float(value)
    if not math.isfinite(n) or n < 0 or (upper is not None and n > upper):
        raise ValueError(f'invalid {name}: {value!r}')
    return n

def load(path):
    groups = {}
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if set(reader.fieldnames or []) != FIELDS or len(reader.fieldnames or []) != len(FIELDS):
            raise ValueError('CSV requires exactly: ' + ', '.join(sorted(FIELDS)))
        for r in reader:
            if None in r or any(v is None for v in r.values()):
                raise ValueError(f'malformed row {reader.line_num}')
            key = (r['task'].strip(), r['repeat'].strip())
            variant = r['variant'].strip().lower()
            passed = r['passed'].strip().lower()
            if not all(key) or variant not in ('baseline', 'candidate') or passed not in ('true', 'false'):
                raise ValueError(f'invalid task/repeat/variant/passed at row {reader.line_num}')
            pair = groups.setdefault(key, {})
            if variant in pair:
                raise ValueError(f'duplicate {key} {variant}')
            pair[variant] = {'usage': number(r['usage'], 'usage'), 'seconds': number(r['seconds'], 'seconds'),
                             'passed': passed == 'true', 'quality': number(r['quality'], 'quality', 100)}
    if not groups or any(set(p) != {'baseline', 'candidate'} for p in groups.values()):
        raise ValueError('every task/repeat must have exactly one baseline and candidate')
    return groups

def pct(a, b):
    return round(100 * (a-b)/a, 3) if a else None

def compare(groups, unit):
    totals = {}
    for variant in ('baseline', 'candidate'):
        rows = [p[variant] for p in groups.values()]
        totals[variant] = {'usage': sum(r['usage'] for r in rows), 'seconds': sum(r['seconds'] for r in rows),
                           'passed': sum(r['passed'] for r in rows), 'mean_quality': statistics.mean(r['quality'] for r in rows)}
        t = totals[variant]
        t['usage_per_pass'] = t['usage']/t['passed'] if t['passed'] else None
    a, b = totals['baseline'], totals['candidate']
    regressions, pair_savings = [], []
    for key, p in sorted(groups.items()):
        old, new = p['baseline'], p['candidate']
        reasons = []
        if old['passed'] and not new['passed']: reasons.append('pass_to_fail')
        if new['quality'] < old['quality']: reasons.append('quality')
        if new['seconds'] > old['seconds']: reasons.append('speed')
        if reasons: regressions.append({'task': key[0], 'repeat': key[1], 'reasons': reasons})
        saving = pct(old['usage'], new['usage'])
        if saving is not None: pair_savings.append(saving)
    screen = bool(not regressions and b['passed'] == len(groups) and b['usage'] < a['usage'])
    return {'pairs': len(groups), 'unit': unit, 'totals': totals,
            'usage_savings_pct': pct(a['usage'], b['usage']), 'time_savings_pct': pct(a['seconds'], b['seconds']),
            'median_paired_usage_savings_pct': statistics.median(pair_savings) if pair_savings else None,
            'regressions': regressions, 'strict_screen_passed': screen,
            'note': 'Descriptive screening only; not statistical proof or a subscription quota estimate.'}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv_file')
    p.add_argument('--unit', required=True, help='One consistent observed usage unit (e.g. credits or tokens).')
    args = p.parse_args()
    try:
        print(json.dumps(compare(load(args.csv_file), args.unit), indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError) as e:
        p.exit(2, f'error: {e}\n')

if __name__ == '__main__':
    main()

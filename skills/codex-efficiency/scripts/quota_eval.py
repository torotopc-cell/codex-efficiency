#!/usr/bin/env python3
"""Offline paired Plus allowance evaluation. Input is manually observed, not a quota API."""
import argparse
import csv
import datetime as dt
import json
import math
from pathlib import Path

WINDOWS = ('five', 'week')
FIELDS = {'task', 'repeat', 'variant', 'settings_id', 'seconds', 'passed', 'quality', 'isolated', 'meter_complete'} | {
    f'{w}_{f}' for w in WINDOWS for f in ('before', 'after', 'reset_before', 'reset_after')}


def num(value, name, maximum=None, positive=False):
    n = float(value)
    if not math.isfinite(n) or n < 0 or (positive and n == 0) or (maximum is not None and n > maximum):
        raise ValueError(f'invalid {name}')
    return n


def flag(value):
    if value.lower() not in ('true', 'false'):
        raise ValueError('boolean must be true or false')
    return value.lower() == 'true'


def reset(value):
    stamp = dt.datetime.fromisoformat(value.replace('Z', '+00:00'))
    if stamp.tzinfo is None or stamp.utcoffset() is None:
        raise ValueError('reset timestamp must contain timezone')
    return stamp.astimezone(dt.timezone.utc)


def load(path):
    groups = {}
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if set(reader.fieldnames or []) != FIELDS or len(reader.fieldnames or []) != len(FIELDS):
            raise ValueError('CSV requires exactly: ' + ', '.join(sorted(FIELDS)))
        for row in reader:
            if None in row or any(v is None for v in row.values()):
                raise ValueError(f'malformed row {reader.line_num}')
            r = {k: v.strip() for k, v in row.items()}
            key = (r['task'], r['repeat'])
            variant = r['variant'].lower()
            if not all(key) or not r['settings_id'] or variant not in ('baseline', 'candidate'):
                raise ValueError(f'invalid identifiers at row {reader.line_num}')
            pair = groups.setdefault(key, {})
            if variant in pair:
                raise ValueError(f'duplicate pair/variant {key}')
            out = dict(settings=r['settings_id'], seconds=num(r['seconds'], 'seconds', positive=True),
                       passed=flag(r['passed']), quality=num(r['quality'], 'quality', 100), invalid=[])
            if not flag(r['isolated']): out['invalid'].append('other_activity')
            if not flag(r['meter_complete']): out['invalid'].append('meter_incomplete_or_credit_fallback')
            for w in WINDOWS:
                try:
                    before, after = (num(r[f'{w}_{x}'], w, 100) for x in ('before', 'after'))
                    if reset(r[f'{w}_reset_before']) != reset(r[f'{w}_reset_after']):
                        raise ValueError('reset_changed')
                    if after < before: raise ValueError('counter_decreased')
                    if after >= 100: raise ValueError('capped_counter')
                    out[w] = after - before
                except (ValueError, OverflowError) as e:
                    out[w] = None
                    out['invalid'].append(f'{w}: {e}')
            pair[variant] = out
    if not groups or any(set(p) != {'baseline', 'candidate'} for p in groups.values()):
        raise ValueError('each task/repeat requires exactly one baseline and candidate')
    return groups


def metrics(rows, w, resolution):
    old = [p['baseline'][w] for p in rows]
    new = [p['candidate'][w] for p in rows]
    a, b = sum(old), sum(new)
    a_lo, a_hi = sum(max(0, x-resolution) for x in old), sum(x+resolution for x in old)
    b_lo, b_hi = sum(max(0, x-resolution) for x in new), sum(x+resolution for x in new)
    return {'paired_runs': len(rows), 'baseline_points': a, 'candidate_points': b,
            'observed_savings_pct': 100*(1-b/a) if a > 0 else None,
            'observed_work_multiplier': a/b if b > 0 else None,
            'conservative_savings_pct': 100*(1-b_hi/a_lo) if a_lo > 0 else None,
            'conservative_work_multiplier': a_lo/b_hi if b_hi > 0 else None,
            'baseline_rounding_range': [a_lo, a_hi], 'candidate_rounding_range': [b_lo, b_hi],
            'demonstrably_lower_under_rounding_model': bool(rows and b_hi < a_lo),
            'observed_pair_increases': sum(y > x for x,y in zip(old,new))}


def evaluate(groups, resolution):
    resolution = num(resolution, 'resolution', 100, positive=True)
    invalid, regressions, eligible = [], [], []
    per_window = {w: [] for w in WINDOWS}
    for key, p in sorted(groups.items()):
        a, b = p['baseline'], p['candidate']
        reasons = []
        if not a['passed']: reasons.append('baseline_failed_not_equivalent_work')
        if not b['passed']: reasons.append('candidate_failed')
        if b['quality'] < a['quality']: reasons.append('quality_lower')
        if b['seconds'] > a['seconds']: reasons.append('slower')
        if reasons: regressions.append({'pair': key, 'reasons': reasons})
        bad = [f'{v}: {msg}' for v in ('baseline', 'candidate') for msg in p[v]['invalid']]
        if a['settings'] != b['settings']: bad.append('settings_mismatch')
        if bad: invalid.append({'pair': key, 'reasons': bad})
        else: eligible.append(p)
        for w in WINDOWS:
            # A reset in the other window need not erase a valid primary reading.
            common_bad = a['settings'] != b['settings'] or any(
                ':' not in msg for v in ('baseline', 'candidate') for msg in p[v]['invalid'])
            if not common_bad and a[w] is not None and b[w] is not None:
                per_window[w].append(p)
    result = {w: metrics(per_window[w], w, resolution) for w in WINDOWS}
    strict = not invalid and not regressions and all(m['demonstrably_lower_under_rounding_model'] and not m['observed_pair_increases'] for m in result.values())
    return {'pairs': len(groups), 'task_types': len({k[0] for k in groups}), 'eligible_pairs': len(eligible),
            'primary_five_hour': result['five'], 'secondary_weekly': result['week'],
            'invalid_pairs': invalid, 'quality_speed_regressions': regressions,
            'evidence_status': 'exploratory_not_a_release_claim',
            'primary_observed_screen_passed': bool(not regressions and len(per_window['five']) == len(groups) and result['five']['demonstrably_lower_under_rounding_model'] and not result['five']['observed_pair_increases']),
            'baseline_passes': sum(p['baseline']['passed'] for p in groups.values()),
            'candidate_passes': sum(p['candidate']['passed'] for p in groups.values()),
            'baseline_seconds': sum(p['baseline']['seconds'] for p in groups.values()),
            'candidate_seconds': sum(p['candidate']['seconds'] for p in groups.values()),
            'strict_observed_screen_passed': bool(strict),
            'note': 'Rounding sensitivity only, not a confidence interval or proof of zero drawbacks; inputs are user observations.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv_file'); parser.add_argument('--resolution', required=True, type=float)
    args = parser.parse_args()
    try: print(json.dumps(evaluate(load(args.csv_file), args.resolution), indent=2, allow_nan=False))
    except (ValueError, OSError, TypeError, OverflowError) as e: parser.exit(2, f'error: {e}\n')

if __name__ == '__main__': main()

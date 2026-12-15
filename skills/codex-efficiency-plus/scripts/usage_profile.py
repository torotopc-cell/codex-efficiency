#!/usr/bin/env python3
"""Offline numeric-only profile of an explicitly selected Codex rollout; no quota prediction."""
import argparse
from decimal import Decimal, InvalidOperation
import json
from session_usage import read


def weighted_mix(counters, weights):
    if not isinstance(counters, dict):
        return None
    keys = ('input_tokens', 'cached_input_tokens', 'output_tokens', 'reasoning_output_tokens')
    a, b, c, d = (counters.get(k) for k in keys)
    if any(type(x) is not int or x < 0 for x in (a, b, c)) or b > a:
        return None
    if len(weights) != 3:
        raise ValueError('three weights required')
    w = tuple(Decimal(str(v)) for v in weights)
    if any(not x.is_finite() or x < 0 or x > 10**9 for x in w) or not any(w):
        raise ValueError('weights must be finite, nonnegative, at most 1e9, and not all zero')
    totals = {'fresh_input': Decimal(a-b)*w[0], 'cached_input': Decimal(b)*w[1]}
    if type(d) is int and 0 <= d <= c:
        totals.update(reasoning_output=Decimal(d)*w[2], other_output=Decimal(c-d)*w[2])
    else:
        totals['all_output'] = Decimal(c)*w[2]
    total = sum(totals.values())
    return {'weights_fresh_cached_output': [str(x) for x in w],
            'share_percent': {k: float(round(100*v/total, 2)) if total else None for k,v in totals.items()},
            'note': 'Illustrative weighting of reported cumulative tokens; use matching rates for a single model/settings cohort. Not measured allowance or billed cost.'}


def profile(path, weights=None):
    r = read(path)
    result = {'session': r}
    if weights is not None:
        result['illustrative_weighted_mix'] = weighted_mix(r['last_cumulative_token_counters'], weights)
    result['note'] = 'Use official Usage readings for both windows. No log is uploaded. Cumulative counters may exclude other sessions, agents or delayed usage.'
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('jsonl')
    p.add_argument('--weights', nargs=3, metavar=('FRESH', 'CACHED', 'OUTPUT'), help='Optional explicit relative rates for one model/settings cohort')
    args = p.parse_args()
    try:
        print(json.dumps(profile(args.jsonl, args.weights), indent=2, allow_nan=False))
    except (OSError, UnicodeError, ValueError, InvalidOperation):
        p.exit(2, 'error: invalid input, weights or selected log\n')


if __name__ == '__main__':
    main()

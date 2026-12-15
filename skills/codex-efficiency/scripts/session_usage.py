#!/usr/bin/env python3
"""Read only explicit local Codex rollout JSONL; emit numeric usage telemetry, not messages."""
import argparse
import json
import math
from pathlib import Path

COUNTERS = ('input_tokens', 'cached_input_tokens', 'output_tokens', 'reasoning_output_tokens', 'total_tokens')


def nonnegative(value):
    return (type(value) is int and value >= 0) or (type(value) is float and math.isfinite(value) and value >= 0)


def breakdown(totals):
    """Split documented cumulative counters without double-counting reasoning."""
    if not isinstance(totals, dict):
        return None
    result = {}
    for total, subset, remainder in (
        ('input_tokens', 'cached_input_tokens', 'uncached_input_tokens'),
        ('output_tokens', 'reasoning_output_tokens', 'non_reasoning_output_tokens'),
    ):
        a, b = totals.get(total), totals.get(subset)
        if nonnegative(a) and nonnegative(b) and b <= a:
            result[subset] = b
            result[remainder] = a - b
            result[subset + '_share_percent'] = round(100 * (b / a), 2) if a else None
    return result or None


def read(path):
    first, last = {}, {}
    totals = None
    events = malformed = 0
    with Path(path).open(encoding='utf-8-sig') as f:
        for line in f:
            try: row = json.loads(line)
            except (ValueError, UnicodeError):
                malformed += 1
                continue
            if not isinstance(row, dict) or row.get('type') != 'event_msg': continue
            payload = row.get('payload')
            if not isinstance(payload, dict) or payload.get('type') != 'token_count': continue
            events += 1
            info = payload.get('info')
            if isinstance(info, dict) and isinstance(info.get('total_token_usage'), dict):
                t = info['total_token_usage']
                totals = {k:t[k] for k in COUNTERS if nonnegative(t.get(k))}
            limits = payload.get('rate_limits')
            if not isinstance(limits, dict) or limits.get('limit_id') not in (None, 'codex'): continue
            for key in ('primary', 'secondary'):
                w = limits.get(key)
                if not isinstance(w, dict): continue
                duration, used, resets = w.get('window_minutes'), w.get('used_percent'), w.get('resets_at')
                if duration not in (300, 10080) or not nonnegative(used) or used > 100 or not nonnegative(resets): continue
                name = str(duration)
                snapshot = {'used_percent': used, 'resets_at_unix': resets}
                first.setdefault(name, snapshot)
                last[name] = snapshot
    return {'token_count_events':events, 'malformed_lines':malformed, 'last_cumulative_token_counters':totals,
            'token_composition_not_cost':breakdown(totals),
            'first_observed_windows':first, 'last_observed_windows':last,
            'note':'Observations only; first snapshot may already include work, final accounting may lag, subagents may have separate logs, and schema may change.'}


def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('jsonl'); a = p.parse_args()
    try: print(json.dumps(read(a.jsonl), indent=2, allow_nan=False))
    except (OSError, UnicodeError): p.exit(2, 'error: unable to read selected JSONL\n')

if __name__ == '__main__': main()

#!/usr/bin/env python3
"""Local, numeric-only inspection of explicitly selected Codex rollout JSONL.
Tool byte counts are diagnostic, not tokens or allowance attribution.
"""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from session_usage import read as read_usage

CALL_TYPES = {'function_call', 'custom_tool_call', 'local_shell_call'}
OUTPUT_TYPES = {'function_call_output', 'custom_tool_call_output', 'local_shell_call_output'}
DELEGATION_NAMES = {'spawn_agent', 'send_input', 'wait', 'close_agent', 'resume_agent', 'wait_agent'}


def encoded_size(value):
    if isinstance(value, str):
        return len(value.encode('utf-8', errors='surrogatepass'))
    return len(json.dumps(value, ensure_ascii=True, separators=(',', ':')).encode('utf-8'))


def summarize(path):
    calls = Counter()
    outputs = Counter()
    output_bytes = Counter()
    input_bytes = Counter()
    input_counts = Counter()
    seen_calls = set()
    max_input = repeated_calls = missing_inputs = 0
    call_ids = {}
    max_output = 0
    invalid = 0
    image_items = 0
    unknown_outputs = 0
    agent_spawn_calls = 0
    with Path(path).open(encoding='utf-8-sig') as source:
        for line in source:
            try:
                row = json.loads(line)
            except (ValueError, UnicodeError):
                invalid += 1
                continue
            if not isinstance(row, dict) or row.get('type') != 'response_item':
                continue
            p = row.get('payload')
            if not isinstance(p, dict):
                continue
            typ = p.get('type')
            if not isinstance(typ, str):
                continue
            if typ in CALL_TYPES:
                name = p.get('name')
                # Never emit arbitrary tool names or arguments.
                category = 'delegation' if isinstance(name, str) and name in DELEGATION_NAMES else 'other'
                if name == 'spawn_agent':
                    agent_spawn_calls += 1
                calls[category] += 1
                # The payload is often generated code or serialized geometry, not
                # just a short command. Count it locally; never emit contents/hashes.
                field = next((k for k in ('arguments', 'input', 'action') if k in p), None)
                if field is None:
                    missing_inputs += 1
                else:
                    value = p[field]
                    size = encoded_size(value)
                    input_bytes[category] += size
                    input_counts[category] += 1
                    max_input = max(max_input, size)
                    if isinstance(name, str):
                        canonical = json.dumps([typ, name, value], ensure_ascii=True,
                                               separators=(',', ':'), sort_keys=True)
                        digest = hashlib.sha256(canonical.encode('ascii')).digest()
                        if digest in seen_calls:
                            repeated_calls += 1
                        else:
                            seen_calls.add(digest)
                cid = p.get('call_id')
                if isinstance(cid, str):
                    call_ids[cid] = category
            elif typ in OUTPUT_TYPES:
                cid = p.get('call_id')
                category = call_ids.get(cid, 'unmatched') if isinstance(cid, str) else 'unmatched'
                if 'output' not in p:
                    unknown_outputs += 1
                    continue
                size = encoded_size(p['output'])
                outputs[category] += 1
                output_bytes[category] += size
                max_output = max(max_output, size)
            elif typ == 'message':
                content = p.get('content')
                if isinstance(content, list):
                    image_items += sum(isinstance(x, dict) and x.get('type') in ('input_image', 'output_image') for x in content)
    return {'observed_tool_calls': dict(calls), 'observed_spawn_agent_calls': agent_spawn_calls,
            'observed_tool_input_payloads': dict(input_counts),
            'tool_input_payload_utf8_bytes': dict(input_bytes),
            'largest_tool_input_payload_bytes': max_input, 'calls_without_recognized_input': missing_inputs,
            'identical_named_call_payloads_after_first': repeated_calls,
            'observed_tool_outputs': dict(outputs), 'tool_output_payload_utf8_bytes': dict(output_bytes),
            'largest_tool_output_payload_bytes': max_output, 'outputs_without_payload': unknown_outputs,
            'message_image_items': image_items, 'malformed_lines': invalid, 'usage': read_usage(path),
            'note': 'Observed events only; schemas differ. Byte counts include serialized payloads, not token costs. Identical calls can be necessary; they are not automatically waste. Image items are not a complete image count. No per-tool reasoning or quota attribution.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('logs', nargs='+', help='Explicitly selected main and/or agent rollout files')
    args = parser.parse_args()
    try:
        # Do not sum potentially overlapping counters or account-wide meter snapshots.
        print(json.dumps({'rollouts': [summarize(path) for path in args.logs],
                          'note': 'Reports in supplied order; never add account-wide allowance snapshots or overlapping cumulative counters.'}, indent=2, allow_nan=False))
    except (OSError, UnicodeError, ValueError, RecursionError):
        parser.exit(2, 'error: unable to inspect selected rollout\n')


if __name__ == '__main__':
    main()

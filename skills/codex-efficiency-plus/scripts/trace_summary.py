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


# Narrow name-based buckets; generic commands can do anything. Never infer
# per-task cost or emit actual tool names, arguments, or outputs.
def tool_family(name):
    if not isinstance(name, str):
        return 'unknown'
    n = name.lower().replace('__', '_')
    if n in DELEGATION_NAMES:
        return 'delegation'
    if any(part in n for part in ('screenshot', 'view_image', 'capture_image')):
        return 'image_named'
    if 'blender' in n:
        return 'blender_named'
    if 'roblox' in n or 'studio' in n or 'luau' in n:
        return 'studio_named'
    if 'unreal' in n:
        return 'unreal_named'
    if n.endswith(('exec_command', 'shell_command', 'write_stdin')):
        return 'shell_named'
    if 'search' in n or 'browse' in n:
        return 'search_named'
    return 'other'


def structured_image_items(value):
    # Recognized typed image blocks, not strings or inferred file extensions.
    count = 0
    stack = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, dict):
            if item.get('type') in ('image', 'input_image', 'output_image'):
                count += 1
            else:
                stack.extend(item.values())
        elif isinstance(item, list):
            stack.extend(item)
    return count


def summarize(path):
    families = Counter()
    family_input_bytes = Counter()
    family_output_bytes = Counter()
    family_ids = {}
    tool_images = 0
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
                family = tool_family(name)
                families[family] += 1
                # The payload is often generated code or serialized geometry, not
                # just a short command. Count it locally; never emit contents/hashes.
                field = next((k for k in ('arguments', 'input', 'action') if k in p), None)
                if field is None:
                    missing_inputs += 1
                else:
                    value = p[field]
                    size = encoded_size(value)
                    input_bytes[category] += size
                    family_input_bytes[family] += size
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
                    family_ids[cid] = family
            elif typ in OUTPUT_TYPES:
                cid = p.get('call_id')
                category = call_ids.get(cid, 'unmatched') if isinstance(cid, str) else 'unmatched'
                if 'output' not in p:
                    unknown_outputs += 1
                    continue
                size = encoded_size(p['output'])
                outputs[category] += 1
                output_bytes[category] += size
                family_output_bytes[family_ids.get(cid, 'unmatched') if isinstance(cid, str) else 'unmatched'] += size
                tool_images += structured_image_items(p['output'])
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
            'name_based_tool_families': dict(families), 'family_input_bytes': dict(family_input_bytes),
            'family_output_bytes': dict(family_output_bytes), 'structured_tool_image_items': tool_images,
            'message_image_items': image_items, 'malformed_lines': invalid, 'usage': read_usage(path),
            'note': 'Observed events only; schemas differ. Byte counts include serialized payloads, not token costs. Identical calls can be necessary; they are not automatically waste. Image items are not a complete image count and may overlap. Name-based families are heuristic; generic tools can perform any task. No per-tool reasoning or quota attribution.'}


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

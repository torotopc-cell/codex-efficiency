"""Read-only explicit asset dependency snapshots; never a build cache or proof of quality."""
import argparse
from collections import defaultdict
from graphlib import TopologicalSorter
import hashlib
import json
from pathlib import Path
import re
import sys


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False)


def project_path(root, name):
    if not isinstance(name, str) or not name or Path(name).anchor or '..' in Path(name).parts:
        raise ValueError(f'expected relative project file: {name!r}')
    p = (root / name).resolve()
    if not p.is_relative_to(root):
        raise ValueError(f'path outside project: {name!r}')
    return p


def file_record(root, name):
    p = project_path(root, name)
    if not p.exists():
        return {'state': 'missing'}
    if not p.is_file():
        raise ValueError(f'not a regular file: {name!r}')
    def stamp(s):
        return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns
    before = stamp(p.stat())
    h = hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    if before != stamp(p.stat()):
        raise ValueError(f'file changed while reading: {name!r}')
    return {'state': 'present', 'size': before[2], 'sha256': h.hexdigest()}


def snapshot(root, manifest):
    root = Path(root).resolve(strict=True)
    if not root.is_dir() or not isinstance(manifest, dict) or set(manifest) != {'jobs'} or not isinstance(manifest['jobs'], list) or not manifest['jobs']:
        raise ValueError('expected project directory and nonempty jobs list')
    jobs = {}
    for job in manifest['jobs']:
        if not isinstance(job, dict) or set(job) != {'id', 'inputs', 'outputs', 'settings'}:
            raise ValueError('each job needs id, inputs, outputs, settings')
        name = job['id']
        if not isinstance(name, str) or not name.strip() or name in jobs:
            raise ValueError('invalid or duplicate job id')
        record = {'settings': hashlib.sha256(canonical(job['settings']).encode()).hexdigest()}
        for group in ('inputs', 'outputs'):
            names = job[group]
            if not isinstance(names, list) or not names or any(not isinstance(n, str) for n in names) or len(set(names)) != len(names):
                raise ValueError(f'{name}: invalid {group} list')
            record[group] = {n: file_record(root, n) for n in names}
        jobs[name] = record
    return {'schema': 1, 'jobs': jobs}


def compare(old, new):
    if not isinstance(old, dict) or old.get('schema') != 1 or not isinstance(old.get('jobs'), dict):
        raise ValueError('invalid previous snapshot')
    result = {}
    for name, rec in new['jobs'].items():
        previous = old['jobs'].get(name)
        reasons = []
        if previous is None:
            reasons.append('new_job')
        elif not isinstance(previous, dict):
            raise ValueError('invalid previous job')
        else:
            for group in ('inputs', 'outputs'):
                prior = previous.get(group)
                if not isinstance(prior, dict):
                    raise ValueError('invalid previous file records')
                changed = sorted(k for k in prior.keys() | rec[group].keys() if prior.get(k) != rec[group].get(k))
                if changed:
                    reasons.append({'changed_' + group: changed})
            if previous.get('settings') != rec['settings']:
                reasons.append('settings_changed')
        for group in ('inputs', 'outputs'):
            missing = sorted(k for k,v in rec[group].items() if v['state'] != 'present')
            if missing:
                reasons.append({'missing_' + group: missing})
        result[name] = {'observed': 'changed_or_incomplete' if reasons else 'same_declared_files_and_settings', 'reasons': reasons}
    return {'jobs': result, 'removed_jobs': sorted(old['jobs'].keys() - new['jobs'].keys()), 'note': 'Not a cache hit, build decision, or quality proof; undeclared dependencies are not inspected.'}


def _file_key(root, name):
    """Resolve both snapshots in the same project. Include existing hard links."""
    p = project_path(root, name)
    try:
        info = p.stat()
    except FileNotFoundError:
        return p
    return (info.st_dev, info.st_ino) if info.st_ino else p


def _consumers(root, data):
    """Reject ambiguous graphs, including cycles, before reporting any impact."""
    if (not isinstance(data, dict) or set(data) != {'schema', 'jobs'}
            or type(data['schema']) is not int or data['schema'] != 1
            or not isinstance(data['jobs'], dict) or not data['jobs']):
        raise ValueError('expected a nonempty schema 1 snapshot')
    writers, observed = {}, {}
    readers = defaultdict(set)
    digest = re.compile('[0-9a-f]{64}')
    for job, rec in data['jobs'].items():
        if (not isinstance(job, str) or not job.strip() or not isinstance(rec, dict)
                or set(rec) != {'inputs', 'outputs', 'settings'}
                or not isinstance(rec['settings'], str) or not digest.fullmatch(rec['settings'])):
            raise ValueError(f'invalid snapshot job: {job!r}')
        for group in ('inputs', 'outputs'):
            if not isinstance(rec[group], dict) or not rec[group]:
                raise ValueError(f'{job}: invalid {group}')
            for name, info in rec[group].items():
                if info != {'state': 'missing'} and not (
                        isinstance(info, dict) and set(info) == {'state', 'size', 'sha256'}
                        and info['state'] == 'present' and type(info['size']) is int
                        and info['size'] >= 0 and isinstance(info['sha256'], str)
                        and digest.fullmatch(info['sha256'])):
                    raise ValueError(f'{job}: invalid file record {name!r}')
                key = _file_key(root, name)
                if observed.setdefault(key, info) != info:
                    raise ValueError(f'inconsistent snapshot records for {name!r}')
                if group == 'inputs':
                    readers[key].add(job)
                elif key in writers:
                    raise ValueError(f'ambiguous output {name!r}: {writers[key]}, {job}')
                else:
                    writers[key] = job
    consumers = defaultdict(set)
    for key, writer in writers.items():
        consumers[writer].update(readers.get(key, ()))
    # Cycle detection works in either direction. No execution order is implied.
    TopologicalSorter(consumers).prepare()
    return consumers


def impact(root, old, new):
    """Propagate observed changes through both former and current file edges."""
    root = Path(root).resolve(strict=True)
    before, after = _consumers(root, old), _consumers(root, new)
    diff = compare(old, new)
    affected = {
        job: [r if isinstance(r, str) else next(iter(r)) for r in rec['reasons']]
        for job, rec in diff['jobs'].items() if rec['reasons']
    }
    pending = list(affected) + diff['removed_jobs']
    while pending:
        job = pending.pop()
        for consumer in before[job] | after[job]:
            if consumer in new['jobs'] and consumer not in affected:
                affected[consumer] = ['upstream_changed']
                pending.append(consumer)
    return {'job_count': len(new['jobs']), 'affected_count': len(affected),
            'affected': affected, 'removed_jobs': diff['removed_jobs'], 'note': diff['note']}


def _unique_keys(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError('duplicate JSON key')
    return result


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', required=True, type=Path)
    p.add_argument('--manifest', required=True, type=Path)
    p.add_argument('--previous', type=Path)
    p.add_argument('--impact', action='store_true',
                   help='summarize changes and downstream consumers (requires --previous)')
    args = p.parse_args(argv)
    if args.impact and not args.previous:
        p.error('--impact requires --previous')

    def read(path):
        return json.loads(path.read_text(encoding='utf-8-sig'),
                          object_pairs_hook=_unique_keys if args.impact else None)

    try:
        current = snapshot(args.root, read(args.manifest))
        result = current
        if args.previous:
            previous = read(args.previous)
            result = impact(args.root, previous, current) if args.impact else compare(previous, current)
        print(canonical(result))
    except (OSError, ValueError, TypeError, RuntimeError) as e:
        print(f'asset_inputs: {e}', file=sys.stderr)
        return 2
    return 0

if __name__ == '__main__':
    raise SystemExit(main())

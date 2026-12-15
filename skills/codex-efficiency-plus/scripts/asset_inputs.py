"""Read-only explicit asset dependency snapshots; never a build cache or proof of quality."""
import argparse
import hashlib
import json
from pathlib import Path
import sys


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False)


def file_record(root, name):
    if not isinstance(name, str) or not name or Path(name).is_absolute() or '..' in Path(name).parts:
        raise ValueError(f'expected relative project file: {name!r}')
    p = (root / name).resolve()
    if not p.is_relative_to(root):
        raise ValueError(f'path outside project: {name!r}')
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


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', required=True, type=Path)
    p.add_argument('--manifest', required=True, type=Path)
    p.add_argument('--previous', type=Path)
    args = p.parse_args(argv)
    try:
        current = snapshot(args.root, json.loads(args.manifest.read_text(encoding='utf-8-sig')))
        result = compare(json.loads(args.previous.read_text(encoding='utf-8-sig')), current) if args.previous else current
        print(canonical(result))
    except (OSError, ValueError, TypeError) as e:
        print(f'asset_inputs: {e}', file=sys.stderr)
        return 2
    return 0

if __name__ == '__main__':
    raise SystemExit(main())

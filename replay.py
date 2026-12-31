"""Generate two scanner fixtures from a reference kind and a count only."""
import argparse
import io
import json
import tempfile
import zipfile
from pathlib import Path

from examples import archive, sample
from package_lens import audit

KINDS = ('external-guid', 'external-path')
MAX_SOURCES = 256


def groups(report):
    result = {}
    for item in report['findings']:
        if item['kind'] in KINDS:
            key = item['kind'], item['value']
            result.setdefault(key, set()).add(item['asset'])
    return sorted(result.items(), key=lambda pair: (-len(pair[1]), pair[0]))


def build_pair(kind, count):
    # No path, source code, GUID or filename from a report enters this API.
    if kind not in KINDS or type(count) is not int or not 1 <= count <= MAX_SOURCES:
        raise ValueError('Choose a supported reference with 1 to 256 source assets.')
    target = 'Assets/Example/Target.txt'
    target_id = 'f' * 32
    entries = []
    for index in range(1, count + 1):
        if kind == 'external-guid':
            suffix = 'txt'
            body = f'reference: {{guid: {target_id}}}\n'
        else:
            suffix = 'cs'
            body = f'// Scanner example\nclass Source{index} {{ const string Path = "{target}"; }}\n'
        entries.extend(sample(f'Assets/Example/Source{index}.{suffix}', body.encode(), f'{index:032x}'))
    before = archive(entries)
    after = archive(entries + sample(target, b'Placeholder\n', target_id))
    files = {'before.unitypackage': before, 'after.unitypackage': after}
    with tempfile.TemporaryDirectory() as folder:
        results = []
        for name, data in files.items():
            path = Path(folder) / name
            path.write_bytes(data)
            results.append(audit(path)['findings'])
    expected = target_id if kind == 'external-guid' else target
    if (len(results[0]) != count or results[1] or
            any((f['kind'], f['value']) != (kind, expected) for f in results[0])):
        raise RuntimeError('Synthetic replay did not match the expected change.')
    output = io.BytesIO()
    with zipfile.ZipFile(output, 'w', compression=zipfile.ZIP_DEFLATED) as bundle:
        for name, data in files.items():
            bundle.writestr(name, data)
        bundle.writestr('result.json', json.dumps(dict(kind=kind, before=count, after=0), indent=2))
        bundle.writestr('README.txt', (
            'Package Lens scanner fixtures only. Do not import into Unity.\n'
            'Extract this ZIP and run the following from the Package Lens directory, '
            'using the full paths to the files if needed.\n\n'
            f'python package_lens.py before.unitypackage  # {count} {kind} findings, exit 1\n'
            'python package_lens.py after.unitypackage   # zero findings, exit 0\n\n'
            'Only a placeholder target was added. This models one reference pattern. '
            'It cannot diagnose the original project or demonstrate a runtime fix.\n'))
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package')
    parser.add_argument('--group', type=int, default=1, help='Group number, largest first')
    parser.add_argument('--out', type=Path, help='Create a new ZIP. Omit to list local groups.')
    args = parser.parse_args()
    items = groups(audit(args.package))
    if not args.out:
        for i, ((kind, value), sources) in enumerate(items, 1):
            print(i, kind, len(sources), repr(value))
        if not items:
            print('No external references to replay.')
        return
    if not 1 <= args.group <= len(items):
        parser.error('No such reference group. Run without --out to list groups.')
    (kind, _), sources = items[args.group - 1]
    try:
        pair = build_pair(kind, len(sources))
        with args.out.open('xb') as handle:
            handle.write(pair)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(f'Verified {kind}: {len(sources)} -> 0. Scanner fixtures only.')


if __name__ == '__main__':
    main()

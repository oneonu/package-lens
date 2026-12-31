"""Audit a Unity export without extracting or running its contents."""
import argparse
import json
import re
import tarfile
import sys
import zlib

GUID = r"[0-9a-f]{32}"
REF = re.compile(r"\bguid:\s*(" + GUID + r")\b", re.I)
PATH = re.compile(r'"(Assets/[^"\r\n]+?\.[a-zA-Z0-9]{1,16})"')
LIMIT = 8 * 1024 * 1024


def audit(filename, roots=()):
    records = {}
    seen = set()
    total = 0
    with tarfile.open(filename, 'r|*') as archive:
        for index, member in enumerate(archive):
            total += member.size
            if index >= 50000 or total > 2**30:
                raise ValueError("archive exceeds scan budget")
            name = member.name.removeprefix('./')
            if member.isdir() and (name in ('', '.') or re.fullmatch(GUID, name)):
                continue
            match = re.fullmatch(f'({GUID})/(asset|asset[.]meta|pathname|preview[.]png)', name)
            if not member.isfile() or not match or name in seen:
                raise ValueError(f"unsupported or duplicate entry {name!r}")
            seen.add(name)
            guid, part = match.groups()
            item = records.setdefault(guid, {})
            if part == 'preview.png':
                continue
            if member.size > LIMIT:
                if part != 'asset':
                    raise ValueError("oversized metadata")
                item[part] = None
                continue
            data = archive.extractfile(member).read()
            if part == 'asset' and b'\0' in data:
                item[part] = None
            else:
                try:
                    item[part] = data.decode('utf-8-sig')
                except UnicodeDecodeError:
                    if part != 'asset':
                        raise
                    item[part] = None
    if not records:
        raise ValueError("empty export")
    paths = set()
    for guid, item in records.items():
        path = item.get('pathname', '').rstrip('\r\n')
        if (not path.startswith('Assets/') or '\\' in path or ':' in path
                or any(c in ('', '.', '..') for c in path.split('/'))
                or not path.isprintable() or path.casefold() in paths):
            raise ValueError(f"invalid or duplicate destination {path!r}")
        paths.add(path.casefold())
        item['pathname'] = path
        meta = item.get('asset.meta', '')
        if not re.search(r'^guid: *' + guid + r'\s*$', meta, re.M):
            raise ValueError(f"missing or mismatched metadata for {path}")
        if 'asset' not in item and not re.search(r'^folderAsset: *yes\s*$', meta, re.M):
            raise ValueError(f"missing payload for {path}")
    findings = []
    for guid, item in records.items():
        path = item['pathname']

        def flag(kind, value):
            findings.append(dict(asset=path, kind=kind, value=value))

        if roots and not any(path == r or path.startswith(r + '/') for r in roots):
            flag('outside-root', path)
        body = item.get('asset', '')
        if body is None:
            flag('unscanned', 'binary or over 8 MiB')
        if path.lower().endswith('.cs'):
            for ref in sorted(set(PATH.findall(body or ''))):
                if ref.casefold() not in paths:
                    flag('external-path', ref)
        for ref in set(REF.findall(item['asset.meta'] + '\n' + (body or ''))):
            if ref.lower() not in records and ref != '0' * 32:
                flag('external-guid', ref.lower())
    return dict(assets=sorted(i['pathname'] for i in records.values()),
                findings=sorted(findings, key=lambda x: tuple(x.values())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package')
    parser.add_argument('--root', action='append', default=[], help='Allowed Assets directory. Repeatable.')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    try:
        report = audit(args.package, [p.rstrip('/') for p in args.root])
    except (OSError, ValueError, tarfile.TarError, EOFError, zlib.error) as error:
        print(f"Cannot audit: {error!r}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for path in report['assets']:
            print('+', path)
        for issue in report['findings']:
            print('!', issue['kind'], issue['asset'], '->', repr(issue['value']))
        print(len(report['assets']), 'assets,', len(report['findings']), 'items to review')
    return int(bool(report['findings']))


if __name__ == '__main__':
    sys.exit(main())

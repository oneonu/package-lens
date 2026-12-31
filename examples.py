import io
import tarfile

A, B = 'a' * 32, 'b' * 32


def sample(path='Assets/Kit/Tool.cs', body=b'', guid=A):
    return [(guid + '/pathname', path.encode()),
            (guid + '/asset.meta', f'guid: {guid}\n'.encode()),
            (guid + '/asset', body)]


def archive(entries):
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode='w:gz') as out:
        for name, data in entries:
            entry = tarfile.TarInfo(name)
            entry.size = len(data)
            out.addfile(entry, io.BytesIO(data))
    return stream.getvalue()

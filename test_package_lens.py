import io
import tarfile
import unittest
from package_lens import audit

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


def demo():
    return archive(sample(body=b'class Tool { const string Scene = "Assets/Private/Level.unity"; }'))


class Tests(unittest.TestCase):
    def check_export(self, entries):
        return audit_bytes(archive(entries))['findings']

    def test_literal(self):
        self.assertEqual(audit_bytes(demo())['findings'][0]['value'], 'Assets/Private/Level.unity')

    def test_complete(self):
        self.assertEqual(self.check_export(sample(body=b'"Assets/Kit/A.mat"') +
                         sample('Assets/Kit/A.mat', guid=B)), [])

    def test_root_boundary(self):
        self.assertEqual(self.check_export(sample('Assets/Kit2/A'))[0]['kind'], 'outside-root')

    def test_guid(self):
        refs = sample(body=f'm: {{guid: {B}}}'.encode())
        self.assertEqual(self.check_export(refs)[0]['value'], B)
        self.assertEqual(self.check_export(refs + sample('Assets/Kit/X', guid=B)), [])

    def test_binary(self):
        self.assertEqual(self.check_export(sample(body=b'\0'))[0]['kind'], 'unscanned')

    def test_invalid(self):
        for entries in [[], sample('Assets/../X'), sample()[:-1], sample()*2,
                        sample()+sample('Assets/kit/tool.cs', guid=B),
                        [('bad', b'')], sample()[:1]+sample(guid=B)[1:]]:
            with self.subTest(entries=entries), self.assertRaises(ValueError):
                self.check_export(entries)


def audit_bytes(data):
    import tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / 'test.unitypackage'
        path.write_bytes(data)
        return audit(path, ['Assets/Kit'])


if __name__ == '__main__':
    unittest.main()

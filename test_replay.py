import io
import json
import tarfile
import unittest
import zipfile

from gui import inspect
from examples import archive, sample
from replay import groups, build_pair


class ReplayTests(unittest.TestCase):
    def test_shared_target_and_privacy(self):
        ref = b'guid: ' + b'9'*32
        data = archive(sample('Assets/Confidential.prefab', ref+b'\n'+ref) +
                       sample('Assets/Private.mat', ref, 'b'*32))
        items = groups(inspect(data, 'Assets/Restricted'))
        self.assertEqual(len(items), 1)
        (kind, _), sources = items[0]
        self.assertEqual(len(sources), 2)
        with zipfile.ZipFile(io.BytesIO(build_pair(kind, len(sources)))) as bundle:
            for name in bundle.namelist():
                payload = bundle.read(name)
                if name.endswith('.unitypackage'):
                    with tarfile.open(fileobj=io.BytesIO(payload)) as tar:
                        payload = b''.join(m.name.encode()+tar.extractfile(m).read() for m in tar)
                for token in [b'Confidential', b'Private', b'9'*32, b'b'*32]:
                    self.assertNotIn(token, payload)

    def test_both_kinds(self):
        for kind in ['external-path', 'external-guid']:
            with zipfile.ZipFile(io.BytesIO(build_pair(kind, 3))) as z:
                self.assertEqual(json.loads(z.read('result.json')), dict(kind=kind,before=3,after=0))
                before = inspect(z.read('before.unitypackage'), '')
                after = inspect(z.read('after.unitypackage'), '')
                self.assertEqual([x['kind'] for x in before['findings']], [kind]*3)
                self.assertEqual(after['findings'], [])
                self.assertEqual(set(after['assets']) - set(before['assets']), {'Assets/Example/Target.txt'})

    def test_rejects_custom_content(self):
        for kind, count in [('private', 1), ('external-guid', True), ('external-path', 257),
                            ('external-guid', 0), ('external-path', 'secret')]:
            with self.assertRaises(ValueError):
                build_pair(kind, count)

    def test_outside_root_is_not_a_reference(self):
        self.assertEqual(groups(inspect(archive(sample()), 'Assets/Other')), [])

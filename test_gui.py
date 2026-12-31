import json
import threading
import unittest
from http.client import HTTPConnection

from gui import example, inspect, make_server


class GuiTests(unittest.TestCase):
    def test_scopes(self):
        self.assertEqual(len(inspect(example(), '')['findings']), 2)
        with self.assertRaises(ValueError):
            inspect(example(), 'Assets/../Other')

    def test_loopback(self):
        with make_server() as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                def post(origin, data):
                    client = HTTPConnection(server.host, timeout=5)
                    try:
                        client.request('POST', server.prefix + 'scan', data,
                                       {'Origin': origin, 'X-Root': 'Assets%2FKit'})
                        response = client.getresponse()
                        return response.status, response.read()
                    finally:
                        client.close()

                origin = 'http://' + server.host
                self.assertEqual(post('https://example.org', example())[0], 403)
                self.assertEqual(post(origin, b'broken')[0], 400)
                status, payload = post(origin, example())
                self.assertEqual(status, 200)
                self.assertEqual(len(json.loads(payload)['findings']), 3)
            finally:
                server.shutdown()
                thread.join()

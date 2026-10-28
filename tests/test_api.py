import contextlib
import http.client
import io
import json
from pathlib import Path
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from http.server import ThreadingHTTPServer
from unittest.mock import patch

import app


class APITests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.path_patch = patch.object(app, 'DATA_FILE', Path(self.directory.name) / 'messages.json')
        self.path_patch.start()
        self.log_patch = patch.object(app.APIHandler, 'log_message', lambda *args: None)
        self.log_patch.start()
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), app.APIHandler)
        self.thread = threading.Thread(target=self.server.serve_forever, kwargs={'poll_interval': 0.01})
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.log_patch.stop()
        self.path_patch.stop()
        self.directory.cleanup()

    def request(self, method, path, payload=None, raw=None):
        connection = http.client.HTTPConnection('127.0.0.1', self.server.server_port, timeout=5)
        body = raw if raw is not None else (json.dumps(payload) if payload is not None else None)
        connection.request(method, path, body, {'Content-Type': 'application/json'})
        response = connection.getresponse()
        status, data = response.status, json.loads(response.read())
        connection.close()
        return status, data

    def test_health(self):
        for path in ('/', '/health'):
            status, data = self.request('GET', path)
            self.assertEqual(status, 200)
            self.assertEqual(data['status'], 'active')

    def test_empty_list(self):
        self.assertEqual(self.request('GET', '/messages'), (200, {'messages': [], 'total': 0}))

    def test_create_read_delete(self):
        status, data = self.request('POST', '/messages', {'message': '  Pesan pertama  '})
        self.assertEqual(status, 201)
        self.assertEqual(data['message']['message'], 'Pesan pertama')
        self.assertIn('created_at', data['message'])
        self.assertEqual(self.request('GET', '/messages')[1]['total'], 1)
        self.assertEqual(self.request('DELETE', '/messages?index=0')[0], 200)
        self.assertEqual(self.request('GET', '/messages')[1]['total'], 0)

    def test_invalid_post(self):
        for payload in ({}, {'message': ''}, {'message': ' '}, {'message': 'x' * 501},
                        {'message': 12}, {'message': None}, [], 'text'):
            with self.subTest(payload=payload):
                self.assertEqual(self.request('POST', '/messages', payload)[0], 400)
        self.assertEqual(self.request('POST', '/messages', raw='{broken')[0], 400)

    def test_message_at_limit(self):
        self.assertEqual(self.request('POST', '/messages', {'message': 'x' * 500})[0], 201)

    def test_delete_validation(self):
        for path, expected in (('/messages', 400), ('/messages?index=', 400),
                               ('/messages?index=abc', 400), ('/messages?index=-1', 404),
                               ('/messages?index=999', 404)):
            self.assertEqual(self.request('DELETE', path)[0], expected)

    def test_unknown_endpoint(self):
        for method in ('GET', 'POST', 'DELETE'):
            self.assertEqual(self.request(method, '/unknown', {'message': 'hello'})[0], 404)

    def test_two_messages_persist_across_server_restart(self):
        for message in ('Persistensi satu', 'Persistensi dua'):
            self.assertEqual(self.request('POST', '/messages', {'message': message})[0], 201)
        before = self.request('GET', '/messages')[1]
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), app.APIHandler)
        self.thread = threading.Thread(target=self.server.serve_forever, kwargs={'poll_interval': 0.01})
        self.thread.start()
        self.assertEqual(self.request('GET', '/messages')[1], before)

    def test_concurrent_writes_do_not_lose_messages(self):
        with ThreadPoolExecutor(max_workers=5) as executor:
            results = list(executor.map(
                lambda index: self.request('POST', '/messages', {'message': f'Pesan {index}'}), range(15)))
        self.assertTrue(all(status == 201 for status, _ in results))
        self.assertEqual(self.request('GET', '/messages')[1]['total'], 15)

    def test_corrupt_storage_is_not_silently_overwritten(self):
        app.DATA_FILE.write_text('corrupt', encoding='utf-8')
        self.assertEqual(self.request('GET', '/messages')[0], 500)
        self.assertEqual(self.request('POST', '/messages', {'message': 'new'})[0], 500)
        self.assertEqual(app.DATA_FILE.read_text(), 'corrupt')


if __name__ == '__main__':
    unittest.main()

"""Small, file-backed REST API for the Jenkins CI/CD lab."""
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import RLock
from urllib.parse import parse_qs, urlparse
import json
import os

DATA_FILE = Path(os.getenv('DATA_FILE', '/var/lib/backend_data/messages.json'))
DATA_LOCK = RLock()
MAX_BODY_BYTES = 16384


def read_messages():
    if not DATA_FILE.exists():
        return []
    messages = json.loads(DATA_FILE.read_text(encoding='utf-8'))
    if not isinstance(messages, list):
        raise ValueError('Stored data must be a list')
    return messages


def write_messages(messages):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    temporary = DATA_FILE.with_suffix('.tmp')
    temporary.write_text(json.dumps(messages, indent=2, ensure_ascii=False), encoding='utf-8')
    temporary.replace(DATA_FILE)


class APIHandler(BaseHTTPRequestHandler):
    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_json(200, {'status': 'ok'})

    def storage_error(self):
        self.send_json(500, {'error': 'Unable to read or write message storage'})

    def do_GET(self):
        path = urlparse(self.path).path
        if path in ('/', '/health'):
            return self.send_json(200, {'status': 'active', 'service': 'Backend API'})
        if path != '/messages':
            return self.send_json(404, {'error': 'Endpoint not found'})
        try:
            with DATA_LOCK:
                messages = read_messages()
            return self.send_json(200, {'messages': messages, 'total': len(messages)})
        except (OSError, ValueError):
            return self.storage_error()

    def do_POST(self):
        if urlparse(self.path).path != '/messages':
            return self.send_json(404, {'error': 'Endpoint not found'})
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if length <= 0 or length > MAX_BODY_BYTES:
                return self.send_json(400, {'error': 'Invalid request body size'})
            payload = json.loads(self.rfile.read(length).decode('utf-8'))
        except (ValueError, UnicodeDecodeError):
            return self.send_json(400, {'error': 'Invalid JSON request body'})
        if not isinstance(payload, dict) or not isinstance(payload.get('message'), str):
            return self.send_json(400, {'error': 'message must be a string'})
        message = payload['message'].strip()
        if not message:
            return self.send_json(400, {'error': 'message must not be empty'})
        if len(message) > 500:
            return self.send_json(400, {'error': 'message must be 500 characters or fewer'})
        item = {'message': message, 'created_at': datetime.now(timezone.utc).isoformat()}
        try:
            with DATA_LOCK:
                messages = read_messages()
                messages.append(item)
                write_messages(messages)
        except (OSError, ValueError):
            return self.storage_error()
        return self.send_json(201, {'status': 'created', 'message': item})

    def do_DELETE(self):
        parsed = urlparse(self.path)
        if parsed.path != '/messages':
            return self.send_json(404, {'error': 'Endpoint not found'})
        query = parse_qs(parsed.query, keep_blank_values=True)
        if 'index' not in query:
            return self.send_json(400, {'error': 'Missing index parameter'})
        try:
            index = int(query['index'][0])
        except (ValueError, IndexError):
            return self.send_json(400, {'error': 'Index must be an integer'})
        try:
            with DATA_LOCK:
                messages = read_messages()
                if index < 0 or index >= len(messages):
                    return self.send_json(404, {'error': 'Message not found'})
                removed = messages.pop(index)
                write_messages(messages)
        except (OSError, ValueError):
            return self.storage_error()
        return self.send_json(200, {'status': 'deleted', 'removed': removed})

    def log_message(self, fmt, *args):
        print(f'[{self.log_date_time_string()}] {fmt % args}', flush=True)


if __name__ == '__main__':
    port = int(os.getenv('PORT', '5000'))
    print(f'Backend API listening on 0.0.0.0:{port}', flush=True)
    ThreadingHTTPServer(('0.0.0.0', port), APIHandler).serve_forever()

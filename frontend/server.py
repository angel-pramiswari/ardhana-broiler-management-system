#!/usr/bin/env python3
"""
Simple HTTP Server untuk Frontend Ardhana Broiler
Jalankan: python3 server.py
"""
import http.server
import socketserver
import os

PORT = 3000
DIRECTORY = os.path.join(os.path.dirname(__file__), 'public')

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def do_GET(self):
        # Redirect root ke login
        if self.path == '/':
            self.send_response(302)
            self.send_header('Location', '/login.html')
            self.end_headers()
            return
        super().do_GET()

    def log_message(self, format, *args):
        pass  # Suppress logs

if __name__ == '__main__':
    with socketserver.TCPServer(('', PORT), Handler) as httpd:
        print(f"🌐 Frontend berjalan di http://localhost:{PORT}")
        print(f"📂 Serving: {DIRECTORY}")
        httpd.serve_forever()

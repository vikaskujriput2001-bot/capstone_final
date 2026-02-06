#!/usr/bin/env python3
"""
Simple HTTP Server for Project Pilot Web Interface
Serves static files from the web directory on port 3000
"""

import os
import sys
import io
import http.server
import socketserver
from pathlib import Path

# Fix encoding for Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

PORT = 3002  # Changed to avoid conflicts
WEB_DIR = Path(__file__).parent.absolute()

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)
    
    def end_headers(self):
        # Add CORS headers
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0')
        super().end_headers()
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

if __name__ == '__main__':
    with socketserver.TCPServer(("", PORT), MyHTTPRequestHandler) as httpd:
        print("Project Pilot Web Server")
        print(f"Serving on: http://localhost:{PORT}")
        print(f"Directory: {WEB_DIR}")
        print(f"\nOpen http://localhost:{PORT} in your browser")
        print(f"Make sure FastAPI server is running on http://localhost:8000\n")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped")

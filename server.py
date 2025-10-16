#!/usr/bin/env python3
"""
Simple Web Server for KG Construction System Interface

Serves the web interface on http://localhost:8000

Usage:
    python server.py
    
Then open: http://localhost:8000 in your browser

Author: Martin Rodrigo Morales
Date: October 2025
"""

import http.server
import socketserver
import os
from pathlib import Path

PORT = 8000
DIRECTORY = "web"

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)
    
    def end_headers(self):
        # Add CORS headers for local development
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
        super().end_headers()

def main():
    """Start the web server."""
    
    # Check if web directory exists
    if not os.path.exists(DIRECTORY):
        print(f"❌ Error: '{DIRECTORY}' directory not found!")
        print(f"   Current directory: {os.getcwd()}")
        return
    
    # Start server
    with socketserver.TCPServer(("", PORT), MyHTTPRequestHandler) as httpd:
        print("\n" + "="*70)
        print("🚀 KG Construction System - Web Interface Server")
        print("="*70)
        print(f"\n✅ Server running at: http://localhost:{PORT}")
        print(f"📁 Serving files from: {os.path.abspath(DIRECTORY)}/")
        print("\n💡 Tips:")
        print("   • Open http://localhost:8000 in your browser")
        print("   • Press Ctrl+C to stop the server")
        print("   • Refresh browser to see changes")
        print("\n" + "="*70 + "\n")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\n👋 Server stopped. Goodbye!")
            httpd.shutdown()

if __name__ == "__main__":
    main()

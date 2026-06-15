#!/usr/bin/env python3
"""Static file server for the calendar app. Honors the PORT env var (preview) or arg, default 8765."""
import os
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

DIR = "/Users/karamnirwan/Documents/Claude Calendar Project"
PORT = int(os.environ.get("PORT") or (sys.argv[1] if len(sys.argv) > 1 else 8765))

handler = partial(SimpleHTTPRequestHandler, directory=DIR)
print(f"Serving {DIR} at http://localhost:{PORT}")
ThreadingHTTPServer(("0.0.0.0", PORT), handler).serve_forever()

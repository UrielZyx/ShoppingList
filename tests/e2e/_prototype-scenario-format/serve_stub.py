"""Starts the stub API on a fixed port so the C# prototype (and curl) can talk to it: python3 serve_stub.py"""
import stub_api, time
from http.server import ThreadingHTTPServer
import threading
srv = ThreadingHTTPServer(("127.0.0.1", 8080), stub_api.H)
print("stub API on http://localhost:8080 (Ctrl+C to stop)")
srv.serve_forever()

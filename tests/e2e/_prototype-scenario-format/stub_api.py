"""PROTOTYPE stub of the shopping-list API: in memory, throwaway. The caller is named by the X-Actor header."""
import json, threading, itertools
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LISTS = {}          # id -> {id, name, owner, members, items: {name: purchased}}
_ids = itertools.count(1)

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, code, body=None):
        self.send_response(code); self.send_header("Content-Type", "application/json"); self.end_headers()
        if body is not None: self.wfile.write(json.dumps(body).encode())
    def _body(self):
        if "chunked" in (self.headers.get("Transfer-Encoding") or "").lower():   # newer .NET sends chunked bodies
            raw = b""
            while True:
                size = int(self.rfile.readline().strip().split(b";")[0] or b"0", 16)
                if size == 0: self.rfile.readline(); break
                raw += self.rfile.read(size); self.rfile.readline()
            return json.loads(raw) if raw else {}
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n)) if n else {}
    def _visible(self, lid, user):
        l = LISTS.get(lid)
        return l if l and (l["owner"] == user or user in l["members"]) else None   # "not found", never "forbidden"
    def _route(self, method):
        try: self._route2(method)
        except (KeyError, ValueError) as e: self._send(400, {"error": f"bad request: {e}"})
    def _route2(self, method):
        user = self.headers.get("X-Actor"); parts = self.path.strip("/").split("/")
        if not user: return self._send(401, {"error": "unauthenticated"})
        if parts == ["lists"] and method == "POST":
            b = self._body(); lid = str(next(_ids))
            LISTS[lid] = {"id": lid, "name": b["name"], "owner": user, "members": set(), "items": {i: False for i in b.get("items", [])}}
            return self._send(201, {"id": lid, "name": b["name"]})
        if parts == ["lists"] and method == "GET":
            return self._send(200, [{"id": l["id"], "name": l["name"]} for l in LISTS.values() if l["owner"] == user or user in l["members"]])
        if len(parts) >= 2 and parts[0] == "lists":
            l = self._visible(parts[1], user)
            if not l: return self._send(404, {"error": "not found"})
            if len(parts) == 2 and method == "GET":
                return self._send(200, {"id": l["id"], "name": l["name"], "items": [{"name": n, "purchased": p} for n, p in l["items"].items()]})
            if len(parts) == 2 and method == "DELETE":
                if l["owner"] != user: return self._send(404, {"error": "not found"})
                del LISTS[l["id"]]; return self._send(204)
            if parts[2:3] == ["members"] and method == "POST":
                if l["owner"] != user: return self._send(404, {"error": "not found"})
                l["members"].add(self._body()["user"]); return self._send(204)
            if parts[2:3] == ["items"] and len(parts) == 4 and method == "PUT":
                if parts[3] not in l["items"]: return self._send(404, {"error": "not found"})
                l["items"][parts[3]] = bool(self._body()["purchased"]); return self._send(204)
        self._send(404, {"error": "not found"})
    def do_GET(self): self._route("GET")
    def do_POST(self): self._route("POST")
    def do_PUT(self): self._route("PUT")
    def do_DELETE(self): self._route("DELETE")

def start():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{srv.server_address[1]}"

#!/usr/bin/env python3
"""PROTOTYPE runner for the YAML/JSON candidates: schema check, cross-reference check, then execute against the stub API.
Usage: python3 run.py scenarios/yaml/*.yaml scenarios/json/*.json scenarios/broken/*.yaml"""
import sys, json, glob, pathlib, uuid, urllib.request, urllib.error
import yaml, jsonschema
import stub_api

SCHEMA = json.loads((pathlib.Path(__file__).parent / "schema/scenario.schema.json").read_text())
VERBS = ["hasList", "deletes", "seesNoLists", "shares", "marksPurchased", "unmarksPurchased", "sees"]

def load(path):
    text = pathlib.Path(path).read_text()
    return json.loads(text) if str(path).endswith(".json") else yaml.safe_load(text)

def schema_errors(doc):
    v = jsonschema.Draft7Validator(SCHEMA)
    out = []
    for e in sorted(v.iter_errors(doc), key=lambda e: list(e.path)):
        where = "/".join(str(p) for p in e.path) or "(root)"
        out.append(f"{where}: {e.message[:160]}")
    return out

def cross_ref_errors(doc):
    """Checks a JSON Schema cannot express: actors declared, lists created or shared before use."""
    errs, declared = [], doc.get("actors")
    can_see = {}   # actor -> set of list names they have access to
    for i, s in enumerate(doc["steps"], 1):
        a = s["actor"]
        if declared is not None and a not in declared: errs.append(f"step {i}: actor {a} is not declared in 'actors'")
        if "shares" in s and declared is not None and s["with"] not in declared: errs.append(f"step {i}: actor {s['with']} is not declared in 'actors'")
        verb = next(v for v in VERBS if v in s)
        if verb == "hasList": can_see.setdefault(a, set()).add(s["hasList"])
        elif verb in ("deletes", "shares", "sees"):
            name = s[verb]
            if name not in can_see.get(a, set()): errs.append(f"step {i}: {a} uses list {name} before creating it or having it shared")
            if verb == "shares": can_see.setdefault(s["with"], set()).add(name)
        elif verb in ("marksPurchased", "unmarksPurchased"):
            if s["in"] not in can_see.get(a, set()): errs.append(f"step {i}: {a} uses list {s['in']} before creating it or having it shared")
    return errs

class Api:
    """The API driver: a person talking to the API. A real driver would use the generated client."""
    def __init__(self, base): self.base = base
    def call(self, user, method, path, body=None):
        req = urllib.request.Request(self.base + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                     headers={"X-Actor": user, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as r: raw = r.read(); return r.status, json.loads(raw) if raw else None
        except urllib.error.HTTPError as e: raw = e.read(); return e.code, json.loads(raw) if raw else None

def execute(doc, api):
    run = uuid.uuid4().hex[:6]; users = {}
    who = lambda a: users.setdefault(a, f"{a}-{run}")      # fresh unique user per scenario run
    def find(a, name):
        _, lists = api.call(who(a), "GET", "/lists")
        match = [l for l in lists if l["name"] == name]
        assert match, f"{a} sees no list named {name}"
        return match[0]["id"]
    for i, s in enumerate(doc["steps"], 1):
        a = s["actor"]; verb = next(v for v in VERBS if v in s)
        if verb == "hasList": code, _ = api.call(who(a), "POST", "/lists", {"name": s["hasList"], "items": s.get("items", [])}); assert code == 201, code
        elif verb == "deletes": code, _ = api.call(who(a), "DELETE", f"/lists/{find(a, s['deletes'])}"); assert code == 204, code
        elif verb == "seesNoLists": _, lists = api.call(who(a), "GET", "/lists"); assert lists == [], f"expected no lists, saw {lists}"
        elif verb == "shares": code, _ = api.call(who(a), "POST", f"/lists/{find(a, s['shares'])}/members", {"user": who(s["with"])}); assert code == 204, code
        elif verb in ("marksPurchased", "unmarksPurchased"):
            lid = find(a, s["in"])
            for item in s[verb]: code, _ = api.call(who(a), "PUT", f"/lists/{lid}/items/{item}", {"purchased": verb == "marksPurchased"}); assert code == 204, code
        elif verb == "sees":
            _, l = api.call(who(a), "GET", f"/lists/{find(a, s['sees'])}")
            got_un = sorted(x["name"] for x in l["items"] if not x["purchased"]); got_pu = sorted(x["name"] for x in l["items"] if x["purchased"])
            if "unpurchased" in s: assert got_un == sorted(s["unpurchased"]), f"step {i}: {a} sees unpurchased {got_un}, expected {sorted(s['unpurchased'])}"
            if "purchased" in s: assert got_pu == sorted(s["purchased"]), f"step {i}: {a} sees purchased {got_pu}, expected {sorted(s['purchased'])}"

if __name__ == "__main__":
    api = Api(stub_api.start()); failed = 0
    paths = [q for a in sys.argv[1:] for q in (sorted(glob.glob(a)) or [a])]   # PowerShell does not expand globs
    for path in paths:
        doc = load(path); errs = schema_errors(doc)
        if not errs: errs = cross_ref_errors(doc)
        if errs: print(f"INVALID  {path}"); [print("           " + e) for e in errs]; failed += 1; continue
        try: execute(doc, api); print(f"PASS     {path}")
        except AssertionError as e: print(f"FAIL     {path}: {e}"); failed += 1
    sys.exit(1 if failed and not any("broken" in p for p in paths) else 0)

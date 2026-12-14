#!/usr/bin/env python3
"""C Practice web app. Serves the page, and compiles and runs your C code with gcc.

Run:  python3 server.py   then open http://127.0.0.1:8000
Needs: python3 and gcc. Listens on 127.0.0.1 only (this machine).
"""
import json
import os
import re
import shutil
import subprocess
import tempfile
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

BASE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE, "data", "public.json"), encoding="utf-8") as f:
    PUBLIC = json.load(f)
with open(os.path.join(BASE, "data", "private.json"), encoding="utf-8") as f:
    PRIVATE = {p["id"]: p for p in json.load(f)}

FILE_OK = re.compile(r"^[A-Za-z0-9_]{1,30}\.(c|h)$")
MAX_TOTAL = 100_000  # characters of source accepted per run


def run_exercise(ex_id, files):
    priv = PRIVATE.get(ex_id)
    if priv is None:
        return {"error": "Unknown exercise."}
    if not isinstance(files, dict) or not files:
        return {"error": "No files submitted."}
    if sum(len(str(v)) for v in files.values()) > MAX_TOTAL:
        return {"error": "Code is too large."}
    for name, content in files.items():
        if not FILE_OK.match(name) or not isinstance(content, str):
            return {"error": f"Bad file name: {name}"}

    work = tempfile.mkdtemp(prefix="cprac_")
    try:
        for name, content in files.items():
            with open(os.path.join(work, name), "w", encoding="utf-8") as f:
                f.write(content)
        c_files = [n for n in files if n.endswith(".c")]
        if not c_files:
            return {"compile_ok": False, "compile_output": "There is no .c file to compile."}

        exe = os.path.join(work, "prog")
        try:
            c = subprocess.run(
                ["gcc", "-std=c17", "-Wall", "-Wextra", "-pthread", "-o", exe] + c_files + ["-lm"],
                cwd=work, capture_output=True, text=True, timeout=30)
        except subprocess.TimeoutExpired:
            return {"compile_ok": False, "compile_output": "Compilation took too long."}
        compile_output = (c.stdout + c.stderr).strip()
        if c.returncode != 0:
            return {"compile_ok": False, "compile_output": compile_output}

        results = []
        for n, t in enumerate(priv["tests"], 1):
            env = dict(os.environ)
            env.pop("GREETING_PREFIX", None)
            env.update(t.get("env", {}))
            try:
                p = subprocess.run([exe] + t.get("args", []), input=t["stdin"], capture_output=True,
                                   text=True, cwd=work, env=env, timeout=5)
                got = p.stdout
                passed = got == t["expected"]
            except subprocess.TimeoutExpired:
                got = "(program ran for more than 5 seconds)"
                passed = False
            row = {"n": n, "pass": passed}
            if not passed:
                row.update({"stdin": t["stdin"], "args": t.get("args", []),
                            "expected": t["expected"], "got": got})
            results.append(row)
        return {"compile_ok": True, "compile_output": compile_output,
                "passed": sum(r["pass"] for r in results), "total": len(results), "results": results}
    finally:
        shutil.rmtree(work, ignore_errors=True)


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, code=200):
        self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def do_GET(self):
        u = urlparse(self.path)
        if u.path in ("/", "/index.html"):
            with open(os.path.join(BASE, "static", "index.html"), "rb") as f:
                self._send(200, f.read(), "text/html; charset=utf-8")
        elif u.path == "/api/exercises":
            self._json(PUBLIC)
        elif u.path == "/api/solution":
            try:
                ex_id = int(parse_qs(u.query).get("id", ["0"])[0])
            except ValueError:
                return self._json({"error": "bad id"}, 400)
            priv = PRIVATE.get(ex_id)
            if priv is None:
                return self._json({"error": "unknown exercise"}, 404)
            self._json({"solution": priv["solution"]})
        else:
            self._send(404, b"Not found", "text/plain; charset=utf-8")

    def do_POST(self):
        if urlparse(self.path).path != "/api/run":
            return self._send(404, b"Not found", "text/plain; charset=utf-8")
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length) or b"{}")
            result = run_exercise(int(data.get("id", 0)), data.get("files", {}))
        except (ValueError, TypeError):
            result = {"error": "Could not read the request."}
        self._json(result)

    def log_message(self, fmt, *args):
        pass  # keep the terminal quiet


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    if shutil.which("gcc") is None:
        print("Warning: gcc was not found. Install gcc before running code.")
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"C practice running at http://127.0.0.1:{port}   (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")

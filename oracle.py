#!/usr/bin/env python3
"""Independent cross-check for Blood Oracle.

Oracle is the read frame, so its cross-check proves the frame's
three laws:

- the allowlist is real: a submission-shaped method name earns
  method_not_allowed, and the stub's request count proves the
  spell made no wire contact at all;
- the payload is verbatim: the PAYLOAD line must equal the
  response body byte for byte in the lab, and must parse to the
  same JSON as this script's own control response on the live
  pinned queries;
- the envelope is honest: status, ledger reference, and the
  validated flag render from the response's own fields.

The lab double is a small stub in this script (the court's
path-only Blood Mock cannot count requests). Live pinned
queries — a ledger by index, a transaction by hash, an account
at a pinned ledger — compare payloads by parsed JSON equality,
since a pinned read cannot change between the two calls. The
server_info case compares only its stable fields, and the
script says so where it does it: uptime, peer count, and the
validated ledger move between any two reads.

Usage: python3 oracle.py check
Every line must read AGREE.
"""

import json
import os
import subprocess
import sys
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

for _k in list(os.environ):
    if "proxy" in _k.lower():
        del os.environ[_k]
os.environ["NO_PROXY"] = "*"

HERE = os.path.dirname(os.path.abspath(__file__))
SPELL = os.path.join(HERE, "blood_oracle")
PORT = 8924
NODE = "http://s.altnet.rippletest.net:51234/"
PIN = 794088
FAUCET_TX = "4BABC10C7471DB649B14AB0F06296B85182BE48E6C785ABA13A9B9FCDD9E0F65"
QUIET = "r4p5dvZ9qg4Uy5Ct8GZFDkqmvam52rvEML"

STATE = {"count": 0, "body": ""}


class Stub(BaseHTTPRequestHandler):
    def do_POST(self):
        STATE["count"] += 1
        self.rfile.read(int(self.headers.get("Content-Length", 0)))
        data = STATE["body"].encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


def rpc(body_obj, url=NODE):
    req = urllib.request.Request(url, data=json.dumps(body_obj).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode()


def run_spell(args):
    return subprocess.run([SPELL] + args, capture_output=True, text=True, timeout=90)


def report(name, ok, detail=""):
    print(f"{'AGREE' if ok else 'DISAGREE'} {name}")
    if not ok and detail:
        print(f"  {detail}")
    return ok


def envelope_of(result):
    idx = result.get("ledger_current_index", result.get("ledger_index"))
    return idx, result.get("validated")


def payload_line(proc):
    for line in proc.stdout.splitlines():
        if line.startswith("PAYLOAD "):
            return line[len("PAYLOAD "):]
    return None


def main():
    if len(sys.argv) != 2 or sys.argv[1] != "check":
        print("usage: python3 oracle.py check")
        return 2
    results = []
    lab_url = f"http://127.0.0.1:{PORT}/"
    recorded = rpc({"method": "ledger", "params": [{"ledger_index": PIN}]})
    STATE["body"] = recorded.strip()

    server = HTTPServer(("127.0.0.1", PORT), Stub)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        proc = run_spell(["fixtures/policy-lab.txt", "ledger",
                          json.dumps({"ledger_index": PIN}), lab_url])
        lines = proc.stdout.splitlines()
        ok = (proc.returncode == 0 and len(lines) == 3
              and lines[0] == f"ORACLE method=ledger status=success ledger_index={PIN} validated=true error=-"
              and lines[1] == "PAYLOAD " + STATE["body"])
        results.append(report("lab payload verbatim", ok, f"stdout={proc.stdout!r}"))

        STATE["count"] = 0
        proc = run_spell(["fixtures/policy-lab.txt", "submit",
                          json.dumps({"tx_blob": "00"}), lab_url])
        ok = (proc.returncode == 2
              and proc.stdout == "ORACLE_ERROR error=method_not_allowed method=submit\n"
              and STATE["count"] == 0)
        results.append(report("submit refused before wire", ok,
                              f"exit={proc.returncode} count={STATE['count']} stdout={proc.stdout!r}"))

        proc = run_spell(["fixtures/policy-deny.txt", "ledger",
                          json.dumps({"ledger_index": PIN}), lab_url])
        results.append(report("deny before wire",
                              proc.stdout == f"DENY rule=cleartext_http url={lab_url}\n"
                              and proc.returncode == 1,
                              f"exit={proc.returncode} stdout={proc.stdout!r}"))
    finally:
        server.shutdown()

    pinned = [
        ("ledger", {"ledger_index": PIN}, "live pinned ledger payload"),
        ("tx", {"transaction": FAUCET_TX}, "live pinned tx payload"),
        ("account_info", {"account": QUIET, "ledger_index": PIN},
         "live pinned account payload"),
    ]
    for method, params, name in pinned:
        control = json.loads(rpc({"method": method, "params": [params]}))
        proc = run_spell(["fixtures/policy-testnet.txt", method, json.dumps(params)])
        payload = payload_line(proc)
        ok = proc.returncode == 0 and payload is not None
        if ok:
            try:
                ok = json.loads(payload) == control
            except json.JSONDecodeError:
                ok = False
        results.append(report(name, ok, f"stdout={proc.stdout[:200]!r}"))

    control = json.loads(rpc({"method": "server_info", "params": [{}]}))
    proc = run_spell(["fixtures/policy-testnet.txt", "server_info", "{}"])
    payload = payload_line(proc)
    ok = False
    if proc.returncode == 0 and payload is not None:
        got = json.loads(payload)
        ok = (got["result"]["info"]["build_version"]
              == control["result"]["info"]["build_version"]
              and got["result"]["info"]["network_id"]
              == control["result"]["info"]["network_id"]
              and proc.stdout.splitlines()[0].endswith("ledger_index=- validated=- error=-"))
    results.append(report("live server_info stable fields", ok,
                          f"stdout={proc.stdout[:200]!r}"))

    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())

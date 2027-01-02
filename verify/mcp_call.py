#!/usr/bin/env python3
"""Call Madium MCP tools through madium-mcp.exe (stdio JSON-RPC)."""
import json
import os
import subprocess
import sys
import threading
import time

MCP = r"C:\Users\Administrator\AppData\Local\Madium\MCP\madium-mcp.exe"


def call(method, params=None, timeout=20):
    p = subprocess.Popen(
        [MCP],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        creationflags=0x08000000,
    )
    out = []
    err = []

    def rd(stream, buf):
        for line in iter(stream.readline, b""):
            buf.append(line)

    t1 = threading.Thread(target=rd, args=(p.stdout, out), daemon=True)
    t2 = threading.Thread(target=rd, args=(p.stderr, err), daemon=True)
    t1.start()
    t2.start()

    def send(obj):
        p.stdin.write((json.dumps(obj) + "\n").encode())
        p.stdin.flush()

    send({"jsonrpc": "2.0", "id": 1, "method": "initialize",
          "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                     "clientInfo": {"name": "probe", "version": "1.0"}}})
    send({"jsonrpc": "2.0", "method": "notifications/initialized"})
    _dl = float(os.environ.get("MCP_DELAY", "0"))
    if _dl:
        time.sleep(_dl)
    send({"jsonrpc": "2.0", "id": 2, "method": method, "params": params or {}})
    deadline = time.time() + timeout
    while time.time() < deadline:
        if any(b'"id":2' in l or b'"id": 2' in l for l in out):
            break
        time.sleep(0.1)
    try:
        p.kill()
    except Exception:
        pass
    msgs = []
    for l in out:
        try:
            msgs.append(json.loads(l.decode("utf-8", "replace")))
        except Exception:
            pass
    res = [m for m in msgs if m.get("id") == 2]
    return res[0] if res else {"error": "no response", "raw": b"".join(out)[:500].decode("utf-8", "replace"), "stderr": b"".join(err)[:500].decode("utf-8", "replace")}


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "tools":
        r = call("tools/list")
    elif len(sys.argv) > 1 and sys.argv[1] == "resources":
        r = call("resources/list")
    elif len(sys.argv) > 1 and sys.argv[1] == "call":
        name = sys.argv[2]
        args = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
        r = call("tools/call", {"name": name, "arguments": args})
    elif len(sys.argv) > 1 and sys.argv[1] == "read":
        r = call("resources/read", {"uri": sys.argv[2]})
    else:
        r = call("tools/call", {"name": "runtime_status", "arguments": {}})
    print(json.dumps(r, indent=2))

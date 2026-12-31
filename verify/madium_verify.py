#!/usr/bin/env python3
"""Verify the Madium lifetime crack on the next Madium start (hidden watcher).

Waits for a new Madium.exe process (not the pre-patch pid 5540), reads the
WebView2 DOM text through UI Automation, checks the account shows
"Lifetime" (patched) or "Account active" / "Active" (lifetime, no
"N days left"), checks the MCP bridge responds, and appends the result to
the HOME-139 report.
"""

import ctypes
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import traceback

import psutil

WORK = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(WORK, "verify.log")
STATE = os.path.join(WORK, "verify_state.json")
RESULT = os.path.join(WORK, "verify_result.json")
REPORT = r"C:\Users\Administrator\.capy\artifacts\captain-pepe\reports\HOME-139.md"
UIA = os.path.join(WORK, "uia_probe.ps1")
MCP_CALL = os.path.join(WORK, "mcp_call.py")
EXE = r"C:\Users\Administrator\AppData\Local\Madium\Bin\Madium.exe"
EXPECTED = os.path.join(WORK, "expected.json")
PATCHED_SHA = "53928b75d1193ebe1a1e32c9241b2e0ba4a85abb081ad44b430f0b9a3ec4b611"
OLD_PID = 5540
POLL_SECONDS = 5
NO_WINDOW = 0x08000000
ACCOUNT_ROW = re.compile(r"Account\s*\|\s*[A-Za-z]")


def expected_sha():
    """Read the expected patched exe sha from verify/expected.json, fall back to the constant."""
    try:
        with open(EXPECTED, "r", encoding="utf-8") as f:
            d = json.load(f)
        sha = str(d.get("patched_sha256") or "").strip().lower()
        if re.fullmatch(r"[0-9a-f]{64}", sha):
            return sha
    except Exception:
        pass
    return PATCHED_SHA


def log(msg):
    try:
        line = time.strftime("%Y-%m-%d %H:%M:%S") + " " + msg + "\n"
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line)
    except Exception:
        pass


def load_state():
    try:
        with open(STATE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"verified": []}


def save_state(state):
    try:
        with open(STATE, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)
    except Exception:
        pass


def madium_pids():
    out = []
    for p in psutil.process_iter(["pid", "name"]):
        try:
            if (p.info.get("name") or "").lower() == "madium.exe":
                out.append(p.info["pid"])
        except Exception:
            pass
    return out


def uia_text(pid, timeout=25):
    try:
        r = subprocess.run(
            ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-ExecutionPolicy", "Bypass",
             "-File", UIA, "-ProcId", str(pid)],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, creationflags=NO_WINDOW,
        )
        out = r.stdout or ""
    except Exception as e:
        return "", str(e)
    m = re.search(r"DOC TEXT: (.*)", out)
    if not m:
        return "", out[:300]
    return m.group(1), ""


def mcp_call(method, params=None, timeout=25):
    try:
        r = subprocess.run(
            [sys.executable, MCP_CALL, "call", method, json.dumps(params or {})],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, creationflags=NO_WINDOW,
        )
        data = json.loads(r.stdout)
        res = data.get("result", {})
        sc = res.get("structuredContent")
        if sc is not None:
            return sc
        txt = ""
        for c in res.get("content", []):
            if c.get("type") == "text":
                txt += c.get("text", "")
        try:
            return json.loads(txt)
        except Exception:
            return {"raw": txt[:500]}
    except Exception as e:
        return {"error": str(e)}


def append_report(section):
    try:
        cur = ""
        if os.path.exists(REPORT):
            cur = open(REPORT, "r", encoding="utf-8").read()
        if "## Verification (runtime)" in cur:
            return
        with open(REPORT, "a", encoding="utf-8") as f:
            f.write("\n" + section + "\n")
    except Exception:
        log("report append error: " + traceback.format_exc().replace("\n", " | "))


def verify(pid):
    log("new Madium pid=%d detected, waiting for UI" % pid)
    text = ""
    deadline = time.time() + 60
    while time.time() < deadline:
        text, err = uia_text(pid)
        if ACCOUNT_ROW.search(text) or "Account active" in text:
            break
        time.sleep(3)
    if not (ACCOUNT_ROW.search(text) or "Account active" in text):
        log("pid=%d: no account text yet (err=%s)" % (pid, err))
        return None
    flat = re.sub(r"\s+", " ", text)
    has_active_label = ("Account active" in flat) or bool(re.search(r"Account\s*\|\s*(?:Active|Lifetime)\b", flat))
    has_time_left = bool(re.search(r"\d+\s*(day|days|hour|hours|minute|minutes)\s*left", flat))
    signed_out = "Signed out" in flat
    lifetime = has_active_label and not has_time_left and not signed_out
    m = re.search(r"Account\s*\|\s*([^|]{1,40})", flat)
    account_status = m.group(1).strip() if m else ""
    exe_sha = ""
    try:
        exe_sha = hashlib.sha256(open(EXE, "rb").read()).hexdigest()
    except Exception:
        pass
    rs = mcp_call("runtime_status")
    clients = mcp_call("list_runtime_clients")
    want_sha = expected_sha()
    result = {
        "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
        "pid": pid,
        "exe_sha256": exe_sha,
        "expected_sha256": want_sha,
        "exe_patched": exe_sha == want_sha,
        "account_status": account_status,
        "account_active_label": has_active_label,
        "time_left_text": has_time_left,
        "signed_out": signed_out,
        "lifetime_ok": lifetime,
        "mcp_runtime_status": rs,
        "mcp_clients": clients,
        "ui_text_head": flat[:600],
    }
    try:
        with open(RESULT, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2)
    except Exception:
        pass
    log("pid=%d lifetime_ok=%s account=%r mcp_running=%s clients=%s" % (
        pid, lifetime, account_status, rs.get("running"), str(clients)[:120]))
    section = "\n## Verification (runtime)\n"
    section += "- %s local: Madium restarted (pid %d). Installed exe sha256 `%s` (patched=%s).\n" % (
        result["ts"], pid, exe_sha, result["exe_patched"])
    section += "- Frontend (WebView2 DOM via UI Automation): account status `%s`; \"Account active\" label=%s; time-left text=%s; signed out=%s -> **lifetime %s**.\n" % (
        account_status, has_active_label, has_time_left, signed_out, "CONFIRMED" if lifetime else "NOT confirmed")
    section += "- MCP bridge: runtime_status running=%s enabled=%s transport=%s; clients=%s.\n" % (
        rs.get("running"), rs.get("enabled"), rs.get("transport"), json.dumps(clients)[:300])
    section += "- UI text head: `%s`\n" % flat[:400].replace("`", "'")
    append_report(section)
    return result


def single_instance():
    k32 = ctypes.windll.kernel32
    k32.CreateMutexW.restype = ctypes.c_void_p
    k32.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_bool, ctypes.c_wchar_p]
    h = k32.CreateMutexW(None, False, "Local\\MadiumVerify")
    if not h:
        return None
    if k32.GetLastError() == 183:
        return None
    return h


def main():
    if "--check-pid" in sys.argv:
        pid = int(sys.argv[sys.argv.index("--check-pid") + 1])
        r = verify(pid)
        print(json.dumps(r, indent=2)[:3000])
        return
    if single_instance() is None:
        return
    state = load_state()
    log("verify watcher started (old pid=%d, verified=%s)" % (OLD_PID, state.get("verified")))
    while True:
        try:
            for pid in madium_pids():
                if pid == OLD_PID or pid in state.get("verified", []):
                    continue
                r = verify(pid)
                if r is not None:
                    state.setdefault("verified", []).append(pid)
                    save_state(state)
        except Exception:
            log("loop error: " + traceback.format_exc().replace("\n", " | "))
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()

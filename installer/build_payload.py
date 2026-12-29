#!/usr/bin/env python3
"""Build payload.zip for the cracked installer from an installed Madium folder.

Usage:
  python build_payload.py [--madium DIR] [--exe PATH] [--out payload.zip]

--madium  installed Madium folder (default: %LOCALAPPDATA%\\Madium)
--exe     patched Madium.exe to put in Bin/Madium.exe (default: patch <madium>\\Bin\\Madium.exe
          with madium_core; if it is already patched it is used as is)
--out     output zip (default: payload.zip next to this script)
"""
import argparse
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "patcher"))
import madium_core as mc  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--madium", default=os.path.join(os.environ.get("LOCALAPPDATA", r"C:\Users\Administrator\AppData\Local"), "Madium"))
    ap.add_argument("--exe", default=None)
    ap.add_argument("--out", default=os.path.join(HERE, "payload.zip"))
    a = ap.parse_args()

    if a.exe:
        exe_data = open(a.exe, "rb").read()
    else:
        exe_data = open(os.path.join(a.madium, "Bin", "Madium.exe"), "rb").read()
    v = mc.verify(exe_data)
    if not (v["license_patched"] and v["lifetime_text"] and v["brand_text"]):
        out, notes = mc.build_full(exe_data, lifetime=True, brand=True)
        if out is None:
            print("patch failed:", notes)
            return 1
        exe_data = out
        print("patched:", notes)
    print("exe sha256:", mc.sha256(exe_data))

    files = []
    for rel in ("MCP/madium-mcp.exe",):
        p = os.path.join(a.madium, rel)
        if os.path.isfile(p):
            files.append((p, rel))
    for sub in ("Tools/lsp", "Installer"):
        base = os.path.join(a.madium, sub)
        for dp, dn, fn in os.walk(base):
            if os.path.basename(dp) == "temp":
                continue
            for f in fn:
                if f == "install-state.json":
                    continue
                p = os.path.join(dp, f)
                rel = os.path.relpath(p, a.madium).replace("\\", "/")
                files.append((p, rel))
    files.append((os.path.join(ROOT, "autopatch", "madium_autopatch.py"), "AutoPatch/madium_autopatch.py"))
    files.append((os.path.join(ROOT, "patcher", "madium_core.py"), "AutoPatch/madium_core.py"))

    with zipfile.ZipFile(a.out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("Bin/Madium.exe", exe_data)
        for p, rel in files:
            z.write(p, rel)
    print("wrote %s (%d bytes, %d entries)" % (a.out, os.path.getsize(a.out), len(files) + 1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

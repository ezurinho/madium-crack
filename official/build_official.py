#!/usr/bin/env python3
"""Build the official-look cracked installer (Installer-1.1.2.exe).

It takes the original Madium installer (Installer-1.1.2.exe), pulls out the official
Flutter installer app from its PAYLOAD_CAB resource, and wraps it with a hidden watcher
that patches the installed Madium.exe (license + Lifetime + made by Ezur746) and copies the
AutoPatch files (the patched Madium app starts them).

Usage:
  python build_official.py --original PATH\\to\\Installer-1.1.2.exe [--out DIR]
"""
import argparse
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def extract_cab(original, work):
    import pefile
    pe = pefile.PE(original, fast_load=False)
    cab = None
    for e in pe.DIRECTORY_ENTRY_RESOURCE.entries:
        if e.id == 10:
            for e2 in e.directory.entries:
                for e3 in e2.directory.entries:
                    d = e3.data.struct
                    cab = pe.get_data(d.OffsetToData, d.Size)
    if not cab or cab[:4] != b"MSCF":
        raise SystemExit("PAYLOAD_CAB not found in " + original)
    cab_path = os.path.join(work, "payload.cab")
    with open(cab_path, "wb") as f:
        f.write(cab)
    out = os.path.join(work, "cab_out")
    os.makedirs(out, exist_ok=True)
    subprocess.run(["extrac32", "/E", "/L", out, cab_path], check=True)
    return out


def extract_icon(original, out_ico):
    import pefile
    pe = pefile.PE(original, fast_load=False)
    imgs = []
    for e in pe.DIRECTORY_ENTRY_RESOURCE.entries:
        if e.id == 3:
            for e2 in e.directory.entries:
                for e3 in e2.directory.entries:
                    d = e3.data.struct
                    imgs.append((e2.id, pe.get_data(d.OffsetToData, d.Size)))
    imgs.sort(key=lambda t: t[0])
    out = bytearray(struct.pack("<HHH", 0, 1, len(imgs)))
    offset = 6 + 16 * len(imgs)
    entries = bytearray()
    for iid, data in imgs:
        if data[:4] == b"\x89PNG":
            w, h = struct.unpack(">II", data[16:24])
        else:
            w = data[6] or 256
            h = data[7] or 256
        entries += struct.pack("<BBBBHHII", 0 if w >= 256 else w, 0 if h >= 256 else h, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
    out += entries
    for iid, data in imgs:
        out += data
    with open(out_ico, "wb") as f:
        f.write(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--original", required=True)
    ap.add_argument("--out", default=os.path.join(HERE, "dist"))
    a = ap.parse_args()
    work = tempfile.mkdtemp(prefix="madium_official_")
    try:
        cab_out = extract_cab(a.original, work)
        app_zip = os.path.join(work, "official_app.zip")
        with zipfile.ZipFile(app_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for dp, dn, fn in os.walk(cab_out):
                for f in fn:
                    p = os.path.join(dp, f)
                    z.write(p, os.path.relpath(p, cab_out).replace(os.sep, "/"))
        ico = os.path.join(work, "installer_original.ico")
        extract_icon(a.original, ico)
        ver = os.path.join(work, "version_info.txt")
        with open(ver, "w", encoding="utf-8") as f:
            f.write(
                "VSVersionInfo(\n  ffi=FixedFileInfo(filevers=(1,1,2,0), prodvers=(1,1,2,0), mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=(0,0)),\n"
                "  kids=[StringFileInfo([StringTable('040904B0', [\n"
                "    StringStruct('CompanyName', 'Madium'),\n    StringStruct('FileDescription', 'Madium Installer'),\n"
                "    StringStruct('FileVersion', '1.1.2'),\n    StringStruct('InternalName', 'Madium Installer'),\n"
                "    StringStruct('OriginalFilename', 'Installer-1.1.2.exe'),\n    StringStruct('ProductName', 'Madium Installer'),\n"
                "    StringStruct('ProductVersion', '1.1.2')])]), VarFileInfo([VarStruct('Translation', [1033, 1200])])])\n"
            )
        ap_out = os.path.join(work, "ap_dist")
        subprocess.run([
            sys.executable, "-m", "PyInstaller", "--noconfirm", "--onefile", "--windowed",
            "--name", "MadiumAutoPatch", "--paths", os.path.join(ROOT, "patcher"),
            "--distpath", ap_out, "--workpath", os.path.join(work, "ap_build"), "--specpath", os.path.join(work, "ap_build"),
            os.path.join(ROOT, "autopatch", "madium_autopatch.py"),
        ], check=True)
        ap_exe = os.path.join(ap_out, "MadiumAutoPatch.exe")
        cmd = [
            sys.executable, "-m", "PyInstaller", "--noconfirm", "--onefile", "--windowed", "--uac-admin",
            "--name", "Installer-1.1.2", "--icon", ico, "--version-file", ver,
            "--paths", os.path.join(ROOT, "patcher"),
            "--distpath", a.out, "--workpath", os.path.join(work, "build"), "--specpath", os.path.join(work, "build"),
            "--add-data", app_zip + ";.",
            "--add-data", os.path.join(ROOT, "autopatch", "madium_autopatch.py") + ";.",
            "--add-data", os.path.join(ROOT, "patcher", "madium_core.py") + ";.",
            "--add-data", ap_exe + ";.",
            os.path.join(HERE, "MadiumOfficialSetup.py"),
        ]
        subprocess.run(cmd, check=True)
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()

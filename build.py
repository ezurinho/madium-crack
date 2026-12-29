#!/usr/bin/env python3
"""Build the cracked installer and the patcher exes with PyInstaller.

Usage: python build.py [--patcher] [--installer]
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(HERE, "dist")
BUILD = os.path.join(HERE, "build")


def run(cmd):
    print(">", " ".join(cmd))
    r = subprocess.run(cmd)
    if r.returncode != 0:
        sys.exit(r.returncode)


def build_installer():
    payload = os.path.join(HERE, "installer", "payload.zip")
    if not os.path.isfile(payload):
        run([sys.executable, os.path.join(HERE, "installer", "build_payload.py")])
    icon = os.path.join(HERE, "assets", "madium.ico")
    logo = os.path.join(HERE, "assets", "madium_logo_big.png")
    src = os.path.join(HERE, "installer", "MadiumCrackedSetup.py")
    data = ["--add-data=%s;." % payload, "--add-data=%s;." % logo, "--add-data=%s;." % icon]
    for name, mode in (("Installer-1.1.2", "--windowed"), ("MadiumCrackedSetupCLI", "--console")):
        run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--onefile", mode, "--name", name,
             "--icon", icon, "--distpath", DIST, "--workpath", BUILD, "--specpath", BUILD] + data + [src])


def build_patcher():
    src = os.path.join(HERE, "patcher", "MadiumPatcher.py")
    for name, mode in (("MadiumPatcher", "--windowed"), ("MadiumPatcherCLI", "--console")):
        run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--onefile", mode, "--name", name,
             "--distpath", DIST, "--workpath", BUILD, "--specpath", BUILD, src])


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or "--installer" in args:
        build_installer()
    if not args or "--patcher" in args:
        build_patcher()

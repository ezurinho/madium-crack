# Madium Setup (cracked)

> **Legacy installer (v1.0 – v1.13).** The current release uses `official/MadiumOfficialSetup.py` (`Installer-1.1.2-crack.exe`) instead. This folder is kept for reference only.

Installs Madium 4.1.0 with the lifetime-patched exe already inside, so after install and open the account shows **Lifetime** and the header says **made by Ezur746** (no sign-in, no key needed). It also leaves auto-update working: the installer registers the `MadiumAutoPatch` task (every 2 min + at logon) and starts the hidden autopatch watcher, so if Madium updates itself the exe gets re-patched (license + Lifetime + brand) within 2 minutes.

## Files
- `dist/MadiumCrackedSetup.exe` — GUI installer (light theme, no console).
- `dist/MadiumCrackedSetupCLI.exe` — console version.
- `payload.zip` — the app files: `Bin/Madium.exe` (patched + Lifetime + brand, sha256 `f1232729e07246e57248f46e0367da7ab0f2c5a9904a420c91ae29d0ba80fd71`), `MCP/madium-mcp.exe`, `Tools/lsp/*`, `Installer/*` (launcher/repair files), `AutoPatch/madium_autopatch.py` + `AutoPatch/madium_core.py` (the autopatch).
- `MadiumCrackedSetup.py` — installer source.

## GUI usage
1. Double-click `MadiumCrackedSetup.exe`.
2. Install folder defaults to `C:\Users\Administrator\AppData\Local\Madium` (change it with Browse if you want).
3. Click **Install Madium**: it extracts the files, writes `Installer\install-state.json`, creates the Start Menu + Desktop shortcuts (`Madium.lnk` -> `Installer\MadiumInstaller.exe`, same as the official installer), registers the `MadiumAutoPatch` task + starts the hidden autopatch watcher (`AutoPatch\madium-autopatch.vbs`), verifies the installed exe sha256 and optionally launches Madium.
4. Open Madium: the account shows **Lifetime**.

## CLI usage
```
MadiumCrackedSetupCLI.exe --cli [--dir PATH] [--no-shortcuts] [--no-launch] [--no-autopatch] [--json]
```
- `--dir PATH` install folder (default `%LOCALAPPDATA%\Madium`).
- `--no-shortcuts` skip Start Menu / Desktop shortcuts (used for the test install).
- `--no-launch` do not start Madium after install.
- `--no-autopatch` skip the `MadiumAutoPatch` task registration (for tests).
- `--json` machine-readable result. Exit code 0 = ok, 1 = failed.

## Tested
- Test install in a separate folder: files extracted, `install-state.json` written, installed exe sha256 `f1232729...`, `license_patched=True`, `lifetime_text=True`, `brand_text=True`.
- Auto-update test in a separate folder: install -> `setup_autopatch` registered a test task (`MadiumAutoPatchTest`) + wrote `AutoPatch\madium-autopatch.vbs` / `madium-autopatch-task.xml` -> simulated a Madium update (original exe copied over `Bin\Madium.exe`) -> ran `AutoPatch\madium_autopatch.py --exe <test>\Bin\Madium.exe --once` -> exe back to sha `f1232729...` with `license_patched=True`, `lifetime_text=True`, `brand_text=True` (log: `PATCHED ... method=A+B+text(4 edits, 135367 -> 123647 bytes)`). Test task deleted after.
- Real install (`C:\Users\Administrator\AppData\Local\Madium`): installer ran with autopatch on -> `AutoPatch\` created, task `MadiumAutoPatch` now points to `C:\Users\Administrator\AppData\Local\Madium\AutoPatch\madium-autopatch.vbs`, watcher running from the install folder (log: `already patched ... sha=f1232729e07246e5`).
- Downloads copy: `C:\Users\Administrator\Downloads\MadiumCrackedSetup.exe` (38,114,196 bytes, sha256 `8024b521bec0fd75189790c148696d466f8241b802f7f201a878f59edc7546d7`) and `MadiumCrackedSetupCLI.exe` (38,118,869 bytes, sha256 `5d00ff7a5ffd0d655cc7c78637ab1a8fa65cb99948d6344809f8ac777c02a70c`).
- Existing user data (`Config`, `Workspace`, `Scripts`, `WebView`, `AutoExecute`) is not in the payload, so reinstalling over an existing Madium keeps settings and key.bin.
- If Madium is running during install, the old exe is renamed to `Madium.exe.old` and replaced (the running window keeps working; the next start uses the cracked exe).

## Notes
- The original `Installer-1.1.2.exe` from Downloads was not on the PC, so this is our own installer (same layout as the official install: `Bin`, `MCP`, `Tools`, `Installer`, `install-state.json`, shortcuts).
- The `Installer` folder is the official launcher/repair tool; do not use its "Install or repair" option, it would download the original exe (the autopatch re-applies the license + Lifetime + brand text, but only if the frontend asset name is the same).

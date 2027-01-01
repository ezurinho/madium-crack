# Madium Crack

Lifetime patch for Madium 4.1.2 (and 4.1.1 / 4.1.0) (Windows). Made by Ezur746.

What it does:
- **License patch**: the license check always returns a valid lifetime license (no sign-in, no key, no days left).
- **Lifetime text**: the account shows `Lifetime` instead of `Account active` / `Active`.
- **Brand text**: the header shows `Madium · made by Ezur746 · crack v1.24.0`.
- **Version text**: the title bar and the status bar show `crack v1.24.0 · Madium 4.1.2`. The Madium version is read live from Madium's release store, so it stays right after Madium updates.
- **Auto-update**: a hidden watcher (`MadiumAutoPatch` task, every 2 min + at logon) re-applies the patch when Madium updates itself. Even if the installer is old, the autopatch patches the new `Madium.exe` again (license + `Lifetime` + `made by Ezur746` + version text). When the text patch does not fit in an already patched exe, it rebuilds from the original backup (`Madium.exe.orig` or `AutoPatch/backups`).
- **Self-update**: the watcher checks the public repo (`ezurinho/madium-crack`) every hour. When a newer crack version is out, it downloads the new files, checks the sha256 and restarts itself. You do not need to download the installer again. **Check for update** in the Crack panel shows an **Update now** button when a newer version is out: it asks the watcher to update right away, and the panel says `Updated to vX. Restarting Madium…` when the files are in.
- **Crack panel**: a **Crack** button in the status bar (and a **Crack** section in Settings) opens the panel. It shows the crack version, Madium version, Roblox build, connected clients, **Auto-patch** (is the watcher alive: `running · checked 3s ago · v1.24.0`, or `not running · last check 5m ago`) and the **Blocker** state. Buttons: **Diagnose**, **Check for update** (with an **Update now** button; if the app cannot reach GitHub it asks the auto-patch and reads the latest version from `Config\crack-watch.json`), **Changelog** (notes of the latest GitHub release), **Logs** (last lines of `autopatch.log` + **Open folder**), **Auto-update** toggle, **Restore original** and **Uninstall** (both ask to click again to confirm). **Diagnose** reads the Madium release and the install health fresh every time, and **Uninstall** reads the health fresh too.
- **Lean panel**: the panel only keeps things Madium does not have. Themes, Discord RPC, close to tray, always on top, auto-execute, auto-trim, auto rejoin, the script auto-execute/editor, Launch Roblox and settings export/import are already built into Madium's own Settings, so the crack no longer duplicates them. Roblox repair is Madium's **Versions → Install or repair**; the crack's **Auto-repair Roblox** only automates it.
- **Crack extras**: **Block Roblox updates**, **Auto-repair Roblox**, **Auto-restart Madium**, **Stats HUD** and **Record clip** (15/30/60 seconds, **Stop** to save early, saved to `Config\clips\clip-<date>.webm`, **Clips folder** opens it; an empty clip is skipped with a message).
- **Auto-patch heartbeat**: the watcher writes `Config\crack-watch.json` on every loop (`version`, `ts`, `exe`, `patched`, `sha256`). The panel reads it every few seconds, so you can see at a glance if the background patcher is alive; after 45 seconds without a heartbeat the row says `not running · last check …`.
- **Update badge**: when a newer crack version is out, the **Crack** button shows a dot (`Crack •`) and a toast says `Crack vX is out`.
- **Output in view**: the panel scrolls down to the log lines when you press a button, so the result of **Diagnose**, **Check for update**, **Changelog** and **Logs** is always visible.
- **Clients panel**: shows the real Roblox avatar, display name, @username and account ID of the connected client.
- **Roblox watcher**: patches new Roblox builds that match the supported version and keeps the `roblox-player` handler on a patched folder. It looks in `Program Files`, `Program Files (x86)`, `%LOCALAPPDATA%\Roblox\Versions` and `%LOCALAPPDATA%\Fishstrap\Versions`, so a PC that uses Fishstrap (Madium installs Roblox there too) gets both copies patched. The installer and Arreglar-Madium scan the same folders.
- **Arreglar-Madium.exe**: one click fix for a PC where the client stays on "connecting" (closes Roblox and Madium with retries, re-patches everything, removes old Roblox versions older than the supported build, opens Madium again).
- **Stats HUD**: a floating panel (toggle in the Crack panel) shows the connected clients, per-client PID, memory, CPU, in-game state and uptime, plus **FPS** (with the lowest FPS), **Ping** (with the highest ping) and **GPU** time (the watcher reads Roblox's own log telemetry into `Config\crack-stats.json`). The watcher scans the log backwards in 1 MB chunks (up to 16 MB) and then only reads the new bytes, so megabytes of Roblox error spam after the last telemetry line no longer make the HUD go stale. It also writes the telemetry line timestamp as `tel_ts`, and the HUD shows FPS and Ping only while that telemetry is fresh (3 minutes), so values from a closed session are hidden. Memory trimming lives in Madium's status bar and Settings, so the HUD does not repeat it.
- **Roblox update blocker**: the watcher restores the `roblox-player` handler within seconds when Roblox's updater changes it, adds `setup.rbxcdn.com` / `setup-aws.rbxcdn.com` to the hosts file (toggle **Block Roblox updates**), and flags new Roblox builds (`crack.roblox_blocked`). If the supported build is missing (`crack.roblox_missing`), the panel shows `missing <version>`. The block steps aside by itself while Madium downloads Roblox (or while a Madium app update is pending), so Madium's own download is never blocked.
- **Auto-repair Roblox**: toggle in Crack extras (on by default). When the watcher flags the supported Roblox build as missing, the panel repairs it by itself (download, install, patch, launch), at most once every 30 minutes. The hosts block pause used by the repair is time limited (10 minutes), so a crash cannot leave the block off. The repair only uses the Roblox build that matches Madium (`FileVersion`), never another folder. If Madium itself is newer than the crack (for example Madium 4.2.0) or the installed Madium is still older than the crack (4.1.1 while the crack is for 4.1.2), auto-repair stops and says so instead of patching the wrong files.
- **Auto-restart Madium**: after a crack self-update the watcher closes and opens Madium again so the new version shows up without doing anything (toggle **Auto-restart Madium** in Crack extras, on by default). If Roblox is running it waits until Roblox closes, so a game is never cut (`RESTART PENDING: Roblox is running, Madium restarts for crack vX when Roblox closes`).
- **Crack Agent**: an autonomous helper that lives in the auto-patch (no chat, no account, no LLM). It watches the PC every few seconds, decides with rules, acts by itself, verifies the result and rolls back when a fix made things worse. Symptoms it handles: old or unsupported Roblox versions (only when Roblox is closed), missing or wrong Madium files in the Roblox folder, a missing, disabled or broken `MadiumAutoPatch` task, a deleted `Madium.exe` (restores the backup and patches it again), leftover `_MEI` temp folders, a hosts block that should be off, and a Roblox client that is running but not attached to Madium (closes Roblox and starts it again from the patched folder; never while a game is running). It also reports what it cannot fix by itself: Madium app updates, a new Roblox build blocked by the Blocker, Defender quarantine events, missing Defender exclusions and low disk space, each with step by step instructions. **It learns**: `AutoPatch\agent_memory.json` stores, for every symptom, how many times each fix worked or failed; the next time it picks the fix with the best record first and drops a fix that failed twice (then tries the next one). When Madium announces a new version the agent downloads it in the background and checks if the crack can patch it: it leaves the patched exe ready in `AutoPatch\ready\`, or says clearly that the new Madium needs a crack update. The panel shows an **Agent** row (`checked 3s ago · all good`, `fixed: removed 2 old Roblox version(s) (case #7)`, `needs manual: …`) and a **Run agent now** button that prints the one line reason and the step by step fix.

## Download

- **Installer (fresh PC)**: [Installer-1.1.2-crack.exe](https://github.com/ezurinho/madium-crack/releases/latest/download/Installer-1.1.2-crack.exe)
- **Patcher (existing install)**: [MadiumPatcher.exe](https://github.com/ezurinho/madium-crack/releases/latest/download/MadiumPatcher.exe)
- **One click fix (client stays connecting)**: [Arreglar-Madium.exe](https://github.com/ezurinho/madium-crack/releases/latest/download/Arreglar-Madium.exe)
- **Manifest**: [version.json](https://github.com/ezurinho/madium-crack/releases/latest/download/version.json)

## How to use

1. Get `Installer-1.1.2-crack.exe` (the official-look installer, 33.0 MB).
2. Double-click it and accept the Windows prompt (it runs as admin so it can write into the Roblox folder). The official Madium installer opens: click **Install Madium**.
3. It downloads and installs Madium (plus the required Microsoft components and shortcuts). A hidden watcher patches `Bin\Madium.exe` right away (license + `Lifetime` + `made by Ezur746`) and sets up the `MadiumAutoPatch` task.
   - If the official installer does not install Madium, the wrapper asks to install it directly: it downloads the official `Madium.exe`, installs it patched and sets up the shortcuts and auto-update.
4. When the installer closes, the wrapper installs Madium's files into the supported Roblox build (`0.751.0.40504`): `Madium.dll`, `RobloxPlayerBeta.dll`, `cache.bin`, the original backup `RobloxPlayerBeta_old.dll`, `Madium.version` and `Madium.cache-added`. It also points the `roblox-player` handler to the patched exe and sets `roblox.install_path` + `roblox.auto_execute` in Madium's settings. Roblox must be closed for this step.
5. Open Madium: the account shows `Lifetime` and the header shows `Madium · made by Ezur746`. STATUS shows Roblox `Ready 0.751.0.40504`.
6. Click **Launch Roblox** inside Madium (or press `Ctrl+Shift+R`). Do not open Roblox from the desktop shortcut or the website: the patched build only attaches when Madium starts it.
7. If Madium updates itself, the autopatch re-patches it within 2 minutes.

If the Roblox patch was skipped (Roblox was open, or a different Roblox version is installed), open Madium, go to **Versions**, pick the supported version and click **Install into Roblox** (Roblox must be closed). Wait for `Ready to go`, then click **Launch Roblox** inside Madium.

Works on a fresh PC with no Madium installed. To patch an existing install instead, run `MadiumPatcher.exe` (GUI) or `MadiumPatcherCLI.exe --cli`.

## Folders

| Folder | What is inside |
| --- | --- |
| `patcher/` | `madium_core.py` (patch logic), `crack_ui.js` (the injected Crack panel: status + auto-patch heartbeat, Diagnose, update check, changelog, logs, Stats HUD and clip recorder), `embed_ui.py` + `jsmin.py` (minify `crack_ui.js` and embed it into `madium_core.py`) and `MadiumPatcher.py` (GUI + CLI app to patch an installed Madium.exe, turn on auto-update, restore the backup, check status). |
| `installer/` | Legacy installer (v1.0 – v1.13): `MadiumCrackedSetup.py` (installer GUI + CLI) and `build_payload.py` (builds `payload.zip`). The current release uses `official/`. |
| `autopatch/` | `madium_autopatch.py` (hidden watcher that keeps Madium patched after updates and self-updates from the releases repo). |
| `official/` | `MadiumOfficialSetup.py` + `build_official.py`: the official-look installer (runs the real Madium Flutter installer UI from the original installer CAB, patches the installed exe, sets up autopatch, and has a direct fallback install). |
| `verify/` | `madium_verify.py`, `mcp_call.py`, `uia_probe.ps1`, `expected.json` (runtime checks: UI text via UI Automation + MCP status, expected patched sha256). |
| `fix/` | `madium_fix.py`: `Arreglar-Madium.exe`, the one click fix for a PC where the client stays on "connecting". |
| `assets/` | Madium icon (`madium.ico`), logo (`madium_logo_big.png`, `logo.svg`). |
| `tools/` | `build_release.py`: builds the release from a repo checkout in one command. |

## How the patch works

- **Patch A** (pattern search in `.text`): forces the `LicenseStatus` struct to `{expires_at=None, reason=None, valid=1, has_token=1}`.
- **Patch B**: turns the conditional jump after the license check into an unconditional jump, so the auth server is never called.
- **Patch C** (fallback): patches the `LicenseStatus` string xref if Patch A bytes change in a new version.
- **Madium 4.1.1** uses the same idea with new bytes: **Patch A2** (82 byte block, writes the same `{valid=1, has_token=1}` struct into the result slot) and **Patch B2** (`cmp qword ptr [rbp+0x1b0], -1; je no_key` turned into `jmp`, so the auth server is never called). 4.1.0 and 4.1.1 exes are both detected and patched automatically.
- **Madium 4.1.2** keeps the same Patch A2 + B2 (the license function is the same code, just shifted: A2 at `0x6eecd0`, B2 at `0x6ee28f`). The frontend patch finds the renamed helpers by their code (`.known_user(`, `.loading(`, `.set_value(`, the settings nav), so the Crack panel, the live version text and the Clients subtitle keep working on 4.1.2 (`Ma`, `tt`, `za`, `os`). 4.1.0, 4.1.1 and 4.1.2 exes are all detected and patched automatically.
- **Frontend text**: rewrites the embedded Tauri asset that holds the account text (brotli, recompressed in place, asset table length updated):
  - `_()("Account active")`, `p()("Account active")`, `p()("Active")` -> `Lifetime` (4.1.0) and `_()("Active")` -> `Lifetime` (4.1.1)
  - `l(I,e(re).base)` (4.1.0) / `l(yt,e(D).base)` (4.1.1) -> `...+" · made by Ezur746"`
  - The asset is found by content: the patcher scans the `/_app/immutable/...js` paths and picks the one with the account text, so a new hashed file name in a future version still works (4.1.0 uses 135,367 bytes, 4.1.1 uses 151,398 bytes, 4.1.2 uses 152,751 bytes).
  - 4.1.1 renamed the minified helpers (`ka`, `nt`, `wa`, `Jn`, `ht`, `gr`, `mt`) and 4.1.2 renamed them again (`Ma`, `tt`, `za`, `os`). The patcher finds them by their code, so the same build works on both.
  - Regex fallbacks handle renamed minified helpers (`("Account active")`, `("Active")` next to `Paused` is skipped, brand fallback `x(y,z(w).base)`).
  - Brotli fallback: if the recompressed asset is bigger than the original slot, it retries with `lgwin=24`, `lgblock=18` and text mode.
  - The Crack panel script is minified with esbuild (about 38.0 KB) and the CSS rules share grouped selectors, so the 4.1.0 (134,062 of 135,367 bytes), 4.1.1 (148,032 of 151,398 bytes) and 4.1.2 (149,174 of 152,751 bytes) slots keep headroom.

Original 4.1.2 exe sha256: `38371c78216e75663becd53fbd2abaf7f61513dd0a163cee71cb4263ac1fa0c0`
Patched 4.1.2 exe sha256: `8adc2f6cfcc812e27ee03ce9def84d94f163553c6ee988b08730fab8ce220235`

Original 4.1.1 exe sha256: `580eb0504001e9f3a4b918c76793653c30077ef52376ffec637289e59e70e538`
Patched 4.1.1 exe sha256: `ec3e5806de2b4c94c2de9e52187eb91d7670af0a632c8f4243befe1014202c5f`

Original 4.1.0 exe sha256: `c2d79e2ad73267bb833e8b4ae93bfc45f397208a0d6c6099b1b3153af469f003`
Patched 4.1.0 exe sha256: `5ed4ec9d61bfe239a71a107b47974c7b3b8ff71ffff2e7eaa4e3932a4dc4e30f`

## Build

Needs Python 3.14 with `brotli` and `pyinstaller`.

The current release (v1.24.0) is built like this (or run `python tools\build_release.py --root PATH\to\workspace` to run all steps; it aborts if RocketLeague.exe is running):
1. `python patcher\embed_ui.py` — minifies `patcher\crack_ui.js` with esbuild and writes it into `patcher\madium_core.py` (it also checks the frontend asset fits the 4.1.0 / 4.1.1 / 4.1.2 slots when the original exe backups are in `backups\`).
2. Patch the supported Madium originals (4.1.2, 4.1.1, 4.1.0) with `patcher/madium_core.py` (`build_full`).
3. Build the frozen exes with PyInstaller (`--onefile`, `--windowed`; `--console` for `MadiumPatcherCLI.exe`): `MadiumAutoPatch.exe` from `autopatch\madium_autopatch.py`; `MadiumPatcher.exe` and `MadiumPatcherCLI.exe` from `patcher\MadiumPatcher.py` with `MadiumAutoPatch.exe`, `madium_autopatch.py` and `madium_core.py` added as data; `Arreglar-Madium.exe` from `fix\madium_fix.py` (see `fix/README.md`).
4. Build the installer with `python official/build_official.py --original PATH\to\Installer-1.1.2.exe` (it also builds `MadiumAutoPatch.exe` and wraps `official\MadiumOfficialSetup.py`; the release uploads it as `Installer-1.1.2-crack.exe`).

`installer\` and `build.py` are the legacy v1.0 – v1.13 installer path (`MadiumCrackedSetup.py` + `payload.zip`); they are kept for reference and are not part of the current release.

## Official-look installer (Installer-1.1.2.exe)

The original `Installer-1.1.2.exe` (10,262,016 bytes, sha256 `9d5b3be1f5525dc84ae008563f0131e6c1af40f9c73febdd4746aec078359bee`) is a small bootstrapper with a `PAYLOAD_CAB` resource that holds the official Flutter installer app (`MadiumInstaller.exe`, `flutter_windows.dll`, `data/app.so`, `data/flutter_assets/*`).

`official/MadiumOfficialSetup.py` embeds that official Flutter app and runs it as is (same UI, same logo, same flow: Welcome to Madium -> download `https://165.245.199.89/ui/Madium.exe` -> install -> shortcuts). A hidden watcher patches `Bin\Madium.exe` as soon as the installer writes it (or its `.download` file) with the license + Lifetime + brand patch, and sets up auto-update: it copies a frozen `MadiumAutoPatch.exe` (no Python needed on the target PC) to `<install>\AutoPatch\`, registers the `MadiumAutoPatch` task (every 2 min + at logon, `--exe <install>\Bin\Madium.exe`) and starts the hidden watcher. The exe keeps the original icon and version info (Madium Installer 1.1.2). Works on a fresh PC with no Madium installed: the official installer downloads and installs everything, then the watcher patches it.

If the official installer closes without installing Madium, the wrapper asks "Install it directly now?" and installs it itself: downloads the official `Madium.exe`, patches it, writes `Bin\Madium.exe`, copies the `Installer` files and `install-state.json`, creates the shortcuts and sets up auto-update.

After the install, the wrapper also patches the supported Roblox build itself (`patch_roblox`): it reads `https://165.245.199.89/endpoints/madiumversion` for the supported version (`0.751.0.40504`, folder `version-dad5a61e875c45b3`) and `https://165.245.199.89/manifest.json` for the files, finds the Roblox version folders in `Program Files`, `Program Files (x86)` and `%LOCALAPPDATA%\Roblox\Versions`, backs up `RobloxPlayerBeta.dll` to `RobloxPlayerBeta_old.dll`, writes `Madium.dll`, `RobloxPlayerBeta.dll`, `cache.bin`, `Madium.version` and `Madium.cache-added`, points the `roblox-player` handler to the patched exe, adds a Defender exclusion and sets `roblox.install_path` + `roblox.auto_execute` in `%LOCALAPPDATA%\Madium\Config\settings.json`. The wrapper is built with `--uac-admin` so it can write into `Program Files`. `--no-roblox` skips this step; `--roblox-test --dir PATH --result-out PATH` tests it in a sandbox folder.

Build: `python official/build_official.py --original PATH/to/Installer-1.1.2.exe`

## Installer

`Installer-1.1.2-crack.exe` (built from `official/MadiumOfficialSetup.py`) installs Madium 4.1.2 (or 4.1.1 / 4.1.0) already patched and leaves auto-update working:
- extracts the files to `%LOCALAPPDATA%\Madium` (or a folder you pick),
- writes `Installer\install-state.json`,
- creates Start Menu + Desktop shortcuts (`Madium.lnk` -> `Installer\MadiumInstaller.exe`),
- copies the autopatch to `<install>\AutoPatch\`, registers the `MadiumAutoPatch` task (every 2 min + at logon) and starts the hidden watcher,
- verifies the installed exe sha256.

Test flags: `--selftest`, `--fallback-test`, `--roblox-test --dir PATH --result-out PATH`, `--no-roblox`, `--no-fallback`, `--repair-test`. Repair an existing install: `--repair [--no-roblox]`.
The legacy CLI installer (`MadiumCrackedSetupCLI.exe --cli [--dir PATH] [--no-shortcuts] [--no-launch] [--no-autopatch] [--json]`) lives in `installer/` and is not part of the current release.

## Patcher

`MadiumPatcher.exe` (GUI) / `MadiumPatcherCLI.exe --cli [--exe PATH] [--no-lifetime] [--autopatch] [--restore [PATH]] [--status] [--json]`:
- patches an installed Madium.exe in place (backup in `backups\`), then verifies,
- **Turn on auto-update**: copies the autopatch files to `<install>\AutoPatch\`, registers the `MadiumAutoPatch` task and starts the watcher,
- **Restore backup**: puts the original Madium.exe back from a backup (checks that the backup is a real original),
- **Status**: shows the exe sha256, license/text flags, if the task is installed, if the watcher is running, the crack version, the Roblox patch state (`Madium.version`) and the last autopatch log lines.

## Auto-update and self-update

Current release: **v1.24.0** (`version.json` in `ezurinho/madium-crack`).

- The watcher keeps `madium_autopatch.py` + `madium_core.py` + `MadiumAutoPatch.exe` in `<install>\AutoPatch\` and runs hidden (frozen exe, no Python needed).
- Every hour it reads `https://github.com/ezurinho/madium-crack/releases/latest/download/version.json`. If `version` is newer than the local `crack_version.json`, it downloads `madium_core.py`, `madium_autopatch.py`, `MadiumAutoPatch.exe`, `MadiumPatcher.exe` and `Arreglar-Madium.exe`, checks each sha256, replaces the files and restarts the watcher. The new core is loaded from disk, so the next pass uses it.
- **Update now** (Crack panel): writes `crack.update_requested` to `Config\settings.json`; the watcher sees it within 5 seconds, resets it and checks for the update right away (even when the auto-update toggle is off). The panel polls `crack_version.json` for up to 90 seconds, then shows the new version in the header and the Crack row with `Updated to vX. Restarting Madium…` and the watcher restarts Madium for you.
- Restore original and Uninstall clear the Roblox flags (`crack.roblox_missing`, `crack.app_pending`, `crack.roblox_blocked`) from `Config\settings.json`.
- A failing Roblox info request (network hiccup) is logged once, then at most every 15 minutes, so the log does not fill up.
- `madium_autopatch.py --update` forces an update check; `--once` runs one pass and exits.
- If a future Madium version changes the byte patterns or the account text strings, the patcher reports the error and does not touch the file; run the Patcher again after updating the patterns. A new frontend asset name is handled automatically (the asset is found by content).
- Backups of the original exe are kept in `backups\` (autopatch keeps the last 6).

## Changelog

### What is new in v1.24.0

- **Fix: the client now connects without a valid license.** Madium.dll had a license gate that stopped the attach when the session token was missing or expired (`Client: 1 connecting`, no client in the app). The watcher now patches that gate in memory while Roblox loads the module: it attaches to `RobloxPlayerBeta.exe` as a debugger, waits for the `Madium.dll` load event, writes three small patches, and detaches right away. The file on disk is never touched, so the Roblox file check keeps passing.
- **The panel works again**: the status bar shows `Client: 1 of 1 connected` and the app sends settings and scripts to the client.
- **Still 4.1.2**: license Patch A2 + B2, Lifetime, made by Ezur746, `crack v1.24.0 · Madium 4.1.2`, 4.1.0 / 4.1.1 / 4.1.2 supported (asset 134,062 of 135,367 / 148,032 of 151,398 / 149,174 of 152,751 bytes).

### What is new in v1.23.2

- **Fix: the panel no longer shows an old update error after a newer release is out.** `updateState(w)` treats a failed update as ok when the latest manifest is newer than the failed try and not newer than the running version. The watcher clears a stale update error on a good manifest check and in the heartbeat, but keeps a failed update to a newer version visible.
- **New Update row in the Crack panel**: `ok · latest vX` or `failed: ...`. **Copy diagnostics** adds `· latest ... · checked X ago`. **Diagnose** now also checks the Auto-patch task, the Update check and the Agent status (not running, stale, no report).
- **Safer self-update**: sha256 values are checked before use (64 hex chars, uppercase normalized), the file size is checked when the manifest gives one, the new file is hashed again after writing, and a bad sha is rejected without touching the old file. Old `.old` / `.new` update files are cleaned up on start and on `--once`.
- **Better task check**: the agent reads the task XML first and merges the CSV state, retries once, handles paths with spaces or quotes, and accepts VBS (`wscript.exe`) and `pythonw.exe madium_autopatch` tasks. Task state changes are logged once.
- **Verify tool**: reads `verify/expected.json` for the expected patched exe sha256, decodes PowerShell and MCP output as UTF-8 with replacement, and reports `expected_sha256`.
- **Installer repair**: `--repair` and `--repair-test` fill missing AutoPatch files, check the task and the heartbeat, and restart the watcher when needed. A fresh install runs it too. `MadiumPatcher.py` fills only the missing AutoPatch files when a newer install is present.
- **Build tool**: `tools/build_release.py` builds the release from a repo checkout in one command (embed, patch, autopatch, wrapper, patcher, patchercli, fix, hashes) and aborts if RocketLeague.exe is running.
- **Still 4.1.2**: license Patch A2 + B2, Lifetime, made by Ezur746, `crack v1.24.0 · Madium 4.1.2`, 4.1.0 / 4.1.1 / 4.1.2 supported (asset 133,997 of 135,367 / 147,908 of 151,398 / 149,105 of 152,751 bytes).

### What is new in v1.23.1

- **Fix: the Crack Agent no longer gives up on Temp folders (`mei_leftovers`) when a `_MEI` folder belongs to a running app.** Before, a running MadiumAutoPatch / PotassiumAutoPatch kept its own `_MEI` folder locked (`libcrypto-3.dll` loaded), `rmtree` failed with PermissionError and the agent marked the case manual for 6 hours.
- **Better in-use check**: `_mei_in_use` now checks the folder by renaming it to `<name>.locktest` and back, and probes each file with write access and no sharing: a mapped DLL or an open file returns "sharing violation" and counts as in use. It never raises.
- **Cleanup skips in-use folders** instead of counting them as failures: it reports "removed N leftover temp folder(s), M in use (skipped)" and only fails when a folder from the observation is still there and not in use.
- **Still 4.1.2**: license Patch A2 + B2, Lifetime, made by Ezur746, `crack v1.24.0 · Madium 4.1.2`, 4.1.0 / 4.1.1 / 4.1.2 supported (asset 133,693 of 135,367 / 147,511 of 151,398 / 148,794 of 152,751 bytes).

### What is new in v1.23.0

- **Safer self-update**: a new version is only saved as installed when every file matches its sha256. If a file fails (network drop, sha mismatch), it stays pending and retries every 2 minutes (up to 2 retries). A failed manifest read no longer blocks the next check for an hour, and a failed file replace puts the old file back.
- **Update now / Repair files**: re-checks and re-downloads files even when the version looks the same, and the panel shows the real result ("Update failed: <file> (<why>)" or "Update done").
- **Uninstall and Restore original clean up**: they now remove the HKCU Run key and put back the original `roblox-player` handler, so the watcher cannot come back by itself.
- **Clear messages for a new Madium**: if Madium is newer than this crack, the panel, Diagnose and the Agent row say "Madium X is not supported yet (this crack is for 4.1.2). Press Check for update." instead of a raw pattern error.
- **Safer backups**: a broken or truncated backup is never restored, and backups are written atomically.
- **Better build detection**: known asset fingerprints detect the Madium build; an unknown build pauses Roblox changes instead of patching with the wrong files.
- **MadiumPatcher**: never downgrades a newer crack and downloads missing autopatch files from the manifest.
- **Crack Agent**: an attach check cancelled because Roblox closed is no longer counted as a failure; admin-only fixes don't count as failures; `exe_orig_missing` only runs when a clean original exists; cleans `Madium.exe.new/.old` leftovers and re-downloads missing AutoPatch files.
- **Panel**: settings update live, new **Pause 1 h** button, **Copy diagnostics** button and a Failed row.
- **Still 4.1.2**: license Patch A2 + B2, Lifetime, made by Ezur746, `crack v1.23.0 · Madium 4.1.2`, 4.1.0 / 4.1.1 / 4.1.2 supported (asset 133,720 of 135,367 / 147,545 of 151,398 / 148,683 of 152,751 bytes).

### What is new in v1.22.0

- **Repair everything in the panel**: the new **Repair everything** button in the Crack section asks the Auto-patch watcher to run the whole repair (re-patch Madium.exe, remove old Madium.exe files, patch Roblox and the roblox-player shortcut, refresh stats, reset and run the Crack Agent, add the Defender exclusion) and prints the steps and result in the panel. No separate `Arreglar-Madium.exe` needed anymore.
- **Arreglar-Madium.exe is a fallback now**: it stays only for when Madium does not open (same code as before).
- **Still 4.1.2**: license Patch A2 + B2, Lifetime, made by Ezur746, `crack v1.22.0 · Madium 4.1.2`, 4.1.0 / 4.1.1 / 4.1.2 supported (asset 132,791 of 135,367 / 146,959 of 151,398 / 148,085 of 152,751 bytes).

### What is new in v1.21.0

- **Crack Agent learns better**: memory is now per situation (`AutoPatch\agent_memory.json` keeps ok, fail and streak for every symptom and situation: Madium running or not, task missing / disabled / bad path, exe patched or not). The agent picks the fix with the best record in the current situation, drops a fix only after it failed twice in a row there (a success resets the streak), and after a manual pause it resets the streaks but keeps the history. **Run agent now** prints `Agent learned: <symptom> → <fix> (ok/total)`.
- **More things the agent fixes by itself**: re-applies the crack when `Madium.exe` exists but is not fully patched; restores `Madium.exe.orig` from the backups folder when it is missing; fixes `crack_version.json` when it does not match the installed files; points the `roblox-player` shortcut back to a patched Roblox folder; prunes old backups (`backups`, `agent_backups`, `ready`) when they grow past 600 MB (keeps the newest 2 per folder and files newer than a day); clears a broken ready patch so the new Madium downloads again; re-registers the `MadiumAutoPatch` task when it points to an old exe path, and falls back to the HKCU Run key when Task Scheduler refuses.
- **Start watcher button**: when the Auto-patch row says `no heartbeat yet` or `not running`, the panel shows a **Start watcher** button that launches `AutoPatch\MadiumAutoPatch.exe` and waits for the heartbeat (`Auto-patch is running (vX).`).
- **Installer and Arreglar-Madium always start the watcher**: task registration tries the XML task, then a simple logon task, then the HKCU Run key, and the watcher is launched even when Task Scheduler fails. Both wait up to 15 s for the heartbeat and log `autopatch: task registered + watcher started (heartbeat ok)` or `pending`; Arreglar-Madium logs `Auto-patch watcher: running.` or the steps to start it.
- **Fixed**: the agent no longer counts `_MEI` temp folders that a running app still uses (it checks if a file inside is locked), so the panel stops asking for a manual fix while Madium is open.
- **Fixed**: an older Arreglar-Madium or Installer no longer downgrades a newer installed crack: it keeps the newer files and says to download the new tool. The installer and Arreglar-Madium also start Madium with `close_fds` so Windows never shows a "Failed to remove temporary directory" warning.
- **Still 4.1.2**: license Patch A2 + B2, Lifetime, made by Ezur746, `crack v1.21.0 · Madium 4.1.2`, 4.1.0 / 4.1.1 / 4.1.2 supported (asset 132,542 of 135,367 / 146,567 of 151,398 / 147,805 of 152,751 bytes).

### What is new in v1.20.0

- **Crack Agent (autonomous, no chat, no LLM)**: the watcher now runs an agent every 5 seconds that observes the PC, decides with rules, acts, verifies and learns.
  - **Observes**: Madium exe hash and patch flags, Roblox version folders in `Roblox\Versions` and `Fishstrap\Versions`, the supported build from Madium's manifest, the `roblox-player` handler, the `MadiumAutoPatch` task (exists, enabled, action file), Defender exclusions, Defender quarantine events (Event Log 1116/1117), hosts entries, processes (Madium, Roblox), `_MEI` temp folders, disk space and the clients the panel reports in `Config\crack-agent-obs.json`.
  - **Acts and verifies** (with a backup before touching and a rollback if the result is worse): removes old or unsupported Roblox versions when Roblox is closed (renames first, deletes after the check), puts the Madium files back in the supported Roblox folder, registers the `MadiumAutoPatch` task again from its XML when it is missing, disabled or points to a missing file, restores and re-patches `Madium.exe` from the backup when it was deleted, removes leftover `_MEI` temp folders, removes a hosts block that should be off, and fixes a Roblox client that is running but not attached to Madium (closes Roblox and starts it again from the patched folder, never while a game is running and never with fresh game telemetry).
  - **Learns**: `AutoPatch\agent_memory.json` keeps, for every symptom, how many times each fix worked or failed. The agent picks the fix with the best historical record first, drops a fix after it failed twice for that symptom and tries the next one; when every fix failed twice it asks for a manual fix (with steps) and retries after 6 hours. Every decision goes to `autopatch.log` as `AGENT FIXED <symptom> (case #N, fix=...)` or `AGENT fix failed ...`.
  - **Anticipates**: when Madium announces a newer app version, the agent downloads the official exe in the background and checks if the crack can patch it. If yes it leaves the patched exe ready in `AutoPatch\ready\` (used directly by the watcher when Madium updates); if not it says clearly `Madium X is out and this crack cannot patch it yet`.
  - **Reports**: `Config\crack-agent.json` holds the status (`ok`, `fixed`, `warn`, `manual`), one line summary, the case number, the checks, the history and the learned memory. The panel has a new **Agent** row and a **Run agent now** button (`crack.agent_run_requested`) that shows the result, the reason and step by step instructions when the agent cannot fix it alone.
- **Roblox watch state**: the watcher saves the supported Roblox build, manifest file hashes and the announced Madium version in its state so the agent can check folders without hitting the network every 5 seconds.
- **Still 4.1.2**: license Patch A2 + B2, Lifetime, made by Ezur746, `crack v1.20.0 · Madium 4.1.2`, 4.1.0 / 4.1.1 / 4.1.2 supported (asset 132,289 of 135,367 / 146,114 of 151,398 / 147,394 of 152,751 bytes).

### What is new in v1.19.0

- **Madium 4.1.2 support**: Madium released app **4.1.2** (`Software: 4.1.2`, new `Madium.dll` sha `05b9a233...`, same Roblox build `0.751.0.40504` / `version-dad5a61e875c45b3`). The crack now patches Madium 4.1.2: license **Patch A2 + B2** (same code, shifted: A2 at `0x6eecd0`, B2 at `0x6ee28f`), `Lifetime` account text, `made by Ezur746`, `crack v1.19.0 · Madium 4.1.2`, the Crack panel and the Clients names on the new 4.1.2 frontend (new helper names `Ma`, `tt`, `za`, `os` are found by code, so the same build still works on 4.1.1 and 4.1.0).
- **App version detection**: `app_build` now tells 4.1.2 from 4.1.1 (the 4.1.2 frontend adds `Headless mode` and the Auto Execute script picker), on original and patched exes. Without this the watcher would think a patched 4.1.2 app is still 4.1.1 and pause the Roblox watch.
- **Roblox / Fishstrap**: the supported build did not change (`0.751.0.40504`, folder `version-dad5a61e875c45b3`, same `RobloxPlayerBeta.dll` and `cache.bin`), but Madium 4.1.2 ships a new `Madium.dll` (`05b9a233...`, 22,007,808 bytes). The watcher, the installer and Arreglar-Madium download it from Madium's manifest and re-patch any folder that still has the 4.1.1 `Madium.dll` (`Madium.version` 4.1.1 -> 4.1.2).
- **Installer**: the fallback install state now says `softwareVersion: 4.1.2`.
- **How the update goes**: when Madium updates itself to 4.1.2, the watcher re-patches the new `Madium.exe` and the Roblox folders automatically. While the installed app is still 4.1.1 the watcher waits (Blocker shows `paused · Madium 4.1.2 update pending`) and keeps the old patched files until Madium updates.

### What is new in v1.18.0

- **No more `Failed to remove temporary directory ... _MEI...` dialog**: the installer and the auto-patch now start every child process (the official installer, the new watcher, Madium) with a clean environment (`PYINSTALLER_RESET_ENVIRONMENT=1`, no inherited `_PYI_*` / `_MEI*` vars), so a child process never locks the parent's temp folder and the parent can delete it on exit.
- **Arreglar-Madium closes stuck apps**: it retries `taskkill` up to 4 times and checks with `tasklist` that Roblox, RobloxCrashHandler and Madium are really closed. If one refuses to close it says `Could not close <app>. Close it in Task Manager and run this again.` and keeps going.
- **Arreglar-Madium removes old Roblox versions**: after a good patch it deletes Roblox `version-*` folders older than the supported build (for example 0.742, 0.743, 0.734, 0.731, 0.736 when 0.751 is supported), keeps the supported folder and any newer one, skips everything while Roblox is open, and logs `Removed N old Roblox version(s), freed X MB.`
- **Help section for "connecting"**: close every Roblox window first (Madium Versions fails with `Acceso denegado (os error 5)` if Roblox is open), run `Arreglar-Madium.exe` as admin, uninstall old Unsupported versions in Madium -> Versions, and always press **Launch Roblox** inside Madium (a desktop shortcut or the Roblox website starts an unpatched build).

### What is new in v1.17.1

- **Check for update works even when the app cannot reach GitHub**: the panel asks the auto-patch (`crack.update_check_requested`), the watcher checks GitHub itself and writes `latest` + `latest_ts` into `Config\crack-watch.json`, and the panel reads it back (up to 24 seconds). If nothing answers it says `Could not reach GitHub. Try again later.` The panel also scrolls down to the output when you press a button, so the result is always in view (in the old tall panel the lines were below the fold and it looked like nothing happened).
- **Watcher**: `self_update(state, check_only=True)` records the latest version on GitHub without touching files; the heartbeat now carries `latest` and `latest_ts`.

### What is new in v1.17.0

- **Lean Crack panel**: removed everything Madium 4.1.1 already has in its own Settings: themes (10 themes), Discord RPC, Close to tray, Always on top, Auto-execute, Auto-trim Roblox (Madium has Automatic cleaning + Roblox trim interval), Favorite game / Join favorite / Auto-join (Madium has Auto Rejoin, launch and server filters), Crash recovery (Madium has Auto Rejoin), Script scheduler (Madium has Auto Execute), Export/Import setup (Madium has settings export/import), the Launch Roblox button (Madium has Launch Roblox) and the manual Repair now button (Madium has Versions -> Install or repair). The panel is now only crack stuff.
- **Auto-patch heartbeat**: the watcher writes `Config\crack-watch.json` on every loop, and the panel has a new **Auto-patch** row: `running · checked 3s ago · v1.17.0`, or `not running · last check 5m ago` when the watcher stops, or `no heartbeat yet`.
- **Logs in the panel**: the **Logs** button now shows the last lines of `autopatch.log` right in the panel, with an **Open folder** button.
- **Update badge**: when a newer crack version is out, the **Crack** button shows a dot (`Crack •`) and a toast says `Crack vX is out`.
- **Output in view**: the panel scrolls down to the log lines when you press a button, so the result of **Diagnose**, **Check for update**, **Changelog** and **Logs** is always visible.
- **Stats HUD** no longer repeats Madium's memory bar: it keeps clients, per-client memory/CPU/uptime, FPS (min), Ping (max) and GPU time, and drops the Trim Roblox button (Madium's status bar has it).
- **Smaller panel script**: the injected Crack panel is about 28.3 KB minified (was 39.7 KB), so the 4.1.1 asset is 145,583 of 151,398 bytes and the 4.1.0 asset is 131,415 of 135,367 bytes.

### What is new in v1.16.1

- **Fix: Auto-restart Madium** now really restarts Madium after a crack update (the process check failed silently in v1.16.0, so it logged `RESTART skipped: Madium is not open`).

### What is new in v1.16.0

- **Auto-restart Madium**: when the crack updates itself, the watcher closes Madium and opens it again, so the new version shows up without you doing anything. Toggle **Auto-restart Madium** in Extras (on by default). If Roblox is running, it waits until Roblox closes so a game is never cut.
- **Fishstrap support**: the watcher, the installer and Arreglar-Madium now also scan `%LOCALAPPDATA%\Fishstrap\Versions` (Madium 4.1.1 installs Roblox there on Fishstrap PCs), so every Roblox copy gets the Madium files.
- **Update now** says `Updated to vX. Restarting Madium…` and the restart happens by itself.

### What is new in v1.15.0

- **Repair guard for an older Madium app**: if the installed Madium app is still older than the crack (app 4.1.0, crack for 4.1.1), Repair now stops with a clear message instead of downloading or patching Roblox for the wrong app. The Blocker row shows `paused · Madium 4.1.1 update pending`.
- **Update now** updates the panel right away: the header and the Crack row show the new version when the download finishes, and the panel waits up to 90 seconds for the watcher.
- **Launch Roblox** says which build is missing and to press **Repair now** to download it.
- **Restore original / Uninstall** clear the Roblox flags from `settings.json`.
- **Quieter log**: a failing Roblox info request is logged once, then at most every 15 minutes.
- **Fix: repeated info failures** no longer write a line every minute.

### What is new in v1.14.0

- **Madium 4.1.1 support** (Roblox `0.751.0.40504`, folder `version-dad5a61e875c45b3`): the crack now patches Madium 4.1.1 (license + Lifetime + made by Ezur746 + Crack panel). Madium 4.1.0 is still supported.
- **4.1.1 license patch**: new Patch A2 + Patch B2 force a valid lifetime license and never call the auth server.
- **Crack panel, live version text, Stats HUD and Clients subtitle** now work on the new 4.1.1 frontend (the minified helper names changed).
- **Update now**: **Check for update** no longer only opens GitHub. When a newer version is out it shows an **Update now** button that asks the watcher to update right away; the panel then says `Updated to vX. Restarting Madium…` The watcher also checks GitHub every hour instead of every 6 hours.
- **Fix: the Roblox update block no longer breaks Madium's own Roblox download.** The hosts block steps aside while Madium is downloading Roblox or while a Madium app update is pending, then comes back on its own.
- **Fix: settings.json with a UTF-8 BOM** (for example after editing it in Notepad) is read correctly now, and the watcher saves it without the BOM.
- **App update handoff**: while your Madium app is still 4.1.0 and 4.1.1 is out, the watcher keeps Roblox on the old build and does not flag it missing. When Madium updates to 4.1.1, the watcher patches the new app and the new Roblox build right away.
- **Repair guard**: Repair stops with a clear message when a newer Madium (for example 4.2.0) is out, and Repair / Arreglar-Madium ask to update Madium first when the installed app is still 4.1.0.
- **Fix: rebuild from an old patched exe** works again after the Madium version text changed (the Madium version and the JS fallback version are normalized).
- **Installer** accepts both the 4.1.0 and the 4.1.1 original `Madium.exe`.
- **One repo**: source code, `version.json` and the releases now live together in `ezurinho/madium-crack`.
- Smaller crack script (minified with esbuild) so both Madium 4.1.0 and 4.1.1 keep room in the asset slot.

### What was new in v1.13.0

- **Launch Roblox button** in the Crack panel: starts Roblox from the patched build that matches Madium, so the client attaches right away.
- **Madium 4.1.1 guard**: Madium released app 4.1.1 with a new Roblox build (0.751.0.40504). This crack is for Madium 4.1.0, so the watcher now pauses the Roblox watch and keeps the old patched app + old Roblox build working. It no longer flags the supported build as missing or tries to patch Roblox for an app it does not support.
- **Repair now**: if Madium is newer than the crack, Repair stops with a clear message instead of downloading or patching Roblox. It only uses the Roblox folder that matches Madium (`FileVersion`).
- **Fix: Script scheduler** no longer uses up the minute when no client is attached yet; it still runs when the client connects late.
- **Fix: Uninstall** reads fresh install health before it runs.
- **Fix: Import setup** says "No setup file found. Press Export setup first." when there is no file yet.
- **Fix: Record clip** says "The clip was empty. Try again." instead of saving an empty clip.
- **Fix: Changelog** builds the GitHub API link from the repo link, so it keeps working if the repo moves.
- **Arreglar-Madium**: clears the missing build flag after a good patch. Auto-update now also refreshes `Arreglar-Madium.exe` when a new crack version is out.

### What was new in v1.12.0

- **Fix: Repair now only patches the Roblox build that matches Madium.** When Roblox updated to a newer build and the supported folder was gone, Repair used to patch the newer folder. Now it downloads and installs the supported build first, then patches that one.
- **Fix: Diagnose reads fresh data.** It no longer reuses the Madium release and install health from when the panel was opened.
- **Stats HUD**: FPS and Ping are shown only while the Roblox telemetry is fresh (3 minutes). The watcher writes the telemetry line timestamp as `tel_ts` in `Config\crack-stats.json`, so values from a closed session are hidden.
- **Arreglar-Madium**: the test mode now writes its log inside the test folder, not in your real AutoPatch log.

### What was new in v1.11.0

- **Changelog** now loads the notes of the latest GitHub release, so it is always current (and it says so if GitHub is not reachable).
- **Logs button** in the Crack panel: opens the AutoPatch folder (the watcher log) next to the Clips folder button.
- **Fix: Stats HUD no longer goes stale** when Roblox writes a lot of log spam after the last telemetry line. The watcher scans the Roblox log backwards in 1 MB chunks (up to 16 MB) and then only reads the new bytes, so FPS, Ping and GPU stay on even with a 13 MB log.
- Smaller crack script: the changelog text moved out of the patched file, so the patch still fits the original slot.

### What was new in v1.10.0

- **Auto-trim Roblox**: new toggle in Extras (off by default). When Roblox memory goes over 3 GB, the crack trims Roblox memory by itself (at most once every 10 minutes).
- **Two new themes**: **Ocean** and **Ember** (now 10 themes).
- **Fix: Diagnose** no longer says an older crack version is available. Now it only flags a newer version.
- **Fix: the hosts block pause is time limited** (10 minutes), so a crash during Repair cannot leave the Roblox update block off.
- **Stats HUD**: the header shows the crack version.
- **Export/Import setup** now also keeps the clip length and the Auto-repair toggle.

### What was new in v1.9.0

- **Auto-repair Roblox**: toggle in Extras (on by default). When the supported Roblox build is missing, the crack repairs it by itself: download, install, patch and launch (at most once every 30 minutes).
- **Repair now pauses the Roblox update block** while it downloads the missing build, then turns the block back on. Before this, the hosts block could stop the download.
- **Two new themes**: **Mint** and **Violet** (now 8 themes).
- **Clip recorder**: click **Stop** to save the clip early.
- **Stats HUD**: now shows the lowest FPS, the highest ping and the GPU time next to FPS and Ping.
- The UI script is minified, so the patch fits the original slot with room to spare.

### What was new in v1.8.0

- **Stats HUD: FPS and Ping**: the floating HUD shows the live FPS and Ping of the running Roblox client (the watcher reads Roblox's own log telemetry into `Config\crack-stats.json`).
- **Two new themes**: **Gold** and **Rose**.
- **Clip recorder**: pick 15, 30 or 60 seconds; a **Clips folder** button opens `Config\clips`.
- **Repair now**: if the supported Roblox build is missing, it downloads and installs it again, then patches and launches Roblox.
- **Missing build flag**: the Crack panel shows `missing <version>` when the supported Roblox build is gone, and clears it when it is back.

### What was new in v1.7.0

- **Roblox update blocker**: the watcher keeps the `roblox-player` handler on the patched build within seconds, adds `setup.rbxcdn.com` / `setup-aws.rbxcdn.com` to the hosts file (toggle **Block Roblox updates**) and flags new Roblox builds.
- **Extra themes**: Neon, Sunset, Ice and Matrix.
- **Portable setup**: **Export setup** / **Import setup** saves the crack settings and accounts to `Config\crack-setup.json`.
- **Clip recorder**: records the screen to `Config\clips\clip-<date>.webm`.

### What was new in v1.6.0

- **Stats HUD**: floating panel with clients, memory, CPU and uptime, plus **Trim Roblox**.
- **Crash recovery**: relaunches Roblox when the client closes by itself.
- **Favorite game**: save a place ID or URL and use **Join favorite** (or **Auto-join** after Repair).
- **Extras toggles**: Discord RPC, close to tray, always on top and auto-execute.
- **Script scheduler**: run Luau code on the attached clients at a set time or with **Run now**.

### What was new in v1.5.0

- **Crack panel**: click **Crack** in the status bar (or open **Settings → Crack**). It shows the crack version, the Madium version, the Roblox build and the connected clients.
- **Repair now**, **Diagnose**, **Check for update**, **Auto-update toggle**, **Changelog**, **Restore original** and **Uninstall**.
- **Clients panel**: shows the real Roblox avatar, the display name, the @username and the account ID of the connected client.
- **Roblox watcher**: when Roblox installs a new build, the watcher patches it and points the `roblox-player` handler to the patched build.
- **Arreglar-Madium.exe**: one click fix for a PC where the client stays on "connecting". It closes Roblox and Madium, re-applies the Madium files to the Roblox build, fixes the handler, the settings and the Defender exclusions, and opens Madium again.

## If the client stays yellow "connecting"

- Close every Roblox window first: right click the taskbar → Task Manager → end every `RobloxPlayerBeta.exe` (also the old ones) and `Madium.exe`. Madium Versions fails with `Acceso denegado (os error 5)` while Roblox is open.
- Open Madium and let it update to 4.1.2 (Settings → About → Check for updates). This crack needs Madium 4.1.2; an older Madium shows `Your Madium app is still older than this crack`.
- Run `Arreglar-Madium.exe` as admin (right click → Run as administrator). It closes Roblox and Madium, patches Madium, re-installs the files into the supported Roblox build, removes old Roblox versions and opens Madium again. If Windows shows `Unknown publisher` say Yes; if it shows `Failed to remove temporary directory ... _MEI...` just click OK, it is harmless (fixed in v1.18.0).
- In Madium → **Versions**, uninstall the old **Unsupported** versions, and press **Install or repair** on the supported one if it still says `couldn't replace the existing copy of this version` (Roblox must be closed).
- Always press **Launch Roblox** inside Madium. A desktop shortcut or the Roblox website starts an unpatched build and the client stays on "connecting" forever.
- Or turn on **Auto-repair Roblox** in the Crack panel so it fixes itself.

## Auto-update

The crack updates itself. `MadiumAutoPatch` checks `version.json` every hour and downloads the new files from the latest release. You do not need to download again. **Check for update** in the Crack panel has an **Update now** button that updates right away.

`version.json` lists the latest version and the sha256 of each file.

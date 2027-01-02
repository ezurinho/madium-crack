# Madium Crack

Lifetime patch for Madium 4.1.3 (and 4.1.2 / 4.1.1 / 4.1.0) (Windows). Made by Ezur746.

What it does:
- **License patch (proxy DLL)**: the Roblox folder gets `Madium.dll`, `RobloxPlayerBeta_m.dll` (the real loader), `RobloxPlayerBeta.dll` (a 6.6 KB proxy), `cache.bin`, `Madium.version` and `Madium.cache-added`. The proxy registers a DLL load notification before it loads the real loader, so when the loader maps `Madium.dll` the proxy writes the local offsets table (`AutoPatch\offsets_local.txt`) into Madium's globals and then writes the three license patches **before** `Madium.dll` runs its own entry point. No debugger, no guard process, no memory scan, no task.
- **Lifetime text**: the account shows `Lifetime` instead of `Account active` / `Active`.
- **Brand text**: the header shows `Madium · made by Ezur746 · crack v1.36.0`.
- **Version text**: the title bar and the status bar show `crack v1.36.0 · Madium 4.1.3`. The Madium version is read live from Madium's release store, so it stays right after Madium updates.
- **Auto-patch inside Madium**: the patched Madium app starts `AutoPatch\MadiumAutoPatch.exe` by itself while it is open and the watcher exits about 20 seconds after Madium closes. No scheduled task, no Run key. The watcher keeps `Madium.exe` patched, keeps the proxy layout in the Roblox folders, reads Roblox log stats for the HUD and applies presets.
- **Instant self-update**: the watcher reads `version.json` from GitHub every 20 seconds. When a newer crack version is out, it downloads the new files, checks every sha256, re-patches `Madium.exe` with the new UI, restarts itself and restarts Madium automatically (toggle **Auto-restart Madium**, on by default). You do not need to download the installer again. **Check for update** in the Crack panel still works too.
- **Roblox presets**: one-click FFlags presets for any Roblox install (Roblox, Fishstrap, Bloxstrap, Froststrap, Voidstrap, Hydroxide, or any `*\\Versions\\version-*\\ClientSettings` folder):
  - **Max FPS**: sets `FramerateCap` 9999 in `GlobalBasicSettings_13.xml` (the real FPS unlock above 240) plus the FPS flags.
  - **Low ping**: network and tick-rate flags.
  - **Low graphics**: texture 0, FRM quality 1, MSAA 1, CSG LOD 0, grass 0, gray sky, D3D11 and no DPI scale.
  - **D3D11**: Direct3D 11 selected, Vulkan and OpenGL off.
  - **All-in-one**: all of the above (including `FramerateCap` 9999).
  - **Default**: restores your original `ClientAppSettings.json` and `FramerateCap`.
  The first time it writes `ClientAppSettings.json.crack-orig` (a backup of your file) and `GlobalBasicSettings_13.xml.crack-orig` and merges the preset keys into your file (your other flags and settings stay). Switching to a preset that does not set the FPS cap (Low ping, Low graphics, D3D11) puts the original `FramerateCap` back. Flags outside Roblox's official allowlist are ignored by Roblox and never break anything. The saved preset is applied again when Roblox installs a new version and when Roblox resets `FramerateCap`.
- **Crack presets**: **Full auto** (auto-update on, auto-restart on), **Lite** (auto-update on, auto-restart off) and **Manual** (auto-update off, auto-restart off).
- **Crack panel**: a **Crack** button in the status bar (and a **Crack** section in Settings) opens the panel. It shows the crack version, Madium version, Roblox build, connected clients, **Auto-patch** (watcher alive: `running · checked 3s ago · v1.27.0`), **Update** (`ok · latest vX` or the error), **Agent** and **Failed**. Buttons: **Diagnose**, **Run agent now**, **Check for update** (with **Update now**), **Changelog**, **Logs**, **Auto-update** toggle, **Copy diagnostics**, **Restore original**, **Uninstall** (both ask to click again to confirm), **Roblox presets**, **Crack presets**, **Auto-restart Madium**, **Stats HUD**, **Record clip** (15/30/60 seconds, saved to `Config\clips\clip-<date>.webm`, **Clips folder**) and the **Crack extras**.
- **Clients panel**: shows the real Roblox avatar, display name, @username and account ID of the connected client.
- **Stats HUD**: a floating panel (toggle in the Crack panel) shows the connected clients, per-client PID, memory, CPU, in-game state and uptime, plus **FPS** (with the lowest FPS), **Ping** (with the highest ping) and **GPU** time (the watcher reads Roblox's own log telemetry into `Config\crack-stats.json`).
- **Crack Agent**: an autonomous helper in the auto-patch (no chat, no account, no LLM). It watches the PC every few seconds, decides with rules, acts, verifies, rolls back when a fix makes things worse and learns which fix works per symptom (`AutoPatch\agent_memory.json`). It handles old Roblox versions, missing or wrong Madium files in the Roblox folder, a deleted `Madium.exe` (restores the backup and patches it again), leftover `_MEI` temp folders, the `roblox-player` handler and a Roblox client that is running but not attached (closes Roblox and starts it again from the patched folder; never while a game is running). It reports what it cannot fix: Madium app updates, Defender quarantine events, missing Defender exclusions and low disk space.
- **No update block, no repair**: the old Roblox update block (hosts file) and the repair tool (`Arreglar-Madium.exe`) are gone. If an old block is still in the hosts file, the watcher removes it once. If Roblox is open, the **Diagnose** button and the Agent show what to do.

## Download

- **Installer (fresh PC)**: [Installer-1.1.2-crack.exe](https://github.com/ezurinho/madium-crack/releases/latest/download/Installer-1.1.2-crack.exe)
- **Patcher (existing install)**: [MadiumPatcher.exe](https://github.com/ezurinho/madium-crack/releases/latest/download/MadiumPatcher.exe)
- **Manifest**: [version.json](https://github.com/ezurinho/madium-crack/releases/latest/download/version.json)

## How to use

1. Get `Installer-1.1.2-crack.exe` (the official-look installer, 33.0 MB).
2. Double-click it and accept the Windows prompt (it runs as admin so it can write into the Roblox folder). The official Madium installer opens: click **Install Madium**.
3. It downloads and installs Madium (plus the required Microsoft components and shortcuts). A hidden watcher patches `Bin\Madium.exe` right away (license + `Lifetime` + `made by Ezur746`) and copies the AutoPatch files to `AutoPatch\`. No task or Run key is created.
   - If the official installer does not install Madium, the wrapper asks to install it directly: it downloads the official `Madium.exe`, installs it patched and sets up the shortcuts and the AutoPatch files.
4. When the installer closes, the wrapper installs Madium's files + the proxy DLL into the supported Roblox build (`0.751.0.40504`): `Madium.dll`, `RobloxPlayerBeta_m.dll` (the real loader), `RobloxPlayerBeta.dll` (the small proxy), `cache.bin`, `Madium.version` and `Madium.cache-added`. It also points the `roblox-player` handler to the patched exe and sets `roblox.install_path` + `roblox.auto_execute` in Madium's settings. Roblox must be closed for this step.
5. Open Madium: the account shows `Lifetime` and the header shows `Madium · made by Ezur746`. STATUS shows Roblox `Ready 0.751.0.40504`. The Crack panel starts the auto-patch by itself.
6. Click **Launch Roblox** inside Madium (or press `Ctrl+Shift+R`). Do not open Roblox from the desktop shortcut or the website: the patched build only attaches when Madium starts it.
7. If Madium updates itself, the auto-patch re-patches it right away while Madium is open.
8. Open the **Crack** panel and pick a **Roblox preset** (for example **Max FPS** or **Low graphics**), then restart Roblox.

If the Roblox patch was skipped (Roblox was open, or a different Roblox version is installed), open Madium, go to **Versions**, pick the supported version and click **Install into Roblox** (Roblox must be closed). Then open the Crack panel: the auto-patch upgrades the folder to the proxy layout within a minute.

Works on a fresh PC with no Madium installed. To patch an existing install instead, run `MadiumPatcher.exe` (GUI) or `MadiumPatcherCLI.exe --cli`.

## Folders

| Folder | What is inside |
| --- | --- |
| `patcher/` | `madium_core.py` (patch logic), `crack_ui.js` (the injected Crack panel: status, Diagnose, updates, presets, Stats HUD and clip recorder), `embed_ui.py` + `jsmin.py` (minify `crack_ui.js` and embed it into `madium_core.py`) and `MadiumPatcher.py` (GUI + CLI app to patch an installed Madium.exe, install the AutoPatch files, restore the backup, check status). |
| `autopatch/` | `madium_autopatch.py`: the watcher that starts with Madium, keeps Madium patched, installs the proxy layout into the Roblox folders, applies the Roblox presets, reads Roblox stats and self-updates from the releases repo. |
| `official/` | `MadiumOfficialSetup.py` + `build_official.py`: the official-look installer (runs the real Madium Flutter installer UI from the original installer CAB, patches the installed exe, copies the AutoPatch files, patches Roblox with the proxy layout, and has a direct fallback install). |
| `verify/` | `madium_verify.py`, `mcp_call.py`, `uia_probe.ps1`, `expected.json` (runtime checks: UI text via UI Automation + MCP status, expected patched sha256). |
| `assets/` | Madium icon (`madium.ico`), logo (`madium_logo_big.png`, `logo.svg`). |
| `tools/` | `build_release.py`: builds the release from a repo checkout in one command. |

## How the patch works

- **License patch (Madium.exe)**: Patch A2 (82 byte block) + Patch B2 force a valid lifetime license and never call the auth server; Patch A + B + fallback C handle 4.1.0. 4.1.1 and 4.1.2 use A2 + B2. 4.1.0, 4.1.1 and 4.1.2 exes are all detected and patched automatically.
- **License patch (Roblox folder)**: `RobloxPlayerBeta.dll` in the Roblox version folder is a 6.6 KB proxy (`guard_sc/proxy_prod_new/proxy_robottest.c` + `proxy_patches.h` in the build workspace). Its `DllMain` registers `LdrRegisterDllNotification`, then loads `RobloxPlayerBeta_m.dll` (the real Madium loader from the manifest). When the loader maps `Madium.dll`, the callback first reads `AutoPatch\offsets_local.txt` and writes `[Madium.dll + global] = base(RobloxPlayerBeta.exe) + RVA` for every line (129 lines: the 7 fixed globals, the 10 init hooks (0x00, 0x01, 0x06, 0x07, 0x64, 0x65, 0x66, 0x7b, 0x7c, 0x82), key 0x27, NameManager / class / property lookups, Luau VM globals and tags, userdata tags, thread/TLS, ClickDetector events, slot vtables, OperatorDelete, Mutex lock/unlock, FFlags, TaskScheduler, Reflection type getters, WeakObjectRef helpers, lua_State getter, KTable, FireTouchInterest, KeyCode table, RbxTransport stream/channel, network hooks, Task::spawn, Reflection Variant family, RakNet packet helpers, Connection helpers, LocalPlayer getter, SetFFlag, SharedString, RBXCRASH and renderer present/resize hooks), then writes three small patches before `Madium.dll`'s entry point runs: skip the license gate (`0x4e09c4`), skip the wait loop (`0x4e0b3d`), skip the follow-up check (`0x4e0eed`). The proxy logs to `AutoPatch\guard.log` (including `offsets: written=N bad=M`). The proxy exports `run` and forwards it to the real loader.
- **Frontend text**: rewrites the embedded Tauri asset that holds the account text (brotli, recompressed in place, asset table length updated): `Account active` / `Active` -> `Lifetime`, `Madium · made by Ezur746`, `crack v1.36.0 · Madium 4.1.3`, plus the Crack panel script. The asset is found by content, so a new hashed file name in a future version still works. 4.1.0 uses 135,367 bytes, 4.1.1 uses 151,398 bytes, 4.1.2 uses 152,751 bytes.
- **Health check display**: the patched frontend wraps the app's `invoke` so a folder with the proxy layout shows as `patched` in the Madium app (the Rust check compares `RobloxPlayerBeta.dll` with the manifest hash, which the proxy replaces). The proxy layout is listed by the watcher in `Config\crack-watch.json` (`roblox_patched`).

Original 4.1.2 exe sha256: `38371c78216e75663becd53fbd2abaf7f61513dd0a163cee71cb4263ac1fa0c0`
Original 4.1.1 exe sha256: `580eb0504001e9f3a4b918c76793653c30077ef52376ffec637289e59e70e538`
Original 4.1.0 exe sha256: `c2d79e2ad73267bb833e8b4ae93bfc45f397208a0d6c6099b1b3153af469f003`

Patched sha256 values are in `verify/expected.json` and in the release notes.

## Build

Needs Python 3.14 with `brotli`, `pyinstaller` and `pefile`, plus Node (esbuild) for the panel script.

The current release (v1.36.0) is built like this (or run `python tools\build_release.py --root PATH\to\workspace --repo PATH\to\repo` to run all steps; it aborts if RocketLeague.exe is running):
1. `embed` — minifies `patcher\crack_ui.js` with esbuild and writes it into `patcher\madium_core.py` (it also checks the frontend asset fits the 4.1.0 / 4.1.1 / 4.1.2 slots when the original exe backups are in `backups\`).
2. `patch` — patches the supported Madium originals (4.1.2, 4.1.1, 4.1.0) with `patcher/madium_core.py` (`build_full`) and writes `v1360_exe_shas.json`.
3. `autopatch`, `wrapper`, `patcher`, `patchercli` — frozen exes with PyInstaller (`--onefile`, `--windowed`; `--console` for `MadiumPatcherCLI.exe`): `MadiumAutoPatch.exe` from `autopatch\madium_autopatch.py`; `Installer-1.1.2.exe` from `official\MadiumOfficialSetup.py` with `official_app.zip`, `madium_autopatch.py`, `madium_core.py` and `MadiumAutoPatch.exe` added as data; `MadiumPatcher.exe` and `MadiumPatcherCLI.exe` from `patcher\MadiumPatcher.py` with `MadiumAutoPatch.exe`, `madium_autopatch.py` and `madium_core.py` added as data.
4. `hashes` — writes `v1360_build_hashes.json` with sizes and sha256/md5 of every release file.

## Official-look installer (Installer-1.1.2.exe)

The original `Installer-1.1.2.exe` (10,262,016 bytes, sha256 `9d5b3be1f5525dc84ae008563f0131e6c1af40f9c73febdd4746aec078359bee`) is a small bootstrapper with a `PAYLOAD_CAB` resource that holds the official Flutter installer app (`MadiumInstaller.exe`, `flutter_windows.dll`, `data/app.so`, `data/flutter_assets/*`).

`official/MadiumOfficialSetup.py` embeds that official Flutter app and runs it as is (same UI, same logo, same flow: Welcome to Madium -> download `https://165.245.199.89/ui/Madium.exe` -> install -> shortcuts). A hidden watcher patches `Bin\Madium.exe` as soon as the installer writes it (or its `.download` file) with the license + Lifetime + brand patch, and copies the AutoPatch files (`madium_autopatch.py`, `madium_core.py`, `MadiumAutoPatch.exe`, `MadiumPatcher.exe`) to `<install>\AutoPatch\`. No task and no Run key: the patched Madium app starts the watcher while it is open. The exe keeps the original icon and version info (Madium Installer 1.1.2). Works on a fresh PC with no Madium installed.

If the official installer closes without installing Madium, the wrapper asks "Install it directly now?" and installs it itself: downloads the official `Madium.exe`, patches it, writes `Bin\Madium.exe`, copies the `Installer` files and `install-state.json`, creates the shortcuts and copies the AutoPatch files.

After the install, the wrapper also patches the supported Roblox build itself (`patch_roblox`): it reads `https://165.245.199.89/endpoints/madiumversion` for the supported version (`0.751.0.40504`, folder `version-dad5a61e875c45b3`) and `https://165.245.199.89/manifest.json` for the files, finds the Roblox version folders in `Program Files`, `Program Files (x86)`, `%LOCALAPPDATA%\Roblox\Versions` and `%LOCALAPPDATA%\Fishstrap\Versions`, writes the proxy layout (`Madium.dll`, `RobloxPlayerBeta_m.dll`, proxy `RobloxPlayerBeta.dll`, `cache.bin`, `Madium.version`, `Madium.cache-added`), points the `roblox-player` handler to the patched exe, adds a Defender exclusion and sets `roblox.install_path` + `roblox.auto_execute` in `%LOCALAPPDATA%\Madium\Config\settings.json`. The wrapper is built with `--uac-admin` so it can write into `Program Files`. `--no-roblox` skips this step; `--roblox-test --dir PATH --result-out PATH` tests it in a sandbox folder.

Build: `python tools\build_release.py --root PATH\to\workspace --repo PATH\to\repo embed patch autopatch wrapper patcher patchercli hashes`

## Installer

`Installer-1.1.2-crack.exe` (built from `official/MadiumOfficialSetup.py`) installs Madium 4.1.2 (or 4.1.1 / 4.1.0) already patched and leaves auto-update working:
- extracts the files to `%LOCALAPPDATA%\Madium` (or a folder you pick),
- writes `Installer\install-state.json`,
- creates Start Menu + Desktop shortcuts (`Madium.lnk` -> `Installer\MadiumInstaller.exe`),
- copies the AutoPatch files to `<install>\AutoPatch\` (the patched Madium app starts them),
- patches the supported Roblox build with the proxy layout,
- verifies the installed exe sha256.

Test flags: `--selftest`, `--fallback-test`, `--roblox-test --dir PATH --result-out PATH`, `--no-roblox`, `--no-fallback`.

## Patcher

`MadiumPatcher.exe` (GUI) / `MadiumPatcherCLI.exe --cli [--exe PATH] [--no-lifetime] [--autopatch] [--restore [PATH]] [--status] [--json]`:
- patches an installed Madium.exe in place (backup in `backups\`), then verifies,
- copies the AutoPatch files to `<install>\AutoPatch\` (**Install AutoPatch**; also done automatically after **Patch Madium**),
- **Restore backup**: puts the original Madium.exe back from a backup (checks that the backup is a real original),
- **Status**: shows the exe sha256, license/text flags, if the AutoPatch files are installed, if the watcher is running, the crack version, the Roblox patch state (`Madium.version` + `RobloxPlayerBeta_m.dll`) and the last autopatch log lines.

## Auto-update and self-update

Current release: **v1.36.0** (`version.json` in `ezurinho/madium-crack`).

- The watcher keeps `madium_autopatch.py` + `madium_core.py` + `MadiumAutoPatch.exe` + `MadiumPatcher.exe` in `<install>\AutoPatch\` and runs hidden while Madium is open (frozen exe, no Python needed). It exits about 20 seconds after Madium closes.
- Every 20 seconds it reads `https://github.com/ezurinho/madium-crack/releases/latest/download/version.json`. If `version` is newer than the local `crack_version.json`, it downloads the new files, checks each sha256, replaces them, re-patches `Madium.exe` with the new UI, restarts itself and restarts Madium (toggle **Auto-restart Madium**). Failed files retry every 15 seconds.
- **Update now** (Crack panel): writes `crack.update_requested` to `Config\settings.json`; the watcher sees it within 3 seconds and checks for the update right away. The panel also checks GitHub every minute by itself and asks the watcher to update as soon as a new version is published.
- **Roblox presets**: stored in `AutoPatch\fflags_state.json` (`preset`, `dirs`, `gbs`, `request`). The panel writes `crack.fflags_request` (`<preset>|<ts>`); the watcher applies it, writes `ClientAppSettings.json` into every Roblox `ClientSettings` folder it finds (backup `ClientAppSettings.json.crack-orig`) and sets `FramerateCap` 9999 in `GlobalBasicSettings_13.xml` for fps and max (backup `GlobalBasicSettings_13.xml.crack-orig`), then clears the request. The saved preset is applied again when a new Roblox version folder shows up or when Roblox resets `FramerateCap`.
- **Local offsets**: the watcher writes `AutoPatch\offsets_local.txt` (129 lines) from the release files when it starts, on every Roblox check and when it patches a Roblox folder. The proxy reads it when Roblox loads `Madium.dll`.
- Restore original and Uninstall clear the Roblox flags (`crack.roblox_missing`, `crack.app_pending`) from `Config\settings.json`; Uninstall also restores the original `ClientAppSettings.json` and removes the proxy files it added.
- `madium_autopatch.py --update` forces an update check; `--once` runs one pass (including the Roblox folder patch and presets) and exits.
- Backups of the original exe are kept in `backups\` (autopatch keeps the last 6).

## Changelog

### What is new in v1.36.0

- **Madium 4.1.3 supported**: the patched `Madium.exe` is the 4.1.3 build (license A2 + B2, `Lifetime`, `made by Ezur746`, `crack v1.36.0 · Madium 4.1.3`); 4.1.2 / 4.1.1 / 4.1.0 still work.
- **New proxy for 4.1.3**: `RobloxPlayerBeta.dll` matches the 4.1.3 module, so Roblox no longer crashes with `unexpected bytes in Madium.dll`.
- **4.1.3 offsets table (129 lines)**: the 4.1.3 module writes a new built-in table; the local offsets file and the proxy use the 4.1.3 globals.
- **No version mix-ups**: the watcher never downloads Madium module files newer than the installed app; if Madium updates to an unknown build, the Roblox watch pauses until the crack updates.

### What is new in v1.35.0

- **129-line offsets table**: the 7 fixed globals, the 10 init hooks (0x00, 0x01, 0x06, 0x07, 0x64, 0x65, 0x66, 0x7b, 0x7c, 0x82), key 0x27, NameManager / class / property lookups, Luau VM globals and tags, userdata tags, thread/TLS, ClickDetector events, slot vtables, OperatorDelete, Mutex lock/unlock, FFlags, TaskScheduler, Reflection type getters, WeakObjectRef helpers, lua_State getter, KTable, FireTouchInterest, KeyCode table, RbxTransport stream/channel, network hooks, Task::spawn, Reflection Variant family, RakNet packet helpers, Connection helpers, LocalPlayer getter, SetFFlag, SharedString, RBXCRASH and renderer present/resize hooks.
- **Network and input keys**: Madium now has the D3D11 present and swapchain resize hooks, the Vulkan present hook, the DataModel ScriptContext getter, the callback variant ops table and the ValueTable helpers.
- **Still 4.1.2**: `Madium.dll`, `RobloxPlayerBeta_m.dll` and `cache.bin` did not change; `crack v1.35.0 · Madium 4.1.2`, 4.1.0 / 4.1.1 / 4.1.2 supported.

### What is new in v1.34.0

- **125-line offsets table**: the 7 fixed globals, the 10 init hooks (0x00, 0x01, 0x06, 0x07, 0x64, 0x65, 0x66, 0x7b, 0x7c, 0x82), key 0x27, NameManager / class / property lookups, Luau VM globals and tags, userdata tags, thread/TLS, ClickDetector events, slot vtables, OperatorDelete, Mutex lock/unlock, FFlags, TaskScheduler, Reflection type getters, WeakObjectRef helpers, lua_State getter, KTable, FireTouchInterest, KeyCode table, RbxTransport stream/channel, network hooks, Task::spawn, Reflection Variant family, RakNet packet helpers, Connection helpers, LocalPlayer getter, SetFFlag, SharedString, RBXCRASH and renderer present/resize hooks.
- **Network and input keys**: Madium now has the D3D11 present and swapchain resize hooks, the Vulkan present hook, the DataModel ScriptContext getter, the callback variant ops table and the ValueTable helpers.
- **Still 4.1.2**: `Madium.dll`, `RobloxPlayerBeta_m.dll` and `cache.bin` did not change; `crack v1.34.0 · Madium 4.1.2`, 4.1.0 / 4.1.1 / 4.1.2 supported.

### What is new in v1.33.0

- **123-line offsets table**: the 7 fixed globals, the 10 init hooks (0x00, 0x01, 0x06, 0x07, 0x64, 0x65, 0x66, 0x7b, 0x7c, 0x82), key 0x27, NameManager / class / property lookups, Luau VM globals and tags, userdata tags, thread/TLS, ClickDetector events, slot vtables, OperatorDelete, Mutex lock/unlock, FFlags, TaskScheduler, Reflection type getters, WeakObjectRef helpers, lua_State getter, KTable, FireTouchInterest, KeyCode table, RbxTransport stream/channel, network hooks, Task::spawn, Reflection Variant family, RakNet packet helpers, Connection helpers, LocalPlayer getter, SetFFlag, SharedString, RBXCRASH and renderer present/resize hooks.
- **Network and input keys**: Madium now has the D3D11 present and swapchain resize hooks, the Vulkan present hook, the DataModel ScriptContext getter, the callback variant ops table and the ValueTable helpers.
- **Still 4.1.2**: `Madium.dll`, `RobloxPlayerBeta_m.dll` and `cache.bin` did not change; `crack v1.33.0 · Madium 4.1.2`, 4.1.0 / 4.1.1 / 4.1.2 supported.

### What is new in v1.32.0

- **118-line offsets table**: the 7 fixed globals, the 10 init hooks (0x00, 0x01, 0x06, 0x07, 0x64, 0x65, 0x66, 0x7b, 0x7c, 0x82), key 0x27, NameManager / class / property lookups, Luau VM globals and tags, userdata tags, thread/TLS, ClickDetector events, slot vtables, OperatorDelete, Mutex lock/unlock, FFlags, TaskScheduler, Reflection type getters, WeakObjectRef helpers, lua_State getter, KTable, FireTouchInterest, KeyCode table, RbxTransport stream/channel, network hooks, Task::spawn, Reflection Variant family, RakNet packet helpers, Connection helpers, LocalPlayer getter, SetFFlag, SharedString, RBXCRASH and renderer present/resize hooks.
- **Network and input keys**: Madium now has the D3D11 present and swapchain resize hooks, the Vulkan present hook, the DataModel ScriptContext getter, the callback variant ops table and the ValueTable helpers.
- **Still 4.1.2**: `Madium.dll`, `RobloxPlayerBeta_m.dll` and `cache.bin` did not change; `crack v1.32.0 · Madium 4.1.2`, 4.1.0 / 4.1.1 / 4.1.2 supported.

### What is new in v1.31.0

- **114-line offsets table**: the 7 fixed globals, the 10 init hooks (0x00, 0x01, 0x06, 0x07, 0x64, 0x65, 0x66, 0x7b, 0x7c, 0x82), key 0x27, NameManager / class / property lookups, Luau VM globals and tags, userdata tags, thread/TLS, ClickDetector events, slot vtables, OperatorDelete, Mutex lock/unlock, FFlags, TaskScheduler, Reflection type getters, WeakObjectRef helpers, lua_State getter, KTable, FireTouchInterest, KeyCode table, RbxTransport stream/channel, network hooks, Task::spawn, Reflection Variant family, RakNet packet helpers, Connection helpers, LocalPlayer getter, SetFFlag, SharedString and RBXCRASH.
- **Network and input keys**: Madium now has signal Connection helpers, LocalPlayer getter, FFlags SetFFlag, SharedString ctor, RBXCRASH reporter and the RakPeer shutdown hook, plus the network hook set.
- **Still 4.1.2**: `Madium.dll`, `RobloxPlayerBeta_m.dll` and `cache.bin` did not change; `crack v1.31.0 · Madium 4.1.2`, 4.1.0 / 4.1.1 / 4.1.2 supported.

### What is new in v1.30.0

- **107-line offsets table**: the 7 fixed globals, the 10 init hooks (0x00, 0x01, 0x06, 0x07, 0x64, 0x65, 0x66, 0x7b, 0x7c, 0x82), key 0x27, NameManager / class / property lookups, Luau VM globals and tags, userdata tags, thread/TLS, ClickDetector events, slot vtables, OperatorDelete, Mutex lock/unlock, FFlags, TaskScheduler, Reflection type getters, WeakObjectRef helpers, lua_State getter, KTable, FireTouchInterest, KeyCode table, RbxTransport stream/channel, network hooks, Task::spawn, Reflection Variant family and RakNet packet helpers.
- **Network and input keys**: Madium now has Task::spawn, the Reflection Variant conversion family (CastArgs, Void/Tuple types), RakNet packet helpers, RbxTransport stream helpers and the full network hook set.
- **Still 4.1.2**: `Madium.dll`, `RobloxPlayerBeta_m.dll` and `cache.bin` did not change; `crack v1.30.0 · Madium 4.1.2`, 4.1.0 / 4.1.1 / 4.1.2 supported.

### What is new in v1.29.0

- **82-line offsets table**: the 7 fixed globals, the 10 init hooks (0x00, 0x01, 0x06, 0x07, 0x64, 0x65, 0x66, 0x7b, 0x7c, 0x82), key 0x27, NameManager / class / property lookups, Luau VM globals and tags, userdata tags, thread/TLS, ClickDetector events, slot vtables, OperatorDelete, Mutex lock/unlock, FFlags, TaskScheduler, Reflection type getters, WeakObjectRef helpers, lua_State getter, KTable, FireTouchInterest, KeyCode table, RbxTransport stream/channel and network hooks.
- **Network and input keys**: Madium now has the RbxTransport stream create/append/destroy, channel config, RakNet send/receive, RbxTransport send, lua_State getter, KTable, FireTouchInterest and the VK -> KeyCode table.
- **Still 4.1.2**: `Madium.dll`, `RobloxPlayerBeta_m.dll` and `cache.bin` did not change; `crack v1.29.0 · Madium 4.1.2`, 4.1.0 / 4.1.1 / 4.1.2 supported.

### What is new in v1.28.0

- **68-line offsets table**: the 7 fixed globals, the 10 init hooks (0x00, 0x01, 0x06, 0x07, 0x64, 0x65, 0x66, 0x7b, 0x7c, 0x82), key 0x27, NameManager / class / property lookups, Luau VM globals and tags, userdata tags, thread/TLS, ClickDetector events, slot vtables, OperatorDelete, Mutex lock/unlock, FFlags, TaskScheduler, Reflection type getters, WeakObjectRef helpers and more.
- **Locks and engine keys**: Madium critical sections now have their Roblox Mutex lock and unlock, FFlags registry, TaskScheduler frame-time setter and Reflection type getters, so scripts run without hitting missing pointers.
- **Hooks**: all 10 init hooks are mapped and verified (0x00, 0x01, 0x06, 0x07, 0x64, 0x65, 0x66, 0x7b, 0x7c, 0x82).
- **Still 4.1.2**: `Madium.dll`, `RobloxPlayerBeta_m.dll` and `cache.bin` did not change; `crack v1.28.0 · Madium 4.1.2`, 4.1.0 / 4.1.1 / 4.1.2 supported.

### What is new in v1.27.0

- **New proxy DLL (6.6 KB)**: it writes the local offsets table into Madium's globals before `Madium.dll` starts, then applies the three license patches as before.
- **Local offsets table (51 lines)**: the 7 fixed globals, the 10 init hooks (0x00, 0x01, 0x06, 0x07, 0x64, 0x65, 0x66, 0x7b, 0x7c, 0x82), key 0x27, NameManager / class / property lookups, Luau VM globals and tags, userdata tags, thread/TLS, ClickDetector events, slot vtables, OperatorDelete and more
- **Autopatch writes `AutoPatch\offsets_local.txt`**: built into the release; written when the watcher starts, on every Roblox check and when it patches a Roblox folder.
- **Automatic upgrade**: existing installs self-update to v1.27.0, the watcher restarts and re-patches the Roblox folder with the new proxy and the offsets file.
- **Still 4.1.2**: `Madium.dll`, `RobloxPlayerBeta_m.dll` and `cache.bin` did not change; `crack v1.27.0 · Madium 4.1.2`, 4.1.0 / 4.1.1 / 4.1.2 supported.

### What is new in v1.26.0

- **Max FPS and All-in-one now unlock the real FPS cap**: they set `FramerateCap` to `9999` in `GlobalBasicSettings_13.xml`. Before the first write the file is copied to `GlobalBasicSettings_13.xml.crack-orig`; only that number changes. **Default** puts the original back, and switching to a preset without the FPS cap (Low ping, Low graphics, D3D11) restores it too.
- **The watcher keeps the cap**: if Roblox resets `FramerateCap`, the watcher writes `9999` again on its next tick.
- **Stronger Low graphics and All-in-one presets** (all flags on the Roblox allowlist): `DFIntTextureQualityOverride` 0, `DFIntDebugFRMQualityLevelOverride` 1, `DFIntCSGLevelOfDetailSwitchingDistance` (+L12/L23/L34) 0, `FIntFRMMaxGrassDistance` 0, `FIntFRMMinGrassDistance` 0, `FIntDebugForceMSAASamples` 1, `FFlagDebugSkyGray` true, `FFlagDebugGraphicsPreferD3D11` true, `DFFlagDisableDPIScale` true.
- **Safe when the cap file is missing**: if `GlobalBasicSettings_13.xml` does not exist, cannot be written or has no `FramerateCap` line, the presets still apply the flags and nothing breaks.
- **Fix: `--once` now patches the Roblox folder too** (it runs the same Roblox watch pass as the normal loop).
- **Still 4.1.2**: license Patch A2 + B2, Lifetime, made by Ezur746, `crack v1.26.0 · Madium 4.1.2`, 4.1.0 / 4.1.1 / 4.1.2 supported.

### What is new in v1.25.0

- **Fix: Roblox no longer crashes a few seconds after Attach.** The v1.24.0 guard attached to Roblox as a debugger. The protected loader build of `RobloxPlayerBeta.dll` checks for a debugger while it starts, saw the guard, and killed the game about ten seconds after the attach. The debugger guard is gone, and so is the temporary memory guard.
- **New: a tiny proxy DLL patches Madium.dll while the loader maps it.** `RobloxPlayerBeta.dll` in the Roblox folder is a 5.6 KB proxy that loads the real loader DLL (renamed `RobloxPlayerBeta_m.dll`). The proxy registers `LdrRegisterDllNotification` before it loads the loader, so when the loader maps `Madium.dll` the proxy writes the three license patches **before** `Madium.dll` runs its own entry point. No debugger, no guard process, no task.
- **Removed: Block Roblox updates.** The hosts block, the pause, the `Blocker` row and the toggle are gone. An old block in the hosts file is cleaned once.
- **Removed: repair.** `Arreglar-Madium.exe`, **Repair everything**, **Auto-repair Roblox** and the `--repair` installer flags are gone.
- **Auto-patch inside Madium**: the patched Madium app starts `AutoPatch\MadiumAutoPatch.exe` while it is open and the watcher exits about 20 seconds after Madium closes. No scheduled task and no Run key.
- **Instant self-update**: the watcher checks GitHub every 20 seconds and retries failed files every 15 seconds. When a new release is ready it updates, re-patches `Madium.exe`, restarts itself and restarts Madium without pressing anything. Auto-restart no longer waits for Roblox to close.
- **New: Roblox presets** in the Crack panel: **Max FPS**, **Low ping**, **Low graphics**, **D3D11**, **All-in-one** and **Default**. Works with any Roblox / Fishstrap / Bloxstrap / Froststrap / Voidstrap / Hydroxide install (autodetect, backup of your original `ClientAppSettings.json`, merge, restore). Flags outside Roblox's official allowlist are ignored by Roblox and never break anything.
- **New: Crack presets** in the Crack panel: **Full auto**, **Lite** and **Manual**.
- **Panel health fix**: the patched frontend marks a folder with the proxy layout as `patched` in the Madium app, so Versions and Launch keep working normally.
- **Still 4.1.2**: license Patch A2 + B2, Lifetime, made by Ezur746, `crack v1.25.0 · Madium 4.1.2`, 4.1.0 / 4.1.1 / 4.1.2 supported.

### Earlier versions

- **v1.24.0**: in-memory license gate patch while Roblox loads (debugger guard; replaced in v1.25.0).
- **v1.23.x**: safer self-update, Update row, Crack Agent learns per situation, build tool.
- **v1.22.0**: Repair everything button in the panel.
- **v1.21.0**: Crack Agent memory per situation, more self-fixes.
- **v1.20.0**: Crack Agent (autonomous, learns, anticipates app updates).
- **v1.19.0**: Madium 4.1.2 support.
- **v1.18.0**: clean child env (no `_MEI` dialog), old Roblox version cleanup.
- **v1.17.x**: lean panel, auto-patch heartbeat, logs in panel, update badge.
- **v1.16.0**: auto-restart Madium, Fishstrap support.
- **v1.14.0**: Madium 4.1.1 support, Update now, one repo.
- **v1.13.0 and older**: Launch Roblox, themes, Stats HUD, clip recorder, presets, script scheduler and more (most of these now live in Madium's own Settings).

## If the client stays yellow "connecting"

- Close every Roblox window first: right click the taskbar → Task Manager → end every `RobloxPlayerBeta.exe` (also the old ones) and `Madium.exe`. Madium Versions fails with `Acceso denegado (os error 5)` while Roblox is open.
- Open Madium and let it update to 4.1.2 (Settings → About → Check for updates). This crack needs Madium 4.1.2; an older Madium shows `Your Madium app is still older than this crack`.
- In Madium → **Versions**, uninstall the old **Unsupported** versions and press **Install** on the supported one (Roblox must be closed). Open Madium again: the auto-patch installs the proxy layout into the supported Roblox folder within a minute and the Crack panel shows `Auto-patch: running`.
- Run `MadiumPatcher.exe` (existing install) or `Installer-1.1.2-crack.exe` (fresh PC) again if files are missing. It patches `Madium.exe`, copies the AutoPatch files and patches the Roblox folder with the proxy layout.
- Always press **Launch Roblox** inside Madium. A desktop shortcut or the Roblox website starts an unpatched build and the client stays on "connecting" forever.
- Open the Crack panel → **Diagnose** to see what is missing, and **Logs** for the last auto-patch lines.

## Auto-update

The crack updates itself. While Madium is open, `MadiumAutoPatch` checks `version.json` every 20 seconds, downloads the new files from the latest release, re-patches `Madium.exe`, restarts itself and restarts Madium. You do not need to download again. **Check for update** in the Crack panel has an **Update now** button that updates right away.

`version.json` lists the latest version and the sha256 of each file.

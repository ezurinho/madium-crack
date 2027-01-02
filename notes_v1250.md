# Madium Crack v1.25.0

## What is new in v1.25.0

- **Fix: Roblox no longer crashes a few seconds after Attach.** The v1.24.0 guard attached to Roblox as a debugger. The protected loader build of `RobloxPlayerBeta.dll` checks for a debugger while it starts, saw the guard, and killed the game about ten seconds after the attach. The debugger guard is gone, and so is the temporary memory guard.
- **New: a tiny proxy DLL patches Madium.dll while the loader maps it.** `RobloxPlayerBeta.dll` in the Roblox folder is now a 5.6 KB proxy that loads the real loader DLL (renamed `RobloxPlayerBeta_m.dll`). The proxy registers `LdrRegisterDllNotification` before it loads the loader, so when the loader maps `Madium.dll` the proxy writes the three license patches **before** `Madium.dll` runs its own entry point. No debugger, no guard process, no memory scan, no task.
- **Removed: Block Roblox updates.** The hosts block, the pause, the Blocker row and the toggle are gone. An old block in the hosts file is cleaned once.
- **Removed: repair.** `Arreglar-Madium.exe`, **Repair everything**, **Auto-repair Roblox** and the `--repair` installer flags are gone.
- **Auto-patch inside Madium**: the patched Madium app starts `AutoPatch\MadiumAutoPatch.exe` while it is open and the watcher exits about 20 seconds after Madium closes. No scheduled task and no Run key.
- **Instant self-update**: the watcher checks GitHub every 20 seconds and retries failed files every 15 seconds. When a new release is ready it updates, re-patches `Madium.exe`, restarts itself and restarts Madium without pressing anything. Auto-restart no longer waits for Roblox to close.
- **New: Roblox presets** in the Crack panel: **Max FPS**, **Low ping**, **Low graphics**, **D3D11**, **All-in-one** and **Default**. Works with any Roblox / Fishstrap / Bloxstrap / Froststrap / Voidstrap / Hydroxide install: it finds every `Versions\version-*\ClientSettings` folder (plus Fishstrap `Modifications\ClientSettings`), backs up your original `ClientAppSettings.json` to `ClientAppSettings.json.crack-orig`, merges the preset keys into your file (your other flags stay) and restores the backup on **Default**. Flags outside Roblox's official allowlist are ignored by Roblox and never break anything. The saved preset is applied again when Roblox installs a new version.
- **New: Crack presets** in the Crack panel: **Full auto** (auto-update on, auto-restart on), **Lite** (auto-update on, auto-restart off) and **Manual** (auto-update off, auto-restart off).
- **Panel health fix**: the patched frontend marks a folder with the proxy layout as `patched` in the Madium app, so Versions and Launch keep working normally.
- **Same result as before**: the client connects without a valid license, the panel shows `Client: 1 of 1 connected`, and the app sends settings and scripts to the game.
- **Still 4.1.2**: license Patch A2 + B2, Lifetime, made by Ezur746, `crack v1.25.0 · Madium 4.1.2`, 4.1.0 / 4.1.1 / 4.1.2 supported.

## How the proxy works

- The Roblox folder gets `Madium.dll` (official 4.1.2), `RobloxPlayerBeta_m.dll` (the loader DLL from the Madium manifest) and `RobloxPlayerBeta.dll` (the proxy). The original `RobloxPlayerBeta.dll` is kept as `RobloxPlayerBeta_old.dll`.
- The game exe imports `run` from `RobloxPlayerBeta.dll`. The proxy's `DllMain` registers a DLL load notification, then loads `RobloxPlayerBeta_m.dll`. The proxy exports `run` and forwards it to the loader.
- When the loader maps `Madium.dll`, the loader calls the notification callback before `Madium.dll`'s entry point runs. The callback checks the bytes and writes the three patches: skip the license gate (`0x4e09c4`), skip the wait loop (`0x4e0b3d`), skip the follow-up check (`0x4e0eed`).
- The proxy writes a line to `AutoPatch\guard.log` when it attaches and when it patches (or finds unexpected bytes). If the bytes do not match the 4.1.2 build, the proxy does nothing and logs `unexpected bytes`.
- The proxy layout is installed by the installer, by the Patcher and by the watcher (`AutoPatch\MadiumAutoPatch.exe`) while Madium is open.

## Files in this release

- `Installer-1.1.2-crack.exe`: fresh PC installer (official-look installer + patched Madium + AutoPatch files + proxy layout into the Roblox folder).
- `MadiumPatcher.exe` / `MadiumPatcherCLI.exe`: patch an existing Madium install and copy the AutoPatch files.
- `MadiumAutoPatch.exe`: watcher started by the patched Madium app.
- `madium_core.py` / `madium_autopatch.py`: patch logic and watcher source (auto-update files).
- `version.json`: manifest with the sha256 of every auto-update file.

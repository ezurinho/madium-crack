# Madium Patcher

One-click app that patches Madium for lifetime: license check bypass + "Lifetime" account text + "made by Ezur746" brand in the header + crack version text + the Crack panel (Diagnose, update check, changelog, logs, Roblox presets, crack presets, restore, uninstall) + real account names in the Clients panel. It also copies the AutoPatch files to `<install>\AutoPatch\`.

## Files
- `dist/MadiumPatcher.exe` — GUI app (light theme, no console).
- `dist/MadiumPatcherCLI.exe` — console version for scripts.
- `MadiumPatcher.py` — GUI + CLI source.
- `madium_core.py` — patch logic (pattern search, Patch A+B / A2+B2 / fallback C, Lifetime + brand + version text, crack UI, backup, swap, verify, rebuild from the original backup).
- `crack_ui.js` — source of the injected Crack panel (status + auto-patch heartbeat, Diagnose, updates, changelog, logs, Roblox presets, crack presets, Stats HUD, clip recorder).
- `embed_ui.py` + `jsmin.py` — minify `crack_ui.js` and embed it into `madium_core.py`.

## GUI usage
1. Double-click `MadiumPatcher.exe`.
2. It finds `%LOCALAPPDATA%\Madium\Bin\Madium.exe` and shows the state (Patched / Not patched + sha).
3. Click **Patch Madium**. It backs up the current exe to `backups\Madium-<sha12>.exe.orig`, applies the patch, swaps the file (rename trick if Madium is running), verifies and copies the AutoPatch files.
4. Restart Madium to see the change: the account shows **Lifetime**, the header shows **made by Ezur746**, and the license is valid forever. The patched Madium app starts the auto-patch by itself while it is open.

Buttons: **Verify** re-checks the file; **Browse...** picks another Madium.exe; **Install AutoPatch** copies the AutoPatch files; **Restore backup** puts the original Madium.exe back.

## CLI usage
```
MadiumPatcherCLI.exe --cli [--exe PATH] [--no-lifetime] [--autopatch] [--restore [PATH]] [--status] [--json]
```
- `--exe PATH` patch a specific Madium.exe (default: `%LOCALAPPDATA%\Madium\Bin\Madium.exe`).
- `--no-lifetime` apply only the license patch (skip the Lifetime text).
- `--autopatch` copy the AutoPatch files (also done after a normal patch).
- `--restore [PATH]` put the original Madium.exe back from a backup.
- `--status` show the exe state, AutoPatch files, watcher, crack version and Roblox patch state.
- `--json` machine-readable result.
- Exit code 0 = ok, 1 = failed.

## What it changes
- **License patch** (same as the autopatch): Patch A2 + B2 on 4.1.1 / 4.1.2 / 4.1.3, Patch A + B + fallback C on 4.1.0.
- **Lifetime text**: rewrites the embedded frontend asset (found by content; brotli recompressed in place, table length updated) so the status bar shows `Account | Lifetime` and the account popover header says `Lifetime`.
- **Brand text**: same asset, the header app name becomes `Madium · made by Ezur746`.
- **Version text**: the title bar and the status bar show `crack v1.36.0 · Madium 4.1.3` (the Madium version is read live from the release store).
- **Crack UI**: a **Crack** button in the status bar (with a dot when a newer crack version is out) and a **Crack** section in Settings open the panel: Crack / Madium / Roblox / Clients / Auto-patch / Update / Agent / Failed rows, **Diagnose**, **Run agent now**, **Check for update** (with **Update now** + **Open download page**), **Changelog**, **Logs**, **Auto-update** toggle, **Copy diagnostics**, **Restore original**, **Uninstall**, **Roblox presets** (Max FPS, Low ping, Low graphics, D3D11, All-in-one, Default), **Crack presets** (Full auto, Lite, Manual), **Auto-restart Madium**, **Stats HUD** and **Record clip** (15/30/60s, Stop, Clips folder). The **Auto-patch** row reads `Config\crack-watch.json` (written by the watcher) and shows `running · checked 3s ago`. The Clients panel shows the real Roblox avatar, display name, @username and account ID.
- **No task**: the patched Madium app starts `AutoPatch\MadiumAutoPatch.exe` while it is open; no scheduled task and no Run key.
- **Health check display**: the patched frontend wraps `invoke` so a Roblox folder with the proxy layout shows as `patched` in the Madium app.
- Patched sha256 values are in `../verify/expected.json`.

## Notes
- The autopatch (`..\autopatch\madium_autopatch.py`) keeps the license patch alive after Madium updates, installs the proxy layout into the Roblox folders, applies the Roblox presets and re-applies the Lifetime + brand text when the frontend asset is found. If an update changes the asset name, run the Patcher again.
- If a future Madium version changes the byte patterns, the Patcher reports the error and does not touch the file.

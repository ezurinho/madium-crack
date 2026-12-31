# Madium Patcher

One-click app that patches Madium for lifetime: license check bypass + "Lifetime" account text + "made by Ezur746" brand in the header + crack version text + the Crack panel (Repair, Diagnose, update check, changelog, restore, uninstall) + real account names in the Clients panel.

## Files
- `dist/MadiumPatcher.exe` — GUI app (light theme, no console).
- `dist/MadiumPatcherCLI.exe` — console version for scripts.
- `MadiumPatcher.py` — GUI + CLI source.
- `madium_core.py` — patch logic (pattern search, Patch A+B / fallback C, Lifetime + brand + version text, crack UI, backup, swap, verify, rebuild from the original backup).
- `crack_ui.js` — source of the injected Crack panel (status + auto-patch heartbeat, Diagnose, updates, changelog, logs, crack extras, Stats HUD, clip recorder).

## GUI usage
1. Double-click `MadiumPatcher.exe`.
2. It finds `C:\Users\Administrator\AppData\Local\Madium\Bin\Madium.exe` and shows the state (Patched / Not patched + sha).
3. Click **Patch Madium**. It backs up the current exe to `backups\Madium-<sha12>.exe.orig` (next to the exe), applies the patch, swaps the file (rename trick if Madium is running) and verifies.
4. Restart Madium to see the change: the account shows **Lifetime**, the header shows **made by Ezur746**, and the license is valid forever.

Buttons: **Verify** re-checks the file; **Browse...** picks another Madium.exe.

## CLI usage
```
MadiumPatcherCLI.exe --cli [--exe PATH] [--no-lifetime] [--json]
```
- `--exe PATH` patch a specific Madium.exe (default: `%LOCALAPPDATA%\Madium\Bin\Madium.exe`).
- `--no-lifetime` apply only the license patch (skip the Lifetime text).
- `--json` machine-readable result.
- Exit code 0 = ok, 1 = failed.

## What it changes
- **License patch** (same as the autopatch): Patch A forces the `LicenseStatus` struct to `{expires_at=None, reason=None, valid=1, has_token=1}`; Patch B turns the `je` into `jmp` so `check_license` never calls the auth server. Madium 4.1.1 uses Patch A2 (82 byte block) + Patch B2 (`cmp qword ptr [rbp+0x1b0], -1; je` -> `jmp`). Fallback Patch C via the `LicenseStatus` string xref if Patch A's bytes change.
- **Lifetime text**: rewrites the embedded frontend asset (found by content: the `/_app/immutable/...js` file with the account text; brotli recompressed in place, table length updated) so the status bar shows `Account | Lifetime`, the tooltip says `Lifetime` and the account popover header says `Lifetime` instead of `Account active` / `Active`.
- **Brand text**: same asset, the header app name becomes `Madium · made by Ezur746`.
- **Version text**: the title bar and the status bar show `crack v1.23.1 · Madium 4.1.2` (the Madium version is read live from the release store).
- **Crack UI**: a **Crack** button in the status bar (with a dot when a newer crack version is out) and a **Crack** section in Settings open the panel: Crack / Madium / Roblox / Clients / Auto-patch / Blocker rows, **Diagnose**, **Check for update** (with **Update now** + **Open download page**; falls back to the watcher heartbeat `latest` when the app cannot reach GitHub), **Changelog** (latest GitHub release notes), **Logs** (last lines of `autopatch.log` + **Open folder**), **Auto-update** toggle, **Restore original** and **Uninstall** (click again to confirm), and the crack extras: **Block Roblox updates**, **Auto-repair Roblox**, **Auto-restart Madium**, **Stats HUD** (clients, per-client memory/CPU/uptime, FPS min, Ping max, GPU time, shown only while the telemetry is fresh) and **Record clip** (15/30/60s, Stop, Clips folder). The **Auto-patch** row reads `Config\crack-watch.json` (written by the watcher every loop) and shows `running · checked 3s ago` or `not running · last check 5m ago`. The panel no longer duplicates Madium's own Settings (themes, Discord RPC, close to tray, always on top, auto-execute, auto-trim, auto rejoin, script auto-execute, Launch Roblox, settings export/import, manual repair). The Clients panel shows the real Roblox avatar, display name, @username and account ID.
- Original 4.1.2 exe sha256 `38371c78216e75663becd53fbd2abaf7f61513dd0a163cee71cb4263ac1fa0c0` -> patched `83dfc5c617aa2c74206a409f39a10689c368a4a51d3eadda92d840aeb97281c0` (asset 148,794 of the 152,751 byte slot).
- Original 4.1.1 exe sha256 `580eb0504001e9f3a4b918c76793653c30077ef52376ffec637289e59e70e538` -> patched `374033525db5e3de1ec44f6fd5932b5cdc2858913d4df10cce0c8a74bc5e74a2` (asset 147,511 of the 151,398 byte slot).
- Original 4.1.0 exe sha256 `c2d79e2ad73267bb833e8b4ae93bfc45f397208a0d6c6099b1b3153af469f003` -> patched `8bcad212fded404fc37d5df3912afd902bbdd8aca5cef5f46c5abe23baec35d0` (asset 133,693 of the 135,367 byte slot).
- Tested: fresh 4.1.2 / 4.1.1 / 4.1.0 originals -> patched (license + Lifetime + brand + version + crack UI); already patched -> "Already patched. Nothing to do."; old patched exes rebuild from the original backup to the current version; the Madium version text and the JS fallback version are normalized, so an old patched exe still rebuilds after a Madium version bump.

## Notes
- The autopatch (`..\madium_autopatch.py`, task `MadiumAutoPatch`) keeps the license patch alive after Madium updates and also re-applies the Lifetime + brand text when the frontend asset is found. If an update changes the asset name, run the Patcher again.
- If a future Madium version changes the byte patterns, the Patcher reports the error and does not touch the file.

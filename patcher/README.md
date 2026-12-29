# Madium Patcher

One-click app that patches Madium for lifetime: license check bypass + "Lifetime" account text + "made by Ezur746" brand in the header + crack version text + the Crack panel (Repair, Diagnose, update check, changelog, restore, uninstall) + real account names in the Clients panel.

## Files
- `dist/MadiumPatcher.exe` — GUI app (light theme, no console).
- `dist/MadiumPatcherCLI.exe` — console version for scripts.
- `MadiumPatcher.py` — GUI + CLI source.
- `madium_core.py` — patch logic (pattern search, Patch A+B / fallback C, Lifetime + brand + version text, crack UI, backup, swap, verify, rebuild from the original backup).
- `crack_ui.js` — source of the injected Crack panel (Repair, Diagnose, updates, Stats HUD, crash recovery, favorite game, extras toggles, script scheduler).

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
- **Version text**: the title bar and the status bar show `crack v1.16.1 · Madium 4.1.1` (the Madium version is read live from the release store).
- **Crack UI**: a **Crack** button in the status bar (Check for update has an **Update now** button that asks the watcher to update right away and shows the new version in the panel; Repair stops when the installed Madium app is older than the crack; Launch Roblox says which build is missing) and a **Crack** section in Settings open the panel (Repair now, Diagnose, Check for update, Changelog, Auto-update toggle, Restore original, Uninstall, Stats HUD, Crash recovery, Discord RPC, Close to tray, Always on top, Auto-execute, Favorite game + Join favorite + Auto-join, Script scheduler, Block Roblox updates, extra themes (10: Neon, Sunset, Ice, Matrix, Gold, Rose, Mint, Violet, Ocean, Ember), Export/Import setup, Record clip with 15/30/60s + Stop + Clips folder, Logs button, changelog loaded from the latest GitHub release, Stats HUD FPS min/Ping max/GPU shown only while the telemetry is fresh, Repair only patches the supported Roblox build and stops when Madium is newer than the crack, Diagnose and Uninstall read fresh health, Launch Roblox button, script scheduler minute counts only with an attached client, auto-download of the missing Roblox build, Auto-repair Roblox, Auto-trim Roblox and Auto-restart Madium toggles). The Clients panel shows the real Roblox avatar, display name, @username and account ID.
- Original 4.1.1 exe sha256 `580eb0504001e9f3a4b918c76793653c30077ef52376ffec637289e59e70e538` -> patched `782dc21ae832511abfd386250c41db77b3594d13edce50d118990af62c2b3d9a` (asset 148,397 of the 151,398 byte slot).
- Original 4.1.0 exe sha256 `c2d79e2ad73267bb833e8b4ae93bfc45f397208a0d6c6099b1b3153af469f003` -> patched `611ba66101f64f3f4834eaa6243da8a293701539e5da0e6b15d18f641f30215c` (asset 134,571 of the 135,367 byte slot).
- Tested: fresh 4.1.1 and 4.1.0 originals -> patched (license + Lifetime + brand + version + crack UI); already patched -> "Already patched. Nothing to do."; v1.4.0 / v1.9.0 -> v1.14.0 rebuilds from the original backup; the Madium version text and the JS fallback version are normalized, so an old patched exe still rebuilds after a Madium version bump.

## Notes
- The autopatch (`..\madium_autopatch.py`, task `MadiumAutoPatch`) keeps the license patch alive after Madium updates and also re-applies the Lifetime + brand text when the frontend asset is found. If an update changes the asset name, run the Patcher again.
- If a future Madium version changes the byte patterns, the Patcher reports the error and does not touch the file.

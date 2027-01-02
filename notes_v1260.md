# Madium Crack v1.26.0

Lifetime patch for Madium 4.1.2 (and 4.1.1 / 4.1.0) on Windows. Made by Ezur746.

## What is new in v1.26.0

- **Max FPS and All-in-one now unlock the real FPS cap**: they set `FramerateCap` to `9999` in `GlobalBasicSettings_13.xml`. Before the first write the file is copied to `GlobalBasicSettings_13.xml.crack-orig`; only that one number changes. **Default** puts the original back, and switching to a preset without the FPS cap (Low ping, Low graphics, D3D11) restores it too.
- **The watcher keeps the cap**: if Roblox resets `FramerateCap`, the watcher writes `9999` again on its next tick.
- **Stronger Low graphics and All-in-one presets** (all flags on the Roblox allowlist): `DFIntTextureQualityOverride` 0, `DFIntDebugFRMQualityLevelOverride` 1, `DFIntCSGLevelOfDetailSwitchingDistance` (+L12/L23/L34) 0, `FIntFRMMaxGrassDistance` 0, `FIntFRMMinGrassDistance` 0, `FIntDebugForceMSAASamples` 1, `FFlagDebugSkyGray` true, `FFlagDebugGraphicsPreferD3D11` true, `DFFlagDisableDPIScale` true.
- **Safe when the cap file is missing**: if `GlobalBasicSettings_13.xml` does not exist, cannot be written or has no `FramerateCap` line, the presets still apply the flags and nothing breaks.
- **Fix: `--once` now patches the Roblox folder too** (it runs the same Roblox watch pass as the normal loop).
- **Docs**: README explains the FPS cap file, the allowlist (unchanged as of Jan 2026) and the new values.

## Kept from v1.25.0

- **License patch (proxy DLL)**: `RobloxPlayerBeta.dll` in the Roblox folder is a 5.6 KB proxy that loads the real loader (`RobloxPlayerBeta_m.dll`) and patches `Madium.dll` when the loader maps it. No debugger, no guard process, no task.
- **Lifetime text** and **made by Ezur746** in the Madium app.
- **Auto-patch inside Madium**: the patched Madium app starts `AutoPatch\MadiumAutoPatch.exe` by itself while it is open; the watcher exits about 20 seconds after Madium closes.
- **Instant self-update**: check GitHub every 20 s, retry failed files every 15 s, re-patch `Madium.exe`, restart the watcher and restart Madium automatically.
- **Roblox presets** (Max FPS, Low ping, Low graphics, D3D11, All-in-one, Default) for any Roblox install and **Crack presets** (Full auto, Lite, Manual).
- **No update block, no repair**: the old hosts block is cleaned once and the repair tool is gone.

## Files

- `Installer-1.1.2-crack.exe`: fresh PC installer (official-look wrapper).
- `MadiumPatcher.exe`: patcher for an existing install.
- `MadiumAutoPatch.exe`: hidden watcher, self-update, proxy install and presets.
- `madium_core.py`, `madium_autopatch.py`, `version.json`.

## Notes

- Roblox only honors the flags on its official allowlist (Sep 29, 2025; unchanged as of Jan 2026). All flags in Low graphics and All-in-one are on it. `DFIntTaskSchedulerTargetFps` is not on the allowlist and is ignored, so the real unlock is `FramerateCap` 9999 in `GlobalBasicSettings_13.xml`; Roblox staff said on Jan 2, 2026 that they do not ban for editing that file, but they may limit it later.
- The ping flags are classic flags; Roblox ignores the ones outside the list and nothing breaks.
- Still 4.1.2: license Patch A2 + B2, Lifetime, made by Ezur746, `crack v1.26.0 · Madium 4.1.2`, 4.1.0 / 4.1.1 / 4.1.2 supported.

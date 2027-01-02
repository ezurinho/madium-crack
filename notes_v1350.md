# Madium Crack v1.35.0

Lifetime patch for Madium 4.1.2 (and 4.1.1 / 4.1.0) on Windows. Made by Ezur746.

## What is new in v1.35.0

- **4 new offsets (129 lines)**: TouchedSignal / LocalTouchedSignal slot-node cleanups (0x59, 0x5a) and FuncSlot / WaitScriptSlot Variant ops tables (0x5b, 0x5c), plus gethui Folder creator, Player idle monitor hook, signal bridge, class registry globals, ContentId converter, event node cleanup and renderer hooks.
- **New proxy DLL (6.6 KB)**: `RobloxPlayerBeta.dll` in the Roblox folder now fills Madium's Roblox offsets before `Madium.dll` starts. When the loader maps `Madium.dll`, the proxy reads `AutoPatch\offsets_local.txt` and writes `[Madium.dll + global] = base(RobloxPlayerBeta.exe) + RVA` for each line (8 bytes each), then writes the three license patches as before.
- **Local offsets table (129 lines)**: the 7 fixed globals, the 10 init hooks (0x00, 0x01, 0x06, 0x07, 0x64, 0x65, 0x66, 0x7b, 0x7c, 0x82), key 0x27, NameManager / class / property lookups, Luau VM globals and tags, userdata tags, thread/TLS, ClickDetector events, slot vtables, OperatorDelete, Mutex lock/unlock, FFlags, TaskScheduler, Reflection type getters, WeakObjectRef helpers, lua_State getter, KTable, FireTouchInterest, KeyCode table, RbxTransport stream/channel, network hooks, Task::spawn, Reflection Variant family, RakNet packet helpers, renderer present/resize hooks, signal bridge, class registry globals and ContentId converter.
- **Autopatch writes `AutoPatch\offsets_local.txt`**: the file is built into the release (same as the proxy). The watcher writes it when it starts, on every Roblox check and when it patches a Roblox folder. No extra download.
- **Automatic upgrade**: existing installs self-update to v1.35.0, the watcher restarts, sees the new proxy and re-patches the Roblox folder (new proxy + offsets file) with no manual step.
- **Still 4.1.2**: `Madium.dll`, the real loader (`RobloxPlayerBeta_m.dll`) and `cache.bin` come from the Madium manifest and did not change.

## Kept from v1.28.0

- **Max FPS and All-in-one** set `FramerateCap` to `9999` in `GlobalBasicSettings_13.xml` (backup `GlobalBasicSettings_13.xml.crack-orig`); **Default** restores it; the watcher re-applies it if Roblox resets it.
- **Roblox presets** (Max FPS, Low ping, Low graphics, D3D11, All-in-one, Default) for any Roblox install and **Crack presets** (Full auto, Lite, Manual).
- **License patch (proxy DLL)**: no debugger, no guard process, no task.
- **Lifetime text** and **made by Ezur746** in the Madium app.
- **Auto-patch inside Madium**: the patched Madium app starts `AutoPatch\MadiumAutoPatch.exe` by itself while it is open; the watcher exits about 20 seconds after Madium closes.
- **Instant self-update**: check GitHub every 20 s, retry failed files every 15 s, re-patch `Madium.exe`, restart the watcher and restart Madium automatically.
- **No update block, no repair**: the old hosts block is cleaned once and the repair tool is gone.

## Files

- `Installer-1.1.2-crack.exe`: fresh PC installer (official-look wrapper).
- `MadiumPatcher.exe`: patcher for an existing install.
- `MadiumAutoPatch.exe`: hidden watcher, self-update, proxy install, offsets file and presets.
- `madium_core.py`, `madium_autopatch.py`, `version.json`.

## Notes

- `offsets_local.txt` has 129 active lines. Some non-hook keys are still open.
- The proxy still logs to `AutoPatch\guard.log`; the new lines are `offsets: written=N bad=M` or `offsets: file not found`.
- Still 4.1.2: license Patch A2 + B2, Lifetime, made by Ezur746, `crack v1.35.0 · Madium 4.1.2`, 4.1.0 / 4.1.1 / 4.1.2 supported.

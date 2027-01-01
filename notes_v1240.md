# Madium Crack v1.24.0

## What is new in v1.24.0

- **Fix: the client now connects without a valid license.** Madium.dll has a license gate that stopped the attach when the session token was missing or expired: the UI stayed on `Client: 1 connecting` and the module never talked to the app. The watcher now patches that gate in memory while Roblox loads the module. It attaches to `RobloxPlayerBeta.exe` as a debugger, waits for the `Madium.dll` load event, writes three small patches, and detaches right away. The file on disk is never touched, so Roblox's file check keeps passing and the official Madium.dll stays in place.
- **The panel works again**: the status bar shows `Client: 1 of 1 connected`, the app pushes settings to the client and runs scripts in the game.
- **Still 4.1.2**: license Patch A2 + B2, Lifetime, made by Ezur746, `crack v1.24.0 · Madium 4.1.2`, 4.1.0 / 4.1.1 / 4.1.2 supported.

## How the guard works

- `madium_autopatch.py` starts a small guard thread (`_roblox_guard_start`). It looks for `RobloxPlayerBeta.exe` every 30 ms.
- When a new Roblox process shows up, the guard calls `DebugActiveProcess` and reads debug events until the `Madium.dll` load event arrives. At that point the process is paused, so the module start thread has not run yet.
- The guard writes the patches into the module memory: skip the license gate (`0x4e09c4`), skip the wait loop that needs the license data (`0x4e0b3d`), skip the follow-up check (`0x4e0eed`). Then it calls `DebugActiveProcessStop` and closes the handles.
- `DebugSetProcessKillOnExit(False)` is set, so Roblox keeps running if the watcher closes.
- If the module bytes do not match the 4.1.2 build, the guard does nothing and logs `roblox guard: unexpected bytes`.

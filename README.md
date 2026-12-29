# Madium Crack Releases

Downloads for the Madium lifetime crack (made by Ezur746).

## Download

- **Installer (fresh PC)**: [Installer-1.1.2-crack.exe](https://github.com/ezurinho/madium-crack-releases/releases/latest/download/Installer-1.1.2-crack.exe)
- **Patcher (existing install)**: [MadiumPatcher.exe](https://github.com/ezurinho/madium-crack-releases/releases/latest/download/MadiumPatcher.exe)
- **One click fix (client stays connecting)**: [Arreglar-Madium.exe](https://github.com/ezurinho/madium-crack-releases/releases/latest/download/Arreglar-Madium.exe)

## How to use (fresh PC)

1. Close Roblox.
2. Run `Installer-1.1.2-crack.exe` and click Yes on the Windows prompt.
3. Click **Install Madium** in the official installer window. Wait until it finishes.
4. Open Madium. The account shows **Lifetime**, the header shows **Madium · made by Ezur746 · crack v1.13.0**, and the title bar + status bar show **crack v1.13.0 · Madium 4.1.0**.
5. Click **Launch Roblox** inside Madium (or press `Ctrl+Shift+R`).
6. Join a game. The client turns green **Attached**.

Do not open Roblox from the desktop shortcut or the website. The patched build only attaches when Madium starts it.

## What is new in v1.13.0

- **Launch Roblox button** in the Crack panel: starts Roblox from the patched build that matches Madium, so the client attaches right away.
- **Madium 4.1.1 guard**: Madium released app 4.1.1 with a new Roblox build (0.751.0.40504). This crack is for Madium 4.1.0, so the watcher now pauses the Roblox watch and keeps the old patched app + old Roblox build working. It no longer flags the supported build as missing or tries to patch Roblox for an app it does not support.
- **Repair now**: if Madium is newer than the crack, Repair stops with a clear message instead of downloading or patching Roblox. It only uses the Roblox folder that matches Madium (`FileVersion`).
- **Fix: Script scheduler** no longer uses up the minute when no client is attached yet; it still runs when the client connects late.
- **Fix: Uninstall** reads fresh install health before it runs.
- **Fix: Import setup** says "No setup file found. Press Export setup first." when there is no file yet.
- **Fix: Record clip** says "The clip was empty. Try again." instead of saving an empty clip.
- **Fix: Changelog** builds the GitHub API link from the repo link, so it keeps working if the repo moves.
- **Arreglar-Madium**: clears the missing build flag after a good patch. Auto-update now also refreshes `Arreglar-Madium.exe` when a new crack version is out.

## What was new in v1.12.0

- **Fix: Repair now only patches the Roblox build that matches Madium.** When Roblox updated to a newer build and the supported folder was gone, Repair used to patch the newer folder. Now it downloads and installs the supported build first, then patches that one.
- **Fix: Diagnose reads fresh data.** It no longer reuses the Madium release and install health from when the panel was opened.
- **Stats HUD**: FPS and Ping are shown only while the Roblox telemetry is fresh (3 minutes). The watcher writes the telemetry line timestamp as `tel_ts` in `Config\crack-stats.json`, so values from a closed session are hidden.
- **Arreglar-Madium**: the test mode now writes its log inside the test folder, not in your real AutoPatch log.

## What was new in v1.11.0

- **Changelog** now loads the notes of the latest GitHub release, so it is always current (and it says so if GitHub is not reachable).
- **Logs button** in the Crack panel: opens the AutoPatch folder (the watcher log) next to the Clips folder button.
- **Fix: Stats HUD no longer goes stale** when Roblox writes a lot of log spam after the last telemetry line. The watcher scans the Roblox log backwards in 1 MB chunks (up to 16 MB) and then only reads the new bytes, so FPS, Ping and GPU stay on even with a 13 MB log.
- Smaller crack script: the changelog text moved out of the patched file, so the patch still fits the original slot.

## What was new in v1.10.0

- **Auto-trim Roblox**: new toggle in Extras (off by default). When Roblox memory goes over 3 GB, the crack trims Roblox memory by itself (at most once every 10 minutes).
- **Two new themes**: **Ocean** and **Ember** (now 10 themes).
- **Fix: Diagnose** no longer says an older crack version is available. Now it only flags a newer version.
- **Fix: the hosts block pause is time limited** (10 minutes), so a crash during Repair cannot leave the Roblox update block off.
- **Stats HUD**: the header shows the crack version.
- **Export/Import setup** now also keeps the clip length and the Auto-repair toggle.

## What was new in v1.9.0

- **Auto-repair Roblox**: toggle in Extras (on by default). When the supported Roblox build is missing, the crack repairs it by itself: download, install, patch and launch (at most once every 30 minutes).
- **Repair now pauses the Roblox update block** while it downloads the missing build, then turns the block back on. Before this, the hosts block could stop the download.
- **Two new themes**: **Mint** and **Violet** (now 8 themes).
- **Clip recorder**: click **Stop** to save the clip early.
- **Stats HUD**: now shows the lowest FPS, the highest ping and the GPU time next to FPS and Ping.
- The UI script is minified, so the patch fits the original slot with room to spare.

## What was new in v1.8.0

- **Stats HUD: FPS and Ping**: the floating HUD shows the live FPS and Ping of the running Roblox client (the watcher reads Roblox's own log telemetry into `Config\crack-stats.json`).
- **Two new themes**: **Gold** and **Rose**.
- **Clip recorder**: pick 15, 30 or 60 seconds; a **Clips folder** button opens `Config\clips`.
- **Repair now**: if the supported Roblox build is missing, it downloads and installs it again, then patches and launches Roblox.
- **Missing build flag**: the Crack panel shows `missing <version>` when the supported Roblox build is gone, and clears it when it is back.

## What was new in v1.7.0

- **Roblox update blocker**: the watcher keeps the `roblox-player` handler on the patched build within seconds, adds `setup.rbxcdn.com` / `setup-aws.rbxcdn.com` to the hosts file (toggle **Block Roblox updates**) and flags new Roblox builds.
- **Extra themes**: Neon, Sunset, Ice and Matrix.
- **Portable setup**: **Export setup** / **Import setup** saves the crack settings and accounts to `Config\crack-setup.json`.
- **Clip recorder**: records the screen to `Config\clips\clip-<date>.webm`.

## What was new in v1.6.0

- **Stats HUD**: floating panel with clients, memory, CPU and uptime, plus **Trim Roblox**.
- **Crash recovery**: relaunches Roblox when the client closes by itself.
- **Favorite game**: save a place ID or URL and use **Join favorite** (or **Auto-join** after Repair).
- **Extras toggles**: Discord RPC, close to tray, always on top and auto-execute.
- **Script scheduler**: run Luau code on the attached clients at a set time or with **Run now**.

## What was new in v1.5.0

- **Crack panel**: click **Crack** in the status bar (or open **Settings → Crack**). It shows the crack version, the Madium version, the Roblox build and the connected clients.
- **Repair now**, **Diagnose**, **Check for update**, **Auto-update toggle**, **Changelog**, **Restore original** and **Uninstall**.
- **Clients panel**: shows the real Roblox avatar, the display name, the @username and the account ID of the connected client.
- **Roblox watcher**: when Roblox installs a new build, the watcher patches it and points the `roblox-player` handler to the patched build.
- **Arreglar-Madium.exe**: one click fix for a PC where the client stays on "connecting". It closes Roblox and Madium, re-applies the Madium files to the Roblox build, fixes the handler, the settings and the Defender exclusions, and opens Madium again.

## If the client stays yellow "connecting"

- Open Madium, click **Crack** in the status bar, then **Repair now**.
- Or close Madium and run `Arreglar-Madium.exe` (one click, it does everything and opens Madium again).

## Auto-update

The crack updates itself. `MadiumAutoPatch` checks `version.json` every 6 hours and downloads the new files from the latest release. You do not need to download again.

`version.json` lists the latest version and the sha256 of each file.

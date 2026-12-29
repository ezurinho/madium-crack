# Arreglar-Madium

One click fix for a PC where Madium shows the client as **connecting** (yellow).

## What it does

1. Closes Roblox (`RobloxPlayerBeta.exe`, `RobloxCrashHandler.exe`) and Madium. It retries `taskkill` up to 4 times and checks with `tasklist` that they are really closed; if one refuses it says `Could not close <app>. Close it in Task Manager and run this again.`
2. Checks `Madium.exe`: patches it again if needed (license + Lifetime + brand + version + Crack panel). If Madium is missing, downloads the official `Madium.exe` and installs it patched.
3. Re-installs the Madium files into the supported Roblox build (`Madium.dll`, `RobloxPlayerBeta.dll`, `cache.bin`, `Madium.version`, `Madium.cache-added`, keeps `RobloxPlayerBeta_old.dll`).
4. Points the `roblox-player` handler to the patched `RobloxPlayerBeta.exe`, sets `roblox.install_path` and `roblox.auto_execute` in Madium's settings, and adds the Defender exclusions.
5. If the supported Roblox build is not installed, downloads the Roblox installer for that build and runs it.
6. Removes old Roblox versions: deletes `version-*` folders older than the supported build (keeps the supported folder and any newer one; skipped while Roblox is open) and logs `Removed N old Roblox version(s), freed X MB.`
7. Opens Madium again. Child processes get a clean environment (`_child_env`), so the PyInstaller temp folder is never locked by a child.

## Build

```
python -m PyInstaller --noconfirm --onefile --windowed --uac-admin --name Arreglar-Madium ^
  --paths ..\patcher --paths ..\official ^
  --add-data ..\..\original_installer\dist_ap\MadiumAutoPatch.exe;. ^
  --add-data ..\..\madium_autopatch.py;. ^
  --add-data ..\patcher\madium_core.py;. ^
  madium_fix.py
```

## Test mode

```
Arreglar-Madium.exe --fix-test --dir <sandbox> --result-out result.json
```

Runs the whole flow against a sandbox folder (no task, no handler, no settings changes).

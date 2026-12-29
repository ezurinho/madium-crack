# Arreglar-Madium

One click fix for a PC where Madium shows the client as **connecting** (yellow).

## What it does

1. Closes Roblox (`RobloxPlayerBeta.exe`, `RobloxCrashHandler.exe`) and Madium.
2. Checks `Madium.exe`: patches it again if needed (license + Lifetime + brand + version + Crack panel). If Madium is missing, downloads the official `Madium.exe` and installs it patched.
3. Re-installs the Madium files into the supported Roblox build (`Madium.dll`, `RobloxPlayerBeta.dll`, `cache.bin`, `Madium.version`, `Madium.cache-added`, keeps `RobloxPlayerBeta_old.dll`).
4. Points the `roblox-player` handler to the patched `RobloxPlayerBeta.exe`, sets `roblox.install_path` and `roblox.auto_execute` in Madium's settings, and adds the Defender exclusions.
5. If the supported Roblox build is not installed, downloads the Roblox installer for that build and runs it.
6. Opens Madium again.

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

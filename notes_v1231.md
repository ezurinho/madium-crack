Madium Crack v1.23.1

- Fix: the Crack Agent no longer gives up on Temp folders (mei_leftovers) when a _MEI temp folder belongs to a running app. Before, a running MadiumAutoPatch / PotassiumAutoPatch kept its own _MEI folder locked (libcrypto-3.dll loaded), rmtree failed with PermissionError, and the agent marked the case manual for 6 hours.
- New: _mei_in_use(p) now checks the folder by renaming it to <name>.locktest and back (OSError / PermissionError means in use) and probes each file with write access and no sharing: a mapped DLL or an open file returns "sharing violation" and counts as in use. It never raises.
- New: _agent_fix_mei(obs) skips folders that are in use instead of counting them as failures. It reports "removed N leftover temp folder(s), M in use (skipped)" and only fails when a folder from the observation is still there and not in use. The log shows the result.
- _agent_mei() still only lists _MEI folders older than 1 hour, never the own _MEIPASS folder, and now skips the in-use ones with the fixed check.
- Version: crack v1.23.1 · Madium 4.1.2 (Madium 4.1.2 is unchanged).

Files:
- Installer-1.1.2-crack.exe (fresh PC)
- MadiumPatcher.exe (existing install)
- MadiumAutoPatch.exe (auto-update watcher + Crack Agent)
- madium_core.py, madium_autopatch.py (sources)
- Arreglar-Madium.exe (fallback one click fix)

Status: built and tested; see V1231_STATUS.md.

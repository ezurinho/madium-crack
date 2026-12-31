Madium Crack v1.23.2

- Fix: the Update row no longer shows an old update error after a newer release is out. `updateState(w)` in the panel treats a failed update as ok when the latest manifest is newer than the failed try and not newer than the running version. The watcher also clears a stale update error on a good manifest check and in the heartbeat, but keeps a failed update to a newer version visible.
- New: the Crack panel has an **Update** row (`ok · latest vX` or `failed: ...`). **Copy diagnostics** now adds `· latest ... · checked X ago`. **Diagnose** also checks the Auto-patch task, the Update check and the Agent status (not running, stale, no report).
- Safer self-update: sha256 values are validated before use (64 hex chars, uppercase normalized), the file size is checked when the manifest gives one, the new file is hashed again after writing, and a bad sha is rejected without touching the old file.
- New: `_cleanup_update_leftovers()` removes old `.old` / `.new` update files on `--once` and in the main loop, so a failed swap does not leave junk behind.
- Better task check: `_agent_task_info` reads the task XML first and merges the CSV state, retries once, handles paths with spaces or quotes, and accepts VBS (`wscript.exe`) and `pythonw.exe madium_autopatch` tasks. State changes are logged once. `agent_tick` and `_agent_fix_task` use the same validation.
- Verify tool: `madium_verify.py` reads `verify/expected.json` for the expected patched exe sha256 (fallback to the 4.1.2 sha), decodes PowerShell and MCP output as UTF-8 with replacement, and reports `expected_sha256` in the result.
- Installer repair: `MadiumOfficialSetup.py` has `--repair` and `--repair-test`. `repair_autopatch` fills missing AutoPatch files, checks the task and the heartbeat, and restarts the watcher when needed. A fresh install now runs it too. `MadiumPatcher.py` also fills only the missing AutoPatch files when a newer install is present.
- Build tool: `tools/build_release.py` builds the release from a repo checkout in one command (embed, patch, autopatch, wrapper, patcher, patchercli, fix, hashes) and aborts if RocketLeague.exe is running.
- Version: crack v1.23.2 · Madium 4.1.2 (Madium 4.1.2 is unchanged).

Files:
- Installer-1.1.2-crack.exe (fresh PC)
- MadiumPatcher.exe (existing install)
- MadiumAutoPatch.exe (auto-update watcher + Crack Agent)
- madium_core.py, madium_autopatch.py (sources)
- Arreglar-Madium.exe (fallback one click fix)

Status: built and tested; see V1232_STATUS.md.

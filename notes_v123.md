Madium Crack v1.23.0

- New: self-update only commits a complete update. If one file fails (sha mismatch, 404, network drop), the version is not saved, the bad file stays pending and retries every 2 min (2 retries), and the panel shows "Update failed: <file> (<why>)". A broken manifest no longer blocks checks for an hour. "Update now" / Repair files re-checks the same version and re-downloads broken files. Failed file swaps keep the old file.
- New: Uninstall and Restore original now remove the HKCU Run key, remove Config\crack-watch.json, clear the pause flag, and put the original roblox-player command back.
- New: plain-word failures. Failed patches write Config\crack-failed.json (sha, build, reason, ts). The panel has a Failed row, Diagnose says "Last patch failed: ...", the Agent row falls back to "patch failed: ...", and the message is "Madium 4.2.0 is not supported yet (this crack is for 4.1.2). Press Check for update." Update now shows "Update failed: ..." or "Update done: files for vX are ready."
- New: corrupt backup safety. verify() returns pe_valid and app_build; backups are written to .new + replace; truncated/broken backups are never restored (rebuild_from_original, restore_original, MadiumPatcher, Agent).
- New: app_build uses a known asset fingerprint table (4.1.2 / 4.1.1 / 4.1.0) and the fallback version regex; unknown builds return "" and stop Roblox changes ("unknown Madium app version" message, Roblox watch paused, installer does not touch Roblox).
- New: MadiumPatcher keeps newer installed crack files, downloads missing AutoPatch files from the release manifest, and its build bundles madium_autopatch.py, madium_core.py and MadiumAutoPatch.exe.
- New: Crack Agent: a pending attach fix is cancelled (not marked failed) when the panel is stale or the client closed; a fix with no record in the current context uses its overall record; a newer crack_version.json is kept; needs_admin results (hosts file) are not counted as fix failures and retry after 30 min with a "run Arreglar-Madium.exe as admin" hint; exe_orig_missing only runs when a clean original exists; cleans leftover Madium.exe.new/.old files; re-downloads missing AutoPatch files with a forced self-update; the backup prune keeps the ready patch from anticipate.json; report-only patch_failed case.
- New: panel UX: live settings (checkboxes, Blocker row, clip seconds, pause label) update as soon as settings change; "Pause 1 h" button (crack.block_pause); "Copy diagnostics" button (versions, exe sha256, update state, last 8 log lines); Failed row.
- New: build safety: find_patch_b2 requires a unique match, embed_ui.py checks the asset fits every slot before building, setup ORIGINAL_SHAS includes 4.1.2, settings are saved under the real install folder, Defender exclusion is added after install and in fallback install.

Files:
- Installer-1.1.2-crack.exe (fresh PC)
- MadiumPatcher.exe (existing install)
- MadiumAutoPatch.exe (auto-update watcher + Crack Agent)
- madium_core.py, madium_autopatch.py (sources)
- Arreglar-Madium.exe (fallback one click fix)

Status: code complete, BUILD PENDING (RocketLeague.exe was running; see V123_STATUS.md).

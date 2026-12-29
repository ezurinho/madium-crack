/*__MADIUM_CRACK_UI__*/
(function () {
  if (window.__madiumCrack) return;
  var VERSION = "__VERSION__";
  var REPO = "https://github.com/ezurinho/madium-crack";
  var MANIFEST = REPO + "/releases/latest/download/version.json";
  var FA = __FA__, PT = __PT__, SET = __SET__, SECTIONS = __SECTIONS__;
  var inv = function (c, a) { return window.__TAURI_INTERNALS__.invoke(c, a || {}); };
  var sleep = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  var S = { accounts: [], launched: {}, rejoin: null, release: null, health: null, instances: [], latest: null, busy: false, schedStamp: "" };
  var settings = {};
  var HUD = { el: null, timer: 0, data: [], mem: null, stats: null };
  var CR = { attached: {}, last: 0, times: [], userClosed: 0 };
  var REC = null;
  var AT = { last: 0 };

  function cmp(a, b) {
    var x = String(a).split("."), y = String(b).split("."), i, d;
    for (i = 0; i < Math.max(x.length, y.length); i++) {
      d = (parseInt(x[i], 10) || 0) - (parseInt(y[i], 10) || 0);
      if (d) return d;
    }
    return 0;
  }

  var RUN = null;
  var launchedAt = 0;
  function launchedMap() {
    var now = Date.now();
    if (now - launchedAt > 1000) {
      launchedAt = now;
      try { S.launched = JSON.parse(localStorage.getItem("accounts.launched_pids") || "{}") || {}; } catch (e) { S.launched = {}; }
    }
    return S.launched || {};
  }

  function accountFor(inst) {
    var accs = S.accounts || [], i, j, id, lm = launchedMap();
    if (!accs.length) return null;
    if (inst.user_id) for (i = 0; i < accs.length; i++) if (accs[i].userId === inst.user_id) return accs[i];
    for (id in lm) if (lm[id] === inst.pid) for (i = 0; i < accs.length; i++) if (accs[i].id === id) return accs[i];
    var ss = (S.rejoin && S.rejoin.sessions) || [];
    for (i = 0; i < ss.length; i++) if (ss[i].pid === inst.pid) for (j = 0; j < accs.length; j++) if (accs[j].id === ss[i].accountId) return accs[j];
    if (accs.length === 1) return accs[0];
    return null;
  }

  if (FA) {
    FA.title = function (s) {
      var a = accountFor(s);
      if (a) return a.displayName || a.username || ("PID #" + s.pid);
      if (s.in_game && s.username) return s.username;
      return "PID #" + s.pid;
    };
    FA.subtitle = function (s) {
      var a = accountFor(s);
      if (a && a.username) return "@" + a.username + (a.userId ? " \u00b7 ID " + a.userId : "");
      return s.in_game ? "In game" : "Home screen";
    };
    FA.avatar = function (s) {
      var a = accountFor(s);
      if (a && a.avatarUrl) return a.avatarUrl;
      if (s.in_game && s.avatar_url) return s.avatar_url;
      return "";
    };
    FA.known_user = function (s) {
      var a = accountFor(s);
      if (a) return { username: a.username || null, user_id: a.userId || null, avatar_url: a.avatarUrl || null };
      if (s.in_game) return { username: s.username == null ? null : s.username, user_id: s.user_id == null ? null : s.user_id, avatar_url: s.avatar_url == null ? null : s.avatar_url };
      return { username: null, user_id: null, avatar_url: null };
    };
    var _kill = FA.kill, _killAll = FA.kill_all;
    if (_kill) FA.kill = function () { CR.userClosed = Date.now(); return _kill.apply(FA, arguments); };
    if (_killAll) FA.kill_all = function () { CR.userClosed = Date.now(); return _killAll.apply(FA, arguments); };
  }

  var refreshed = {};
  async function loadAccounts() {
    try { S.accounts = (await inv("list_roblox_accounts")) || []; } catch (e) { S.accounts = []; }
    try { S.rejoin = await inv("get_rejoin_state"); } catch (e) {}
    for (var i = 0; i < S.accounts.length; i++) {
      var a = S.accounts[i];
      if (a && a.id && !a.avatarUrl && !refreshed[a.id]) {
        refreshed[a.id] = true;
        try { var r = await inv("refresh_roblox_account", { accountId: a.id }); if (r && r.id) S.accounts[i] = r; } catch (e) {}
      }
    }
    launchedAt = 0;
    if (FA && FA.refresh) { try { await FA.refresh(); } catch (e) {} }
  }

  var CSS = [
    "#mc-fab{position:fixed;right:14px;bottom:44px;z-index:2147482000;display:inline-flex;align-items:center;height:26px;padding:0 10px;border-radius:999px;border:1px solid var(--color-border);background:var(--color-bg-elevated);color:var(--color-text-secondary);font:500 11px var(--font-sans);cursor:pointer;}",
    "#mc-fab:hover{color:var(--color-text-primary)}",
    "#mc-ov{position:fixed;inset:0;z-index:2147483000;display:flex;align-items:center;justify-content:center;background:rgba(0,0,0,.55);font-family:var(--font-sans)}",
    "#mc-panel{width:560px;max-width:94vw;max-height:88vh;display:flex;flex-direction:column;border-radius:16px;border:1px solid var(--color-border);background:var(--color-bg-surface);color:var(--color-text-primary);overflow:hidden;font-size:13px}",
    ".mc-head{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:16px 18px 12px;border-bottom:1px solid var(--color-border)}",
    ".mc-title{font-size:15px;font-weight:600;}",
    ".mc-sub{font-size:11px;color:var(--color-text-muted);margin-top:2px}",
    ".mc-x{display:grid;place-items:center;width:26px;height:26px;border-radius:7px;border:0;background:transparent;color:var(--color-text-muted);cursor:pointer;font-size:13px}",
    ".mc-x:hover{background:var(--color-bg-elevated);color:var(--color-text-primary)}",
    ".mc-body{padding:14px 18px 18px;overflow:auto;display:flex;flex-direction:column;gap:12px}",
    ".mc-grid{display:grid;grid-template-columns:88px 1fr;gap:6px 12px;font-size:12px}",
    ".mc-k{color:var(--color-text-muted)}",
    ".mc-v{color:var(--color-text-primary);word-break:break-word}",
    ".mc-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}",
    ".mc-b,.mc-hud-b{border-radius:8px;border:1px solid var(--color-border);background:var(--color-bg-elevated);color:var(--color-text-primary);font:500 12px var(--font-sans);cursor:pointer}",
    ".mc-b{height:30px;padding:0 12px}",
    ".mc-b:hover,.mc-hud-b:hover{border-color:var(--color-text-muted)}",
    ".mc-b:disabled{opacity:.5;cursor:default}",
    ".mc-primary{background:var(--color-text-primary);color:var(--color-bg-base);border-color:transparent}",
    ".mc-primary:hover{filter:brightness(.92)}",
    ".mc-danger{color:var(--color-danger)}",
    ".mc-tog{display:inline-flex;align-items:center;gap:6px;font-size:12px;color:var(--color-text-secondary);cursor:pointer;}",
    ".mc-out{display:flex;flex-direction:column;gap:4px;font-size:12px;line-height:1.45;max-height:220px;overflow:auto}",
    ".mc-line{display:flex;gap:8px;align-items:flex-start;padding:5px 8px;border-radius:7px;background:var(--color-bg-base);border:1px solid var(--color-border)}",
    ".mc-ok{color:var(--color-success)}",
    ".mc-bad{color:var(--color-warning)}",
    ".mc-line span:last-child{color:var(--color-text-primary)}",
    "#mc-settings{margin-top:16px;border:1px solid var(--color-border);border-radius:14px;background:var(--color-bg-surface);padding:16px 18px}",
    ".mc-sec{font-size:10.5px;font-weight:600;text-transform:uppercase;color:var(--color-text-muted);margin-top:2px}",
    ".mc-togs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px 10px}",
    ".mc-in,.mc-ta,.mc-sel{border-radius:8px;border:1px solid var(--color-border);background:var(--color-bg-base);color:var(--color-text-primary);outline:none}",
    ".mc-in{height:30px;padding:0 10px;font:12px var(--font-sans);flex:1;min-width:0;box-sizing:border-box}",
    ".mc-ta{width:100%;min-height:58px;resize:vertical;padding:8px 10px;font:11.5px var(--font-mono)}",
    ".mc-sel{height:30px;padding:0 8px;font:12px var(--font-sans);flex:1;min-width:0}",
    ".mc-in:focus,.mc-ta:focus{border-color:var(--color-text-muted)}",
    "#mc-hud{position:fixed;right:14px;bottom:80px;z-index:2147482500;width:238px;border-radius:12px;border:1px solid var(--color-border);background:var(--color-bg-surface);color:var(--color-text-primary);font:11px var(--font-sans);overflow:hidden;}",
    ".mc-hud-head{display:flex;align-items:center;justify-content:space-between;padding:7px 10px;border-bottom:1px solid var(--color-border);cursor:grab;font-weight:600;font-size:11px;}",
    ".mc-hud-head:active{cursor:grabbing}",
    ".mc-hud-x{cursor:pointer;color:var(--color-text-muted);}",
    ".mc-hud-x:hover{color:var(--color-text-primary)}",
    ".mc-hud-body{padding:7px 10px;display:flex;flex-direction:column;gap:3px}",
    ".mc-hud-row{display:flex;justify-content:space-between;gap:8px;color:var(--color-text-muted)}",
    ".mc-hud-row b{color:var(--color-text-primary);font-weight:600}",
    ".mc-hud-cli{display:flex;align-items:center;gap:6px;padding-top:4px;margin-top:3px;border-top:1px solid var(--color-border)}",
    ".mc-hud-pid{flex:1}",
    ".mc-hud-val{color:var(--color-text-muted)}",
    ".mc-hud-sub{color:var(--color-text-muted);padding-left:12px}",
    ".mc-hud-dot{width:6px;height:6px;border-radius:50%;flex-shrink:0}",
    ".mc-hud-dot.on{background:var(--color-success)}",
    ".mc-hud-dot.off{background:var(--color-warning)}",
    ".mc-hud-empty{color:var(--color-text-muted);padding:2px 0}",
    ".mc-hud-foot{padding:6px 10px 8px;border-top:1px solid var(--color-border)}",
    ".mc-hud-b{width:100%;height:24px;border-radius:7px;font-size:11px}"
  ].join("\n");

  function css() {
    if (document.getElementById("mc-style")) return;
    var st = document.createElement("style");
    st.id = "mc-style";
    st.textContent = CSS;
    (document.head || document.documentElement).appendChild(st);
  }

  function panelHTML() {
    return '<div class="mc-head"><div><div class="mc-title">Madium Crack</div><div class="mc-sub">v' + esc(VERSION) + ' \u00b7 made by Ezur746</div></div><button class="mc-x" data-mc="close" aria-label="Close">\u2715</button></div>' +
      '<div class="mc-body">' +
      '<div class="mc-grid">' +
      '<div class="mc-k">Crack</div><div class="mc-v" data-mc="v-crack">v' + esc(VERSION) + '</div>' +
      '<div class="mc-k">Madium</div><div class="mc-v" data-mc="v-madium">\u2026</div>' +
      '<div class="mc-k">Roblox</div><div class="mc-v" data-mc="v-roblox">\u2026</div>' +
      '<div class="mc-k">Clients</div><div class="mc-v" data-mc="v-clients">\u2026</div>' +
      '<div class="mc-k">Blocker</div><div class="mc-v" data-mc="v-block">\u2026</div>' +
      '</div>' +
      '<div class="mc-row"><button class="mc-b mc-primary" data-mc="repair">Repair now</button><button class="mc-b" data-mc="launch">Launch Roblox</button><button class="mc-b" data-mc="diag">Diagnose</button><button class="mc-b" data-mc="upd">Check for update</button></div>' +
      '<div class="mc-row"><label class="mc-tog"><input type="checkbox" data-mc="auto"><span>Auto-update</span></label><button class="mc-b" data-mc="log">Changelog</button><button class="mc-b mc-danger" data-mc="restore">Restore original</button><button class="mc-b mc-danger" data-mc="uninstall">Uninstall</button></div>' +
      '<div class="mc-sec">Extras</div>' +
      '<div class="mc-togs">' +
      '<label class="mc-tog"><input type="checkbox" data-mc="t-stats"><span>Stats HUD</span></label>' +
      '<label class="mc-tog"><input type="checkbox" data-mc="t-crash"><span>Crash recovery</span></label>' +
      '<label class="mc-tog"><input type="checkbox" data-mc="t-rpc"><span>Discord RPC</span></label>' +
      '<label class="mc-tog"><input type="checkbox" data-mc="t-tray"><span>Close to tray</span></label>' +
      '<label class="mc-tog"><input type="checkbox" data-mc="t-top"><span>Always on top</span></label>' +
      '<label class="mc-tog"><input type="checkbox" data-mc="t-autoexec"><span>Auto-execute</span></label>' +
      '<label class="mc-tog"><input type="checkbox" data-mc="t-autorepair"><span>Auto-repair Roblox</span></label>' +
      '<label class="mc-tog"><input type="checkbox" data-mc="t-autotrim"><span>Auto-trim Roblox</span></label>' +
      '<label class="mc-tog"><input type="checkbox" data-mc="t-autorestart"><span>Auto-restart Madium</span></label>' +
      '</div>' +
      '<div class="mc-row"><input class="mc-in" data-mc="fav" placeholder="Favorite game: place ID or URL"><button class="mc-b" data-mc="join">Join favorite</button><label class="mc-tog"><input type="checkbox" data-mc="t-autojoin"><span>Auto-join</span></label></div>' +
      '<div class="mc-sec">Script scheduler</div>' +
      '<textarea class="mc-ta" data-mc="code" placeholder="Luau code to run on attached clients"></textarea>' +
      '<div class="mc-row"><input class="mc-in" style="max-width:96px" data-mc="time" placeholder="HH:MM"><button class="mc-b" data-mc="runnow">Run now</button><button class="mc-b" data-mc="schedsave">Save schedule</button></div>' +
      '<div class="mc-sec">More</div>' +
      '<div class="mc-row"><label class="mc-tog"><input type="checkbox" data-mc="t-block"><span>Block Roblox updates</span></label><select class="mc-sel" data-mc="theme"><option value="">Theme: Default</option><option value="neon">Neon</option><option value="sunset">Sunset</option><option value="ice">Ice</option><option value="matrix">Matrix</option><option value="gold">Gold</option><option value="rose">Rose</option><option value="mint">Mint</option><option value="violet">Violet</option><option value="ocean">Ocean</option><option value="ember">Ember</option></select></div>' +
      '<div class="mc-row"><button class="mc-b" data-mc="clip">Record clip</button><select class="mc-sel" style="max-width:84px" data-mc="clipsec"><option value="15">15s</option><option value="30">30s</option><option value="60">60s</option></select><button class="mc-b" data-mc="clips">Clips folder</button><button class="mc-b" data-mc="logs">Logs</button><button class="mc-b" data-mc="export">Export setup</button><button class="mc-b" data-mc="import">Import setup</button></div>' +
      '<div class="mc-out" data-mc="out"></div>' +
      '</div>';
  }

  function openUrl(u) { try { inv("plugin:opener|open_url", { url: u }); } catch (e) {} }

  async function fetchLatest() {
    try { var txt = await inv("hub_fetch", { url: MANIFEST }); var j = JSON.parse(txt); S.latest = j; return j; } catch (e) { return null; }
  }

  async function refreshInfo(root) {
    var rel = null, h = null, inst = [], i;
    try { rel = await inv("get_madium_release"); } catch (e) {}
    try { h = await inv("inspect_install_health", { path: null }); } catch (e) {}
    try { inst = (await inv("get_roblox_instances")) || []; } catch (e) {}
    S.release = rel; S.health = h; S.instances = inst;
    if (!root) return;
    var set = function (n, v) { var el = root.querySelector('[data-mc="' + n + '"]'); if (el) el.textContent = v; };
    var mv = rel && rel.Versions && rel.Versions.Software ? rel.Versions.Software : "?";
    var sup = rel && rel.Versions && rel.Versions.FileVersion ? rel.Versions.FileVersion : "";
    var iv = h && h.install ? (h.install.file_version || "") : "";
    var patched = h && h.install ? !!h.install.patched : false;
    var att = 0;
    for (i = 0; i < inst.length; i++) if (inst[i].attached) att++;
    set("v-madium", mv);
    set("v-roblox", (iv || sup || "?") + (patched ? " \u00b7 patched" : " \u00b7 not patched") + (sup && iv && iv !== sup ? " \u00b7 Madium supports " + sup : ""));
    set("v-clients", att + " attached / " + inst.length + " running");
    var chk = function (n, v) { var el = root.querySelector('[data-mc="' + n + '"]'); if (el) el.checked = !!v; };
    chk("auto", settings["crack.auto_update"] !== false);
    chk("t-stats", settings["crack.stats_overlay"] === true);
    chk("t-crash", settings["crack.crash_recovery"] === true);
    chk("t-rpc", settings["discord.rich_presence"] !== false);
    chk("t-tray", settings["window.close_to_tray"] === true);
    chk("t-top", settings["window.always_on_top"] === true);
    chk("t-autoexec", settings["roblox.auto_execute"] === true);
    chk("t-autojoin", settings["crack.auto_join"] === true);
    chk("t-block", settings["crack.block_updates"] !== false);
    chk("t-autorepair", settings["crack.auto_repair"] !== false);
    chk("t-autotrim", settings["crack.auto_trim"] === true);
    chk("t-autorestart", settings["crack.auto_restart"] !== false);
    var bl = settings["crack.roblox_blocked"], ms = settings["crack.roblox_missing"], pend = settings["crack.app_pending"];
    set("v-block", settings["crack.block_updates"] === false ? "off" : (pend ? "paused \u00b7 Madium " + pend + " update pending" : (ms && ms.supported ? "missing " + ms.supported : (bl && bl.version ? "on \u00b7 blocked " + bl.version : "on"))));
    var val = function (n, v) { var el = root.querySelector('[data-mc="' + n + '"]'); if (el && document.activeElement !== el) el.value = v == null ? "" : String(v); };
    val("fav", settings["crack.favorite_game"] || "");
    val("code", settings["crack.script_code"] || "");
    val("time", settings["crack.script_time"] || "");
    var th = root.querySelector('[data-mc="theme"]');
    if (th) th.value = settings["crack.theme"] || "";
    var cs = root.querySelector('[data-mc="clipsec"]');
    if (cs) cs.value = String(Number(settings["crack.clip_seconds"]) || 15);
  }

  async function findTarget() {
    var rel = null, h = null, vers = [], i;
    try { rel = await inv("get_madium_release"); } catch (e) {}
    try { h = await inv("inspect_install_health", { path: null }); } catch (e) {}
    try { vers = (await inv("list_installed_versions")) || []; } catch (e) {}
    var sup = rel && rel.Versions ? rel.Versions.FileVersion : null;
    if (sup) {
      for (i = 0; i < vers.length; i++) if (vers[i] && vers[i].path && vers[i].file_version === sup) return vers[i].path;
      if (h && h.install && h.install.valid && h.install.path && h.install.file_version === sup) return h.install.path;
      return null;
    }
    if (h && h.install && h.install.valid && h.install.path) return h.install.path;
    for (i = 0; i < vers.length; i++) if (vers[i] && vers[i].path) return vers[i].path;
    return null;
  }

  async function launchRoblox(ui) {
    var path = await findTarget();
    if (!path) {
      var rel = null;
      try { rel = await inv("get_madium_release"); } catch (e) {}
      var sup = rel && rel.Versions ? rel.Versions.FileVersion : "";
      ui.log(sup ? "Roblox build " + sup + " is missing. Press Repair now to download it." : "Roblox is not installed or needs a Repair first.", "mc-bad");
      return;
    }
    try { await inv("launch_roblox_install", { path: path }); ui.log("Launching Roblox\u2026", "mc-ok"); } catch (e) { ui.log("Launch failed: " + e, "mc-bad"); }
  }

  async function repair(ui) {
    var log = ui.log;
    log("Closing Roblox\u2026");
    try { await inv("kill_roblox"); } catch (e) {}
    await sleep(900);
    log("Checking the Roblox install\u2026");
    var rel = null, vers = [], i;
    try { rel = await inv("get_madium_release"); } catch (e) {}
    var sup = rel && rel.Versions ? rel.Versions.FileVersion : null;
    if (rel && rel.Versions && rel.Versions.Software && cmp(rel.Versions.Software, "__MADIUM_VER__") > 0) { log("This crack is for Madium __MADIUM_VER__. Madium " + rel.Versions.Software + " is out, so Roblox was not changed.", "mc-bad"); return; }
    if (settings["crack.app_pending"]) { log("Your Madium app is still older than this crack (for Madium __MADIUM_VER__). Open Madium and update it first, then press Repair now.", "mc-bad"); return; }
    var target = await findTarget();
    if (!target) {
      log("Looking for Roblox\u2026");
      try { var d = await inv("detect_roblox_install", { launcher: "roblox" }); if (d && d.valid && (!sup || !d.file_version || d.file_version === sup)) target = d.path; } catch (e) {}
    }
    if (!target) {
      log("Roblox build " + (sup || "supported") + " is missing. Downloading it\u2026");
      try { await SET.set_value("crack.block_pause", Math.floor(Date.now() / 1000) + 600); } catch (e) {}
      log("Pausing the Roblox update block for the download\u2026");
      await sleep(6500);
      try { await inv("download_roblox_version", { version: rel && rel.Versions ? rel.Versions.Roblox : sup, launcher: "roblox" }); } catch (e) { log("Download failed: " + e, "mc-bad"); }
      try { await inv("install_roblox_client", { launcher: "roblox" }); } catch (e) { log("Install failed: " + e, "mc-bad"); }
      try { await SET.set_value("crack.block_pause", 0); } catch (e) {}
      try { vers = (await inv("list_installed_versions")) || []; } catch (e) {}
      for (i = 0; i < vers.length; i++) if (vers[i] && vers[i].path && (vers[i].file_version === sup || (rel && rel.Versions && vers[i].version === rel.Versions.Roblox))) { target = vers[i].path; break; }
    }
    if (!target) throw new Error("Roblox install not found. Open Madium \u2192 Versions and install Roblox first.");
    log("Installing Madium files into " + target + "\u2026");
    await inv("patch_roblox_install", { path: target });
    var fav = String(settings["crack.favorite_game"] || "").trim();
    var inst = [];
    try { inst = (await inv("get_roblox_instances")) || []; } catch (e) {}
    var acc = settings["crack.auto_join"] === true && fav ? idleAccount(inst) : null;
    if (acc) {
      log("Joining favorite game with " + (acc.displayName || acc.username || acc.id) + "\u2026");
      await inv("launch_roblox_account", { accountId: acc.id, gameTarget: fav, installPath: target });
    } else {
      log("Launching Roblox\u2026");
      await inv("launch_roblox_install", { path: target });
    }
    log("Done. Roblox is patched and starting.", "mc-ok");
    if (PT) PT.success("Repair done", { message: "Roblox is patched and starting." });
  }

  async function diagnose(ui) {
    var log = ui.log;
    var rel = S.release, h = S.health, inst = S.instances || [], i;
    try { rel = await inv("get_madium_release"); } catch (e) {}
    try { h = await inv("inspect_install_health", { path: null }); } catch (e) {}
    try { inst = (await inv("get_roblox_instances")) || []; } catch (e) {}
    var bad = 0;
    var row = function (ok, text) { if (!ok) bad++; log(text, ok ? "mc-ok" : "mc-bad"); };
    row(!!(h && h.install && h.install.valid), h && h.install && h.install.valid ? "Madium install: " + h.install.path : "Madium install not found");
    if (h && h.checks) h.checks.forEach(function (c) { row(!!c.passed, (c.label || c.id || "check") + (c.passed ? "" : (c.detail ? " \u2014 " + c.detail : ""))); });
    var att = 0;
    for (i = 0; i < inst.length; i++) if (inst[i].attached) att++;
    row(inst.length === 0 || att > 0, inst.length === 0 ? "No Roblox client is running" : att + " of " + inst.length + " Roblox client(s) attached");
    if (inst.length > att) log("A Roblox client is running but not attached. Press Repair now.", "mc-bad");
    var sup = rel && rel.Versions ? rel.Versions.FileVersion : null;
    var iv = h && h.install ? h.install.file_version : null;
    if (sup && iv) row(iv === sup, "Roblox build " + iv + (iv === sup ? " matches Madium " + (rel.Versions.Software || "") : " \u2014 Madium supports " + sup));
    var rv = null;
    try { rv = await inv("get_running_roblox_version"); } catch (e) {}
    if (rv) log("Running Roblox: " + (typeof rv === "string" ? rv : (rv.version || rv.id || JSON.stringify(rv))));
    var j = await fetchLatest();
    if (j && j.version) {
      var newer = cmp(j.version, VERSION) > 0;
      row(!newer, "Crack v" + VERSION + (newer ? " \u2014 v" + j.version + " is available" : " is the latest"));
    } else log("Could not check GitHub for crack updates.");
    log(bad ? bad + " thing(s) need attention." : "Everything looks good.", bad ? "mc-bad" : "mc-ok");
  }

  async function checkUpdate(ui) {
    var log = ui.log;
    log("Checking GitHub for a new crack version\u2026");
    var j = await fetchLatest();
    if (!j || !j.version) { log("Could not reach GitHub. Try again later.", "mc-bad"); return; }
    if (cmp(j.version, VERSION) > 0) {
      log("New version v" + j.version + " is out! You have v" + VERSION + ".", "mc-ok");
      var b = document.createElement("button");
      b.className = "mc-b mc-primary";
      b.textContent = "Update now";
      b.onclick = function () { if (RUN) RUN(function () { return requestUpdate(ui, j.version); }); else requestUpdate(ui, j.version); };
      ui.out.appendChild(b);
      var b2 = document.createElement("button");
      b2.className = "mc-b";
      b2.textContent = "Open download page";
      b2.onclick = function () { openUrl(REPO + "/releases/latest"); };
      ui.out.appendChild(b2);
    } else {
      log("You are on the latest version (v" + VERSION + ").", "mc-ok");
    }
  }

  async function requestUpdate(ui, ver) {
    ui.log("Asking the auto-patch to update to v" + ver + "\u2026");
    try { await SET.set_value("crack.update_requested", Date.now()); } catch (e) { ui.log("Could not save the request: " + e, "mc-bad"); return; }
    ui.log("Downloading v" + ver + "\u2026 the auto-patch re-patches Madium when it finishes.");
    for (var i = 0; i < 45; i++) {
      await sleep(2000);
      var t = null;
      try { t = await fsRead("AutoPatch\\crack_version.json"); } catch (e) {}
      var v = null;
      try { v = t ? JSON.parse(t).version : null; } catch (e) {}
      if (v && cmp(v, ver) >= 0) {
        ui.log("Updated to v" + v + ". Restarting Madium\u2026", "mc-ok");
        var sub = document.querySelector("#mc-panel .mc-sub");
        if (sub) sub.textContent = "v" + v + " \u00b7 made by Ezur746";
        var cell = document.querySelector('#mc-panel [data-mc="v-crack"]');
        if (cell) cell.textContent = "v" + v;
        return;
      }
    }
    ui.log("The update is still running in the background. Restart Madium in a minute to see the new version.", "mc-bad");
  }

  async function showChangelog(ui) {
    var txt = null, body = null;
    try { txt = await inv("hub_fetch", { url: REPO.replace("github.com", "api.github.com/repos") + "/releases/latest" }); } catch (e) {}
    try { body = JSON.parse(txt).body; } catch (e) {}
    if (!body) { ui.log("Could not load the changelog from GitHub. You are on v" + VERSION + ".", "mc-bad"); return; }
    body.split("\n").forEach(function (l) { l = l.trim(); if (l) ui.log(l.replace(/^-\s*/, ""), l.indexOf("Madium Crack") === 0 ? "mc-ok" : ""); });
  }

  function setAuto(v) {
    try { if (SET && SET.set_value) SET.set_value("crack.auto_update", !!v); } catch (e) {}
  }

  async function restoreOriginal(ui) {
    ui.log("Asking AutoPatch to restore the original Madium.exe\u2026");
    try { await SET.set_value("crack.restore_requested", Date.now()); } catch (e) { ui.log("Could not save the request: " + e, "mc-bad"); return; }
    setTimeout(function () { try { SET.set_value("crack.restore_requested", 0); } catch (e) {} }, 20000);
    ui.log("Done. Madium.exe will be restored in a few seconds. Restart Madium after that.", "mc-ok");
  }

  async function uninstall(ui) {
    var h = null;
    try { h = await inv("inspect_install_health", { path: null }); } catch (e) {}
    var path = h && h.install ? h.install.path : null;
    if (path) {
      try { await inv("unpatch_roblox_install", { path: path }); ui.log("Roblox files restored.", "mc-ok"); }
      catch (e) { ui.log("Roblox restore failed: " + e, "mc-bad"); }
    }
    try { await SET.set_value("crack.uninstall_requested", Date.now()); } catch (e) { ui.log("Could not save the request: " + e, "mc-bad"); return; }
    setTimeout(function () { try { SET.set_value("crack.uninstall_requested", 0); } catch (e) {} }, 20000);
    ui.log("Madium.exe will be restored and the auto-patch task removed in a few seconds.", "mc-ok");
  }

  function placeIdOf(v) {
    v = String(v || "").trim();
    var m = v.match(/placeId=(\d+)/i) || v.match(/games\/(\d+)/i) || v.match(/^(\d+)$/);
    return m ? m[1] : "";
  }

  function idleAccount(inst) {
    var accs = S.accounts || [], lm = launchedMap(), i, j;
    inst = inst || [];
    for (i = 0; i < accs.length; i++) {
      var a = accs[i];
      if (!a || !a.id || a.credentialState === "expired") continue;
      var run = false;
      for (j = 0; j < inst.length; j++) if (inst[j] && inst[j].user_id && inst[j].user_id === a.userId) run = true;
      if (lm[a.id]) for (j = 0; j < inst.length; j++) if (inst[j] && inst[j].pid === lm[a.id]) run = true;
      if (!run) return a;
    }
    return null;
  }

  async function joinFavorite(ui) {
    var fav = String(settings["crack.favorite_game"] || "").trim();
    if (!fav) { ui.log("Set a favorite game first (place ID or game URL).", "mc-bad"); return; }
    var path = await findTarget();
    var inst = [];
    try { inst = (await inv("get_roblox_instances")) || []; } catch (e) {}
    var acc = idleAccount(inst);
    if (acc && path) {
      ui.log("Joining favorite game with " + (acc.displayName || acc.username || acc.id) + "\u2026");
      var r = await inv("launch_roblox_account", { accountId: acc.id, gameTarget: fav, installPath: path });
      ui.log("Launched" + (r && r.pid ? " (PID #" + r.pid + ")" : "") + ".", "mc-ok");
      if (PT) PT.success("Joining favorite game", { message: acc.displayName || acc.username || "" });
      return;
    }
    var pid = placeIdOf(fav);
    if (!pid) { ui.log("Could not read a place ID from that value.", "mc-bad"); return; }
    openUrl("roblox://placeId=" + pid);
    ui.log("Opening roblox://placeId=" + pid + "\u2026", "mc-ok");
  }

  async function attachedPids() {
    var inst = [];
    try { inst = (await inv("get_roblox_instances")) || []; } catch (e) {}
    S.instances = inst;
    var out = [], i;
    for (i = 0; i < inst.length; i++) if (inst[i] && inst[i].attached) out.push(inst[i].pid);
    return out;
  }

  async function runScript(ui, code) {
    var pids = await attachedPids();
    if (!pids.length) { ui.log("No attached Roblox client. Open Roblox first.", "mc-bad"); return 0; }
    var ok = 0, i;
    for (i = 0; i < pids.length; i++) {
      try { await inv("execute_in_instance", { pid: pids[i], code: code }); ok++; }
      catch (e) { ui.log("PID #" + pids[i] + ": " + (e && e.message ? e.message : e), "mc-bad"); }
    }
    ui.log("Ran the script on " + ok + " client(s).", ok ? "mc-ok" : "mc-bad");
    return ok;
  }

  async function runScriptNow(ui) {
    var codeEl = ui.root.querySelector('[data-mc="code"]');
    var code = String(codeEl ? codeEl.value : (settings["crack.script_code"] || "")).trim();
    if (!code) { ui.log("Write a script first.", "mc-bad"); return; }
    await runScript(ui, code);
  }

  async function saveSchedule(ui) {
    var codeEl = ui.root.querySelector('[data-mc="code"]'), timeEl = ui.root.querySelector('[data-mc="time"]');
    var code = codeEl ? codeEl.value : String(settings["crack.script_code"] || "");
    var t = (timeEl ? timeEl.value : String(settings["crack.script_time"] || "")).trim();
    if (t && !/^([01]\d|2[0-3]):[0-5]\d$/.test(t)) { ui.log("Time must be HH:MM (24h), for example 21:30.", "mc-bad"); return; }
    try { await SET.set_value("crack.script_code", code); await SET.set_value("crack.script_time", t); } catch (e) {}
    ui.log(t ? "Schedule saved: every day at " + t + "." : "Schedule saved: off (no time set).", "mc-ok");
  }

  async function schedTick() {
    var t = String(settings["crack.script_time"] || "").trim();
    if (!t) return;
    var code = String(settings["crack.script_code"] || "").trim();
    if (!code) return;
    var d = new Date();
    var hh = ("0" + d.getHours()).slice(-2) + ":" + ("0" + d.getMinutes()).slice(-2);
    if (hh !== t) return;
    var stamp = d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2) + " " + t;
    if (S.schedStamp === stamp || settings["crack.script_last"] === stamp) return;
    var pids = await attachedPids();
    if (!pids.length) return;
    S.schedStamp = stamp;
    try { SET.set_value("crack.script_last", stamp); } catch (e) {}
    var ok = 0, i;
    for (i = 0; i < pids.length; i++) { try { await inv("execute_in_instance", { pid: pids[i], code: code }); ok++; } catch (e) {} }
    if (ok && PT) PT.success("Scheduled script ran", { message: ok + " client(s)" });
  }

  function fmtMB(mb) { mb = Number(mb) || 0; return mb >= 1024 ? (mb / 1024).toFixed(1) + " GB" : Math.round(mb) + " MB"; }
  function fmtDur(sec) { sec = Math.max(0, Math.round(sec)); if (sec < 60) return sec + "s"; var m = Math.floor(sec / 60); if (m < 60) return m + "m"; return Math.floor(m / 60) + "h " + (m % 60) + "m"; }
  function hudOn() { return settings["crack.stats_overlay"] === true; }
  function hudPos() { try { return JSON.parse(localStorage.getItem("madium.crack.hud") || "null"); } catch (e) { return null; } }
  function hudSavePos(x, y) { try { localStorage.setItem("madium.crack.hud", JSON.stringify({ x: x, y: y })); } catch (e) {} }

  function hudRender() {
    if (!HUD || !HUD.el) return;
    var body = HUD.el.querySelector('[data-hud="body"]');
    if (!body) return;
    var inst = HUD.data || [], mem = HUD.mem, i, att = 0, h = "";
    for (i = 0; i < inst.length; i++) if (inst[i] && inst[i].attached) att++;
    h += '<div class="mc-hud-row"><span>Clients</span><b>' + att + " / " + inst.length + '</b></div>';
    if (mem) {
      h += '<div class="mc-hud-row"><span>Memory</span><b>' + esc(mem.load) + '%</b></div>';
      h += '<div class="mc-hud-row"><span>Used</span><b>' + fmtMB((mem.total - mem.available) / 1048576) + " / " + fmtMB(mem.total / 1048576) + '</b></div>';
      h += '<div class="mc-hud-row"><span>Roblox</span><b>' + (mem.roblox_clients || 0) + " \u00b7 " + fmtMB((mem.roblox_bytes || 0) / 1048576) + '</b></div>';
    }
    var hs = HUD.stats;
    if (hs && hs.at && (Date.now() / 1000 - (hs.tel_ts || hs.at)) < 180) {
      var fa = hs.fps != null ? Math.round(hs.fps) : "—", pa = hs.ping != null ? Math.round(hs.ping) + " ms" : "—";
      if (hs.fps_min != null) fa += " · min " + Math.round(hs.fps_min);
      if (hs.ping_max != null) pa += " · max " + Math.round(hs.ping_max);
      h += '<div class="mc-hud-row"><span>FPS</span><b>' + fa + '</b></div><div class="mc-hud-row"><span>Ping</span><b>' + pa + '</b></div>';
      if (hs.gpu != null) h += '<div class="mc-hud-row"><span>GPU</span><b>' + (Math.round(hs.gpu * 10) / 10) + " ms</b></div>";
    }
    for (i = 0; i < inst.length; i++) {
      var it = inst[i] || {};
      var st = Number(it.start_time) || 0;
      var ms = st > 1e12 ? st : st > 1e9 ? st * 1000 : 0;
      var up = ms && ms < Date.now() ? fmtDur((Date.now() - ms) / 1000) : "";
      h += '<div class="mc-hud-cli"><span class="mc-hud-dot ' + (it.attached ? "on" : "off") + '"></span><span class="mc-hud-pid">PID ' + esc(it.pid) + '</span><span class="mc-hud-val">' + fmtMB(it.memory_mb || 0) + (it.cpu_percent != null ? " \u00b7 " + Number(it.cpu_percent).toFixed(1) + "%" : "") + '</span></div>';
      if (it.in_game || up) h += '<div class="mc-hud-sub">' + (it.in_game ? "In game" : "Home") + (up ? " \u00b7 " + up : "") + '</div>';
    }
    if (!inst.length) h += '<div class="mc-hud-empty">No Roblox client running</div>';
    body.innerHTML = h;
  }

  async function hudTick() {
    if (!hudOn()) { hudRemove(); return; }
    var inst = [], mem = null, st = null;
    try { inst = (await inv("get_roblox_instances")) || []; } catch (e) {}
    try { mem = await inv("get_memory_status"); } catch (e) {}
    try { st = JSON.parse(await fsRead("Config/crack-stats.json")); } catch (e) {}
    HUD.data = inst; HUD.mem = mem; HUD.stats = st;
    hudRender();
  }

  function hudDrag(el) {
    var head = el.querySelector('[data-hud="drag"]');
    if (!head) return;
    head.addEventListener("mousedown", function (e) {
      if (e.target && e.target.getAttribute && e.target.getAttribute("data-hud") === "close") return;
      e.preventDefault();
      var r = el.getBoundingClientRect(), ox = e.clientX - r.left, oy = e.clientY - r.top;
      var move = function (ev) {
        var x = Math.max(0, Math.min(window.innerWidth - 60, ev.clientX - ox));
        var y = Math.max(0, Math.min(window.innerHeight - 30, ev.clientY - oy));
        el.style.left = x + "px"; el.style.top = y + "px"; el.style.right = "auto"; el.style.bottom = "auto";
      };
      var up = function () {
        document.removeEventListener("mousemove", move);
        document.removeEventListener("mouseup", up);
        var rr = el.getBoundingClientRect();
        hudSavePos(Math.round(rr.left), Math.round(rr.top));
      };
      document.addEventListener("mousemove", move);
      document.addEventListener("mouseup", up);
    });
  }

  function hudShow() {
    if (!HUD) return;
    if (HUD.el && document.body.contains(HUD.el)) return;
    css();
    var el = document.createElement("div");
    el.id = "mc-hud";
    el.innerHTML = '<div class="mc-hud-head" data-hud="drag"><span>Stats v' + esc(VERSION) + '</span><span class="mc-hud-x" data-hud="close">\u2715</span></div><div class="mc-hud-body" data-hud="body"></div><div class="mc-hud-foot"><button class="mc-hud-b" data-hud="trim">Trim Roblox</button></div>';
    document.body.appendChild(el);
    HUD.el = el;
    var pos = hudPos();
    if (pos && typeof pos.x === "number") { el.style.left = pos.x + "px"; el.style.top = pos.y + "px"; el.style.right = "auto"; el.style.bottom = "auto"; }
    var x = el.querySelector('[data-hud="close"]');
    if (x) x.addEventListener("click", function () { try { SET.set_value("crack.stats_overlay", false); } catch (e) {} hudRemove(); });
    var tr = el.querySelector('[data-hud="trim"]');
    if (tr) tr.addEventListener("click", async function () {
      try {
        var r = await inv("clean_memory", { areas: ["roblox"] });
        if (PT) PT.success("Freed " + fmtMB((r && r.freed ? r.freed : 0) / 1048576), { message: "Roblox memory trimmed" });
        hudTick();
      } catch (e) { if (PT) PT.error("Couldn't trim Roblox memory", { message: String(e) }); }
    });
    hudDrag(el);
    if (!HUD.timer) HUD.timer = setInterval(hudTick, 2000);
    hudTick();
  }

  function hudRemove() {
    if (!HUD) return;
    if (HUD.timer) { clearInterval(HUD.timer); HUD.timer = 0; }
    if (HUD.el) { HUD.el.remove(); HUD.el = null; }
  }

  function hudSync() { if (hudOn()) hudShow(); else hudRemove(); }

  async function crRelaunch() {
    var path = S.health && S.health.install ? S.health.install.path : null;
    if (!path) { try { var h = await inv("inspect_install_health", { path: null }); if (h && h.install && h.install.path) path = h.install.path; } catch (e) {} }
    if (!path) return;
    try {
      await inv("launch_roblox_install", { path: path });
      if (PT) PT.warning("Roblox closed \u2014 relaunched", { message: "Crash recovery is on." });
    } catch (e) {}
  }

  function crInit() {
    if (!FA || !FA.instances || !FA.instances.subscribe) return;
    try {
      FA.instances.subscribe(function (list) {
        var now = Date.now(), cur = {}, i, pid, gone = [];
        list = list || [];
        for (i = 0; i < list.length; i++) if (list[i] && list[i].attached) cur[list[i].pid] = list[i];
        for (pid in CR.attached) if (!cur[pid]) gone.push(pid);
        CR.attached = cur;
        if (!gone.length) return;
        if (settings["crack.crash_recovery"] !== true) return;
        if (now - CR.userClosed < 8000) return;
        if (now - CR.last < 6000) return;
        CR.times = CR.times.filter(function (t) { return now - t < 300000; });
        if (CR.times.length >= 3) return;
        CR.last = now; CR.times.push(now);
        setTimeout(crRelaunch, 2500);
      });
    } catch (e) {}
  }

  var THEMES = {
    neon: "0a0618,120a2a,1b1040,2a1a5c,e9e4ff,b9aee6,8a7fc0,3a2a6a,2a1f52,b16cff,c48bff",
    sunset: "1a0f0d,241512,2f1c17,3d241d,ffe9d6,e6c3a8,b08a72,4a2a20,3a2018,ff7a45,ff9466",
    ice: "07131c,0c1c28,12283a,1a364d,e3f4ff,b3d4ea,7fa3bd,1e3d55,16304a,4cc9ff,74d6ff",
    matrix: "04120a,071a0e,0b2414,10301b,d6ffe0,a6e6b8,6fa882,1a4a2a,123a20,35e06a,5cf08a",
    gold: "14100a,1e1810,2a2216,3a2f1c,fff4d6,e6d3a3,b09a6a,4a3a1e,3a2c16,f5b942,ffd166",
    rose: "160a12,22101c,2e1626,3e1e33,ffe6f2,e6b8d0,b07f9c,4a2440,3a1c32,ff5fa2,ff85b8",
    mint: "06140f,0a1f18,0f2a20,15372a,eafff5,b6e6d0,7fb09c,1e4a38,16382a,3ddc97,6ff0b8",
    violet: "100a1a,181028,211638,2c1e4a,f0e8ff,c9b8e6,9480b0,3a2a5a,2c2046,a78bfa,c4b0ff",
    ocean: "04121a,081c28,0c2636,103046,e6f7ff,b3dcee,7aa6bd,1a3d55,123044,38bdf8,7dd3fc",
    ember: "1a0a06,26120a,33190f,452215,ffe9dd,e6bfa8,b0806a,4a2a1c,3a2014,ff6b35,ff8f5f"
  };

  function themeCss(name) {
    var t = THEMES[name];
    if (!t) return "";
    var c = t.split(","), v = function (k, val) { return "--theme-" + k + ":" + val + " !important;"; };
    return ":root{" + [
      v("bg-base", "#" + c[0]), v("bg-surface", "#" + c[1]), v("bg-elevated", "#" + c[2]), v("bg-active", "#" + c[3]),
      v("text-primary", "#" + c[4]), v("text-secondary", "#" + c[5]), v("text-muted", "#" + c[6]), v("faint", "#" + c[6]),
      v("border", "#" + c[7]), v("border-subtle", "#" + c[8]), v("line", "#" + c[8]), v("card-bg", "#" + c[1]), v("card-border", "#" + c[7]), v("card-hover", "#" + c[2]),
      v("accent", "#" + c[9]), v("accent-hover", "#" + c[10]), v("accent-soft", "#" + c[9] + "26"), v("accent-border", "#" + c[9] + "66"), v("accent-fg", "#" + c[0]),
      v("input-bg", "#" + c[0]), v("input-border", "#" + c[7]), v("input-focus", "#" + c[9])
    ].join("") + "}";
  }

  function applyTheme() {
    var name = settings["crack.theme"] || "";
    var el = document.getElementById("mc-theme");
    var cssText = themeCss(name);
    if (!cssText) { if (el) el.remove(); return; }
    if (!el) { el = document.createElement("style"); el.id = "mc-theme"; (document.head || document.documentElement).appendChild(el); }
    el.textContent = cssText;
  }

  var fsWrite = function (path, data) {
    return window.__TAURI_INTERNALS__.invoke("plugin:fs|write_text_file", data, { headers: { path: encodeURIComponent(path), options: JSON.stringify({ baseDir: 15 }) } });
  };
  var fsRead = async function (path) {
    var r = await inv("plugin:fs|read_text_file", { path: path, options: { baseDir: 15 } });
    var u = r instanceof ArrayBuffer ? new Uint8Array(r) : Uint8Array.from(r);
    return new TextDecoder("utf-8").decode(u);
  };
  var SETUP_FILE = "Config/crack-setup.json";
  var SETUP_KEYS = ["crack.auto_update", "crack.stats_overlay", "crack.crash_recovery", "crack.favorite_game", "crack.auto_join", "crack.script_code", "crack.script_time", "crack.block_updates", "crack.theme", "crack.clip_seconds", "crack.auto_repair", "crack.auto_restart", "discord.rich_presence", "window.close_to_tray", "window.always_on_top", "roblox.auto_execute"];

  async function exportSetup(ui) {
    var out = { version: VERSION, ts: Date.now(), settings: {}, accounts: [] };
    SETUP_KEYS.forEach(function (k) { if (settings[k] !== undefined) out.settings[k] = settings[k]; });
    (S.accounts || []).forEach(function (a) { out.accounts.push({ id: a.id, userId: a.userId, username: a.username, displayName: a.displayName, alias: a.alias, description: a.description, gameTarget: a.gameTarget, avatarUrl: a.avatarUrl }); });
    await fsWrite(SETUP_FILE, new TextEncoder().encode(JSON.stringify(out, null, 2)));
    ui.log("Setup saved to Config\\crack-setup.json (" + Object.keys(out.settings).length + " settings, " + out.accounts.length + " accounts).", "mc-ok");
  }

  async function importSetup(ui) {
    var txt = null;
    try { txt = await fsRead(SETUP_FILE); } catch (e) {}
    if (!txt) { ui.log("No setup file found. Press Export setup first.", "mc-bad"); return; }
    var j = JSON.parse(txt);
    var st = j && j.settings ? j.settings : {};
    var n = 0, k;
    for (k in st) if (SETUP_KEYS.indexOf(k) >= 0) { try { await SET.set_value(k, st[k]); n++; } catch (e) {} }
    ui.log("Setup loaded from Config\\crack-setup.json (" + n + " settings).", "mc-ok");
  }

  async function openDir(ui, sub) {
    try {
      var dir = await inv("plugin:path|resolve_directory", { directory: 15 });
      var p = String(dir).replace(/[\\/]+$/, "") + "\\" + sub;
      await inv("plugin:opener|open_path", { path: p });
      ui.log("Opened " + p, "mc-ok");
    } catch (e) { ui.log("Could not open " + sub + ": " + e, "mc-bad"); }
  }
  async function openClips(ui) { await openDir(ui, "Config\\clips"); }
  async function openLogs(ui) { await openDir(ui, "AutoPatch"); }

  async function recordClip(ui) {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getDisplayMedia || typeof MediaRecorder === "undefined") {
      ui.log("Screen recording is not available in this window.", "mc-bad");
      return;
    }
    var secs = Number(settings["crack.clip_seconds"]) || 15;
    ui.log("Pick the screen to record. Recording " + secs + "s\u2026");
    var stream;
    try { stream = await navigator.mediaDevices.getDisplayMedia({ video: true, audio: false }); }
    catch (e) { ui.log("Screen picker closed.", "mc-bad"); return; }
    var rec = new MediaRecorder(stream);
    var btn = ui.root.querySelector('[data-mc="clip"]');
    var chunks = [];
    rec.ondataavailable = function (e) { if (e.data && e.data.size) chunks.push(e.data); };
    var stopped = new Promise(function (res) { rec.onstop = res; });
    REC = rec;
    if (btn) btn.textContent = "Stop";
    rec.start();
    await Promise.race([sleep(secs * 1000), stopped]);
    try { rec.stop(); } catch (e) {}
    await stopped;
    REC = null;
    if (btn) btn.textContent = "Record clip";
    try { stream.getTracks().forEach(function (t) { t.stop(); }); } catch (e) {}
    var blob = new Blob(chunks, { type: rec.mimeType || "video/webm" });
    var buf = new Uint8Array(await blob.arrayBuffer());
    if (!buf.length) { ui.log("The clip was empty. Try again.", "mc-bad"); return; }
    var d = new Date();
    var name = "Config/clips/clip-" + d.getFullYear() + ("0" + (d.getMonth() + 1)).slice(-2) + ("0" + d.getDate()).slice(-2) + "-" + ("0" + d.getHours()).slice(-2) + ("0" + d.getMinutes()).slice(-2) + ("0" + d.getSeconds()).slice(-2) + ".webm";
    await fsWrite(name, buf);
    ui.log("Clip saved: " + name + " (" + Math.round(buf.length / 1024) + " KB).", "mc-ok");
    if (PT) PT.success("Clip saved", { message: name });
  }

  function bind(root) {
    var q = function (n) { return root.querySelector('[data-mc="' + n + '"]'); };
    var out = q("out");
    var ui = {
      root: root,
      out: out,
      log: function (t, cls) {
        if (!out) return;
        var d = document.createElement("div");
        d.className = "mc-line " + (cls || "");
        var ic = cls === "mc-ok" ? "\u2713" : cls === "mc-bad" ? "\u2717" : "\u2022";
        d.innerHTML = "<span>" + ic + "</span><span>" + esc(t) + "</span>";
        out.appendChild(d);
        out.scrollTop = out.scrollHeight;
      }
    };
    var run = async function (fn) {
      if (S.busy) return;
      S.busy = true;
      var btns = root.querySelectorAll("button.mc-b"), i;
      for (i = 0; i < btns.length; i++) if (btns[i].getAttribute("data-mc") !== "clip") btns[i].disabled = true;
      if (out) out.innerHTML = "";
      try { await fn(ui); } catch (e) { ui.log(String(e && e.message ? e.message : e), "mc-bad"); }
      S.busy = false;
      for (i = 0; i < btns.length; i++) btns[i].disabled = false;
      refreshInfo(root);
    };
    RUN = run;
    var arm = function (btn, fn) {
      btn.addEventListener("click", function () {
        if (btn.getAttribute("data-armed") === "1") {
          btn.removeAttribute("data-armed");
          btn.textContent = btn.getAttribute("data-label") || btn.textContent;
          run(fn);
          return;
        }
        btn.setAttribute("data-armed", "1");
        btn.setAttribute("data-label", btn.textContent);
        btn.textContent = "Click again to confirm";
        setTimeout(function () {
          if (btn.getAttribute("data-armed") === "1") {
            btn.removeAttribute("data-armed");
            btn.textContent = btn.getAttribute("data-label") || btn.textContent;
          }
        }, 4000);
      });
    };
    var on = function (name, ev, fn) {
      var el = q(name);
      if (el) el.addEventListener(ev, function () { fn(el); });
    };
    on("repair", "click", function () { run(repair); });
    on("launch", "click", function () { run(launchRoblox); });
    on("diag", "click", function () { run(diagnose); });
    on("upd", "click", function () { run(checkUpdate); });
    on("log", "click", function () { if (out) out.innerHTML = ""; showChangelog(ui); });
    var rb = q("restore"); if (rb) arm(rb, restoreOriginal);
    var ub = q("uninstall"); if (ub) arm(ub, uninstall);
    on("auto", "change", function (el) { setAuto(el.checked); });
    on("join", "click", function () { run(joinFavorite); });
    on("runnow", "click", function () { run(runScriptNow); });
    on("schedsave", "click", function () { run(saveSchedule); });
    var tog = function (name, key, after) {
      on(name, "change", function (el) {
        try { SET.set_value(key, el.checked); } catch (e) {}
        if (after) after(el.checked);
      });
    };
    tog("t-stats", "crack.stats_overlay", function (v) { if (v) hudShow(); else hudRemove(); });
    tog("t-crash", "crack.crash_recovery");
    tog("t-rpc", "discord.rich_presence");
    tog("t-tray", "window.close_to_tray");
    tog("t-top", "window.always_on_top");
    tog("t-autoexec", "roblox.auto_execute");
    tog("t-autojoin", "crack.auto_join");
    tog("t-block", "crack.block_updates");
    tog("t-autorepair", "crack.auto_repair");
    tog("t-autotrim", "crack.auto_trim");
    tog("t-autorestart", "crack.auto_restart");
    on("theme", "change", function (el) { try { SET.set_value("crack.theme", el.value); } catch (e) {} applyTheme(); });
    on("export", "click", function () { run(exportSetup); });
    on("import", "click", function () { run(importSetup); });
    on("clip", "click", function () { if (REC) { try { REC.stop(); } catch (e) {} return; } run(recordClip); });
    on("clips", "click", function () { run(openClips); });
    on("logs", "click", function () { run(openLogs); });
    on("clipsec", "change", function (el) { try { SET.set_value("crack.clip_seconds", Number(el.value) || 15); } catch (e) {} });
    on("fav", "change", function (el) { try { SET.set_value("crack.favorite_game", el.value.trim()); } catch (e) {} });
    on("code", "change", function (el) { try { SET.set_value("crack.script_code", el.value); } catch (e) {} });
    on("time", "change", function (el) { try { SET.set_value("crack.script_time", el.value.trim()); } catch (e) {} });
    refreshInfo(root);
  }

  function open() {
    if (document.getElementById("mc-ov")) return;
    css();
    var ov = document.createElement("div");
    ov.id = "mc-ov";
    var p = document.createElement("div");
    p.id = "mc-panel";
    p.innerHTML = panelHTML();
    ov.appendChild(p);
    document.body.appendChild(ov);
    ov.addEventListener("click", function (e) { if (e.target === ov) close(); });
    var x = p.querySelector('[data-mc="close"]');
    if (x) x.onclick = close;
    bind(p);
  }

  function close() {
    var ov = document.getElementById("mc-ov");
    if (ov) ov.remove();
  }

  document.addEventListener("click", function (e) {
    var t = e.target;
    if (t && t.closest && t.closest("#madium-crack-btn")) {
      e.preventDefault();
      e.stopPropagation();
      open();
    }
  }, true);

  function ensureButton() {
    var sb = document.getElementById("madium-crack-btn");
    var fab = document.getElementById("mc-fab");
    if (sb) { if (fab) fab.remove(); return; }
    if (fab) return;
    css();
    var b = document.createElement("button");
    b.id = "mc-fab";
    b.textContent = "Crack";
    b.title = "Madium Crack";
    b.onclick = open;
    document.body.appendChild(b);
  }

  if (SECTIONS && !SECTIONS.some(function (s) { return s.id === "crack"; })) {
    SECTIONS.push({ id: "crack", label: "Crack", icon: "sparkles", settings: [] });
  }

  function settingsTick() {
    var scroll = document.querySelector(".settings-scroll");
    var active = document.querySelector("nav button[data-glide-active]");
    var on = !!(scroll && active && active.textContent.trim() === "Crack");
    var existing = document.getElementById("mc-settings");
    if (!on) { if (existing) existing.remove(); return; }
    var host = scroll.firstElementChild;
    if (!host) return;
    if (existing && existing.parentElement === host) return;
    if (existing) existing.remove();
    var box = document.createElement("div");
    box.id = "mc-settings";
    box.innerHTML = panelHTML();
    var x = box.querySelector('[data-mc="close"]');
    if (x) x.style.display = "none";
    host.appendChild(box);
    bind(box);
  }

  async function autoRepair() {
    var ms = settings["crack.roblox_missing"];
    if (!ms || !ms.supported || settings["crack.auto_repair"] === false || S.busy) return;
    if (Date.now() - (Number(settings["crack.auto_repair_last"]) || 0) < 1800000) return;
    S.busy = true;
    try { await SET.set_value("crack.auto_repair_last", Date.now()); } catch (e) {}
    if (PT) PT.warning("Roblox build missing", { message: "Auto-repair is fixing it\u2026" });
    try { await repair({ log: function () {} }); } catch (e) { if (PT) PT.error("Auto-repair failed", { message: String(e) }); }
    S.busy = false;
  }

  async function autoTrim() {
    if (settings["crack.auto_trim"] !== true) return;
    if (Date.now() - AT.last < 600000) return;
    var m = null;
    try { m = await inv("get_memory_status"); } catch (e) { return; }
    if (!m || (Number(m.roblox_bytes) || 0) < 3221225472) return;
    AT.last = Date.now();
    try {
      var r = await inv("clean_memory", { areas: ["roblox"] });
      if (PT) PT.success("Freed " + fmtMB((r && r.freed ? r.freed : 0) / 1048576), { message: "Auto-trim: Roblox memory was high" });
    } catch (e) {}
  }

  async function startupCheck() {
    await sleep(5000);
    var j = await fetchLatest();
    if (j && j.version && cmp(j.version, VERSION) > 0) {
      if (PT) PT.info("Crack v" + j.version + " is out", { message: "You have v" + VERSION + ". Open the Crack panel to update." });
    }
  }

  window.__madiumCrack = { version: VERSION, open: open, close: close, repair: repair, diagnose: diagnose, checkUpdate: checkUpdate, refresh: loadAccounts, hud: hudShow, hudOff: hudRemove, joinFavorite: joinFavorite, runScript: runScript, schedTick: schedTick, cr: CR, recordClip: recordClip, exportSetup: exportSetup, importSetup: importSetup, applyTheme: applyTheme, autoRepair: autoRepair, autoTrim: autoTrim };
  if (SET && SET.subscribe) { try { SET.subscribe(function (v) { settings = v || {}; hudSync(); applyTheme(); }); } catch (e) {} }
  css();
  loadAccounts();
  crInit();
  hudSync();
  startupCheck();
  ensureButton();
  settingsTick();
  setInterval(ensureButton, 2000);
  setInterval(settingsTick, 400);
  setInterval(loadAccounts, 20000);
  setInterval(schedTick, 10000);
  setInterval(autoRepair, 15000);
  setInterval(autoTrim, 30000);
})();

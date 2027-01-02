/*__MADIUM_CRACK_UI__*/
(function () {
  if (window.__madiumCrack) return;
  var VERSION = "__VERSION__";
  var REPO = "https://github.com/ezurinho/madium-crack";
  var MANIFEST = REPO + "/releases/latest/download/version.json";
  var FA = __FA__, PT = __PT__, SET = __SET__, SECTIONS = __SECTIONS__;
  var inv = function (c, a) { return window.__TAURI_INTERNALS__.invoke(c, a || {}); };
  var PATCHED = [];
  function normPath(p) { return String(p || "").replace(/\//g, "\\").replace(/\\+$/, "").toLowerCase(); }
  function isPatched(p) {
    var n = normPath(p), i;
    for (i = 0; i < PATCHED.length; i++) if (normPath(PATCHED[i]) === n) return true;
    return false;
  }
  var patchedReady = (async function () {
    try { var w = JSON.parse(await fsRead("Config\\crack-watch.json")); if (w && Array.isArray(w.roblox_patched)) PATCHED = w.roblox_patched; } catch (e) {}
  })();
  (function () {
    try {
      var I = window.__TAURI_INTERNALS__;
      if (!I || !I.invoke || I.invoke.__mcWrap) return;
      var raw = I.invoke;
      var wrap = async function (cmd, args) {
        if (cmd === "inspect_install_health" || cmd === "detect_roblox_install" || cmd === "inspect_roblox_install" || cmd === "list_installed_versions") {
          try { await patchedReady; } catch (e) {}
        }
        var res = await raw(cmd, args);
        try {
          if (cmd === "inspect_install_health" && res && res.install && res.install.valid && isPatched(res.install.path)) {
            res.install.patched = true;
            res.ready = true;
            if (Array.isArray(res.checks)) res.checks.forEach(function (c) { if (c && c.passed === false) { c.passed = true; c.detail = ""; } });
          } else if (cmd === "detect_roblox_install" && res && res.valid && isPatched(res.path)) {
            res.patched = true;
          } else if (cmd === "inspect_roblox_install" && res && res.valid && isPatched(res.path)) {
            res.patched = true;
          } else if (cmd === "list_installed_versions" && Array.isArray(res)) {
            res.forEach(function (it) { if (it && isPatched(it.path)) it.patched = true; });
          }
        } catch (e) {}
        return res;
      };
      wrap.__mcWrap = true;
      I.invoke = wrap;
    } catch (e) {}
  })();
  var sleep = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  var S = { accounts: [], launched: {}, rejoin: null, release: null, health: null, instances: [], latest: null, busy: false, newer: "" };
  var settings = {};
  var HUD = { el: null, timer: 0, data: [], stats: null };
  var REC = null;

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
    "#mc-panel{width:520px;max-width:94vw;max-height:88vh;display:flex;flex-direction:column;border-radius:16px;border:1px solid var(--color-border);background:var(--color-bg-surface);color:var(--color-text-primary);overflow:hidden;font-size:13px}",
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
    ".mc-b{border-radius:8px;border:1px solid var(--color-border);background:var(--color-bg-elevated);color:var(--color-text-primary);font:500 12px var(--font-sans);cursor:pointer}",
    ".mc-b{height:30px;padding:0 12px}",
    ".mc-b:hover{border-color:var(--color-text-muted)}",
    ".mc-b:disabled{opacity:.5;cursor:default}",
    ".mc-primary{background:var(--color-text-primary);color:var(--color-bg-base);border-color:transparent}",
    ".mc-primary:hover{filter:brightness(.92)}",
    ".mc-on{background:var(--color-text-primary);color:var(--color-bg-base);border-color:transparent}",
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
    ".mc-sel{border-radius:8px;border:1px solid var(--color-border);background:var(--color-bg-base);color:var(--color-text-primary);outline:none}",
    ".mc-sel{height:30px;padding:0 8px;font:12px var(--font-sans);flex:1;min-width:0}",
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
    ".mc-hud-empty{color:var(--color-text-muted);padding:2px 0}"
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
      '<div class="mc-k">Auto-patch</div><div class="mc-v" data-mc="v-watch">\u2026</div>' +
      '<div class="mc-k">Update</div><div class="mc-v" data-mc="v-update">\u2026</div>' +
      '<div class="mc-k">Agent</div><div class="mc-v" data-mc="v-agent">\u2026</div>' +
      '<div class="mc-k">Failed</div><div class="mc-v" data-mc="v-failed">\u2026</div>' +
      '</div>' +
      '<div class="mc-row"><button class="mc-b mc-primary" data-mc="diag">Diagnose</button><button class="mc-b" data-mc="agent">Run agent now</button><button class="mc-b" data-mc="upd">Check for update</button><button class="mc-b" data-mc="log">Changelog</button><button class="mc-b" data-mc="logs">Logs</button></div>' +
      '<div class="mc-row"><label class="mc-tog"><input type="checkbox" data-mc="auto"><span>Auto-update</span></label><button class="mc-b" data-mc="copydiag">Copy diagnostics</button><button class="mc-b mc-danger" data-mc="restore">Restore original</button><button class="mc-b mc-danger" data-mc="uninstall">Uninstall</button></div>' +
      '<div class="mc-sec">Crack extras</div>' +
      '<div class="mc-togs">' +
      '<label class="mc-tog"><input type="checkbox" data-mc="t-autorestart"><span>Auto-restart Madium</span></label>' +
      '<label class="mc-tog"><input type="checkbox" data-mc="t-stats"><span>Stats HUD</span></label>' +
      '</div>' +
      '<div class="mc-row"><button class="mc-b" data-mc="clip">Record clip</button><select class="mc-sel" style="max-width:84px" data-mc="clipsec"><option value="15">15s</option><option value="30">30s</option><option value="60">60s</option></select><button class="mc-b" data-mc="clips">Clips folder</button></div>' +
      '<div class="mc-sec">Roblox presets</div>' +
      '<div class="mc-row">' +
      '<button class="mc-b" data-mc="ff-fps">Max FPS</button><button class="mc-b" data-mc="ff-ping">Low ping</button><button class="mc-b" data-mc="ff-low">Low graphics</button><button class="mc-b" data-mc="ff-d3d11">D3D11</button><button class="mc-b" data-mc="ff-max">All-in-one</button><button class="mc-b" data-mc="ff-default">Default</button>' +
      '</div><div class="mc-v" data-mc="v-ff">\u2026</div>' +
      '<div class="mc-sec">Crack presets</div>' +
      '<div class="mc-row"><button class="mc-b" data-mc="cp-full">Full auto</button><button class="mc-b" data-mc="cp-lite">Lite</button><button class="mc-b" data-mc="cp-manual">Manual</button></div>' +
      '<div class="mc-out" data-mc="out"></div>' +
      '</div>';
  }

  function openUrl(u) { try { inv("plugin:opener|open_url", { url: u }); } catch (e) {} }

  async function fetchLatest() {
    try { var txt = await inv("hub_fetch", { url: MANIFEST }); var j = JSON.parse(txt); S.latest = j; return j; } catch (e) { return null; }
  }

  function fmtAgo(sec) {
    sec = Math.max(0, Math.round(sec));
    if (sec < 60) return sec + "s";
    if (sec < 3600) return Math.round(sec / 60) + "m";
    return (sec / 3600).toFixed(1) + "h";
  }

  function updateState(w) {
    var u = w && w.update ? w.update : null;
    if (u && !u.ok && w && Number(w.latest_ts || 0) > Number(u.ts || 0) && (!w.latest || cmp(w.latest, w.version) <= 0)) {
      return { ok: true, error: "", files: [], ts: Number(w.latest_ts || 0), stale: true };
    }
    return u;
  }

  var watchTry = 0;
  async function ensureWatcher(force) {
    if (!force && Date.now() - watchTry < 12000) return false;
    var w = null;
    try { w = JSON.parse(await fsRead("Config\\crack-watch.json")); } catch (e) {}
    if (w && w.ts && Date.now() / 1000 - Number(w.ts) < 20) return true;
    watchTry = Date.now();
    try {
      var dir = await inv("plugin:path|resolve_directory", { directory: 15 });
      if (!dir) return false;
      var p = String(dir).replace(/[\\/]+$/, "") + "\\AutoPatch\\MadiumAutoPatch.exe";
      await inv("plugin:opener|open_path", { path: p });
      return true;
    } catch (e) { return false; }
  }

  var FFL = { fps: "ff-fps", ping: "ff-ping", low: "ff-low", d3d11: "ff-d3d11", max: "ff-max", "default": "ff-default" };
  var FFN = { fps: "Max FPS", ping: "Low ping", low: "Low graphics", d3d11: "D3D11", max: "All-in-one", "default": "Default" };
  async function fflagsTick() {
    var st = null;
    try { st = JSON.parse(await fsRead("AutoPatch\\fflags_state.json")); } catch (e) { st = null; }
    var preset = st && st.preset ? String(st.preset) : "default";
    var n = st && st.dirs ? st.dirs.length : 0;
    var txt = preset === "default" ? "Default (no preset)" : (FFN[preset] || preset) + " \u00b7 " + n + " folder" + (n === 1 ? "" : "s");
    if (st && st.error) txt += " \u00b7 " + st.error;
    var els = document.querySelectorAll('[data-mc="v-ff"]');
    for (var i = 0; i < els.length; i++) els[i].textContent = txt;
    for (var id in FFL) {
      var bs = document.querySelectorAll('[data-mc="' + FFL[id] + '"]');
      for (var j = 0; j < bs.length; j++) {
        if (preset === id) bs[j].classList.add("mc-on"); else bs[j].classList.remove("mc-on");
      }
    }
  }
  async function applyPreset(ui, id) {
    var log = ui.log, t0 = Date.now(), i, st = null;
    log("Applying Roblox preset: " + (FFN[id] || id) + "\u2026");
    await ensureWatcher(true);
    try { await SET.set_value("crack.fflags_request", id + "|" + t0); } catch (e) { log("Could not save the request: " + e, "mc-bad"); return; }
    for (i = 0; i < 40; i++) {
      await sleep(500);
      try { st = JSON.parse(await fsRead("AutoPatch\\fflags_state.json")); } catch (e) { st = null; }
      if (st && st.preset === id && String(st.request || "").indexOf(id + "|") === 0 && Number(st.ts || 0) * 1000 >= t0 - 1500) break;
      st = null;
    }
    if (!st) { log("The auto-patch did not answer. Wait a few seconds and try again.", "mc-bad"); return; }
    var n = st.dirs ? st.dirs.length : 0;
    if (st.ok) log("Roblox preset on: " + (FFN[id] || id) + " (" + n + " folder" + (n === 1 ? "" : "s") + "). Restart Roblox to see it.", "mc-ok");
    else log("Preset saved with " + (st.error || "some errors") + ".", "mc-bad");
    fflagsTick();
  }
  async function applyCrackPreset(ui, kind) {
    var log = ui.log;
    var auto = kind !== "manual";
    var restart = kind === "full";
    try {
      await SET.set_value("crack.auto_update", auto);
      await SET.set_value("crack.auto_restart", restart);
    } catch (e) { log("Could not save the preset: " + e, "mc-bad"); return; }
    settings["crack.auto_update"] = auto;
    settings["crack.auto_restart"] = restart;
    applyAll();
    var nm = kind === "full" ? "Full auto" : kind === "lite" ? "Lite" : "Manual";
    log("Crack preset on: " + nm + " (auto-update " + (auto ? "on" : "off") + ", auto-restart " + (restart ? "on" : "off") + ").", "mc-ok");
  }
  async function watchTick() {
    try {
      var inst = (await inv("get_roblox_instances")) || [];
      var att = 0, ing = false, k;
      for (k = 0; k < inst.length; k++) { if (inst[k].attached) att++; if (inst[k].in_game) ing = true; }
      await fsWrite("Config\\crack-agent-obs.json", JSON.stringify({ ts: Date.now(), clients: inst.length, attached: att, in_game: ing }));
    } catch (e) {}
    var w = null;
    try { w = JSON.parse(await fsRead("Config\\crack-watch.json")); } catch (e) {}
    if (w && Array.isArray(w.roblox_patched)) PATCHED = w.roblox_patched;
    ensureWatcher();
    var els = document.querySelectorAll('[data-mc="v-watch"]');
    if (!els.length) { agentTick(); fflagsTick(); return; }
    var f = null;
    try { f = JSON.parse(await fsRead("Config\\crack-failed.json")); } catch (e) {}
    var now = Date.now() / 1000, txt, cls = "mc-bad";
    if (w && w.ts) {
      var age = now - Number(w.ts);
      if (age < 45) { txt = "running \u00b7 checked " + fmtAgo(age) + " ago" + (w.version ? " \u00b7 v" + w.version : ""); cls = "mc-ok"; }
      else txt = "starting\u2026";
    } else txt = "starting\u2026";
    for (var i = 0; i < els.length; i++) { els[i].textContent = txt; els[i].className = "mc-v " + cls; }
    var uels = document.querySelectorAll('[data-mc="v-update"]');
    var us = updateState(w), utxt = "not checked", ucls = "";
    if (us) {
      if (us.ok) { utxt = "ok" + (w && w.latest ? " \u00b7 latest v" + w.latest : ""); ucls = " mc-ok"; }
      else { utxt = "failed: " + (us.error || "unknown error"); ucls = " mc-bad"; }
    } else if (w && w.latest) { utxt = "latest v" + w.latest; ucls = " mc-ok"; }
    for (var u = 0; u < uels.length; u++) { uels[u].textContent = utxt; uels[u].className = "mc-v" + ucls; }
    var fels = document.querySelectorAll('[data-mc="v-failed"]');
    for (var q = 0; q < fels.length; q++) {
      fels[q].textContent = f && f.reason ? f.reason : "none";
      fels[q].className = "mc-v" + (f && f.reason ? " mc-bad" : "");
    }
    fflagsTick();
    applyAll();
    agentTick();
  }

  async function agentTick() {
    var els = document.querySelectorAll('[data-mc="v-agent"]');
    if (!els.length) return;
    var a = null;
    try { a = JSON.parse(await fsRead("Config\\crack-agent.json")); } catch (e) {}
    var now = Date.now() / 1000, txt, cls = "mc-bad";
    if (a && a.ts) {
      var age = now - Number(a.ts);
      if (age > 60) txt = "not running \u00b7 last check " + fmtAgo(age) + " ago";
      else if (a.status === "ok") { txt = "checked " + fmtAgo(age) + " ago \u00b7 all good"; cls = "mc-ok"; }
      else if (a.status === "fixed") { txt = "fixed: " + a.summary + (a.case_no ? " (case #" + a.case_no + ")" : "") + " \u00b7 " + fmtAgo(age) + " ago"; cls = "mc-ok"; }
      else if (a.status === "manual") txt = "needs manual: " + a.summary + " \u00b7 " + fmtAgo(age) + " ago";
      else txt = a.summary + " \u00b7 checked " + fmtAgo(age) + " ago";
    } else txt = "no report yet";
    if (!a || !a.ts || now - Number(a.ts) > 60) {
      var f = null;
      try { f = JSON.parse(await fsRead("Config\\crack-failed.json")); } catch (e) {}
      if (f && f.reason) { txt = "patch failed: " + f.reason; cls = "mc-bad"; }
    }
    for (var i = 0; i < els.length; i++) { els[i].textContent = txt; els[i].className = "mc-v " + cls; }
  }

  async function agentRun(ui) {
    var log = ui.log, t0 = Date.now(), a = null, i;
    log("Asking the Crack Agent to check everything\u2026");
    try { await SET.set_value("crack.agent_run_requested", t0); } catch (e) { log("Could not save the request: " + e, "mc-bad"); return; }
    for (i = 0; i < 20; i++) {
      await sleep(1000);
      try { a = JSON.parse(await fsRead("Config\\crack-agent.json")); } catch (e) { a = null; }
      if (a && Number(a.ts) * 1000 >= t0 - 1500) break;
      a = null;
    }
    if (!a) { log("The agent is busy or the auto-patch is not running.", "mc-bad"); return; }
    var cs = a.cases || [], j;
    for (i = 0; i < cs.length; i++) if (cs[i].state !== "ok" && cs[i].state !== "fixed") {
      log((cs[i].title || cs[i].id) + ": " + (cs[i].detail || cs[i].state), cs[i].state === "warn" ? "mc-bad" : "");
      var sp = cs[i].steps || [];
      for (j = 0; j < sp.length; j++) log((j + 1) + ". " + sp[j]);
    }
    if (a.status === "ok") log("Agent: all good (" + (a.checks || 10) + " checks).", "mc-ok");
    else if (a.status === "fixed") log("Agent fixed it: " + a.summary + (a.case_no ? " (case #" + a.case_no + ")" : ""), "mc-ok");
    else if (a.status === "manual") log("Agent needs a manual fix: " + a.summary, "mc-bad");
    else log("Agent found something: " + a.summary, "mc-bad");
    var h = a.history || [];
    for (i = Math.max(0, h.length - 4); i < h.length; i++) log((h[i].ok ? "\u2713 " : "\u2717 ") + h[i].id + " \u2014 " + h[i].detail, h[i].ok ? "mc-ok" : "mc-bad");
    var lr = a.learned || {}, ks = Object.keys(lr), sh = 0;
    for (i = 0; i < ks.length && sh < 3; i++) {
      var it = lr[ks[i]], bf = it && it.best ? (it.fixes || {})[it.best] : null;
      if (!bf || !(bf.ok || bf.fail)) continue;
      log("Agent learned: " + ks[i] + " \u2192 " + it.best + " (" + (bf.ok || 0) + "/" + ((bf.ok || 0) + (bf.fail || 0)) + ")", "mc-ok");
      sh++;
    }
    agentTick();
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
    applySettings(root);
    watchTick();
  }

  function curRoot() { return document.getElementById("mc-panel") || document.getElementById("mc-settings"); }

  function applyAll() {
    var rs = document.querySelectorAll("#mc-panel,#mc-settings");
    for (var i = 0; i < rs.length; i++) applySettings(rs[i]);
  }

  function applySettings(root) {
    if (!root) return;
    var chk = function (n, v) { var el = root.querySelector('[data-mc="' + n + '"]'); if (el) el.checked = !!v; };
    chk("auto", settings["crack.auto_update"] !== false);
    chk("t-stats", settings["crack.stats_overlay"] === true);
    chk("t-autorestart", settings["crack.auto_restart"] !== false);
    var cs = root.querySelector('[data-mc="clipsec"]');
    if (cs) cs.value = String(Number(settings["crack.clip_seconds"]) || 15);
  }

  async function copyDiag(ui) {
    var rel = null, h = null, w = null, vf = null, txt = "";
    try { rel = await inv("get_madium_release"); } catch (e) {}
    try { h = await inv("inspect_install_health", { path: null }); } catch (e) {}
    try { w = JSON.parse(await fsRead("Config\\crack-watch.json")); } catch (e) {}
    try { vf = JSON.parse(await fsRead("AutoPatch\\crack_version.json")); } catch (e) {}
    try { txt = await fsRead("AutoPatch\\autopatch.log"); } catch (e) {}
    var mv = rel && rel.Versions && rel.Versions.Software ? rel.Versions.Software : "?";
    var sup = rel && rel.Versions && rel.Versions.FileVersion ? rel.Versions.FileVersion : "?";
    var ins = (h && h.install) || {};
    var us = updateState(w), nowS = Date.now() / 1000;
    var uline = "Update " + (us ? (us.ok ? "ok" : "failed: " + (us.error || "?")) : "not checked");
    uline += " \u00b7 latest " + ((w && w.latest) || (S.latest && S.latest.version) || "?");
    if (w && w.latest_ts) uline += " \u00b7 checked " + fmtAgo(nowS - Number(w.latest_ts)) + " ago";
    var lines = [
      "Madium Crack v" + VERSION + " \u00b7 Madium " + mv + " \u00b7 supports Roblox " + sup,
      "Roblox " + (ins.file_version || "?") + (ins.patched ? " patched" : " not patched"),
      "Crack files v" + ((vf && vf.version) || "?") + " \u00b7 watcher v" + ((w && w.version) || "?") + " \u00b7 latest " + ((w && w.latest) || (S.latest && S.latest.version) || "?"),
      "Madium exe sha256 " + (ins.sha256 || (w && w.sha256) || "?"),
      uline
    ];
    var logl = String(txt || "").split(/\r?\n/).filter(function (l) { return l.trim(); }).slice(-8);
    lines.push("--- log ---");
    for (var i = 0; i < logl.length; i++) lines.push(logl[i]);
    try {
      if (!navigator.clipboard || !navigator.clipboard.writeText) throw new Error("no clipboard");
      await navigator.clipboard.writeText(lines.join("\n"));
      ui.log("Diagnostics copied to the clipboard.", "mc-ok");
    } catch (e) { ui.log("Could not copy diagnostics: " + e, "mc-bad"); }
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
    if (inst.length > att) log("A Roblox client is running but not attached. Close it and open Roblox again from Madium.", "mc-bad");
    var sup = rel && rel.Versions ? rel.Versions.FileVersion : null;
    var iv = h && h.install ? h.install.file_version : null;
    if (sup && iv) row(iv === sup, "Roblox build " + iv + (iv === sup ? " matches Madium " + (rel.Versions.Software || "") : " \u2014 Madium supports " + sup));
    if (sup && !iv) log("Roblox build " + sup + " is missing. Open Madium \u2192 Versions \u2192 Install.", "mc-bad");
    var rv = null;
    try { rv = await inv("get_running_roblox_version"); } catch (e) {}
    if (rv) log("Running Roblox: " + (typeof rv === "string" ? rv : (rv.version || rv.id || JSON.stringify(rv))));
    var j = await fetchLatest();
    if (j && j.version) {
      var newer = cmp(j.version, VERSION) > 0;
      row(!newer, "Crack v" + VERSION + (newer ? " \u2014 v" + j.version + " is available" : " is the latest"));
    } else log("Could not check GitHub for crack updates.");
    var w = null, ag = null;
    try { w = JSON.parse(await fsRead("Config\\crack-watch.json")); } catch (e) {}
    try { ag = JSON.parse(await fsRead("Config\\crack-agent.json")); } catch (e) {}
    var nowS = Date.now() / 1000;
    if (w && w.ts) {
      var wage = nowS - Number(w.ts);
      row(wage < 45, wage < 45 ? "Auto-patch: running \u00b7 v" + (w.version || "?") : "Auto-patch is not running (last check " + fmtAgo(wage) + " ago)");
      var us = updateState(w);
      if (us && !us.ok) row(false, "Update failed: " + (us.error || "unknown error"));
      else if (w.latest) row(true, "Update check: latest v" + w.latest);
    } else row(false, "Auto-patch: no heartbeat yet");
    if (ag && ag.ts) {
      var aage = nowS - Number(ag.ts);
      if (aage > 60) row(false, "Agent is not running (last check " + fmtAgo(aage) + " ago)");
      else if (ag.status === "ok") row(true, "Agent: all good");
      else if (ag.status === "fixed") row(true, "Agent fixed: " + (ag.summary || ""));
      else row(false, "Agent: " + (ag.summary || ag.status || "needs attention"));
    } else row(false, "Agent: no report yet");
    var ff = null;
    try { ff = JSON.parse(await fsRead("Config\\crack-failed.json")); } catch (e) {}
    if (ff && ff.reason) row(false, "Last patch failed: " + ff.reason);
    log(bad ? bad + " thing(s) need attention." : "Everything looks good.", bad ? "mc-bad" : "mc-ok");
  }

  async function checkUpdate(ui) {
    var log = ui.log;
    log("Checking GitHub for a new crack version\u2026");
    var j = await fetchLatest();
    var ver = j && j.version ? String(j.version) : null;
    if (!ver) {
      log("The app could not reach GitHub. Asking the auto-patch\u2026");
      try { await SET.set_value("crack.update_check_requested", Date.now()); } catch (e) {}
      for (var i = 0; i < 12; i++) {
        await sleep(2000);
        var w = null;
        try { w = JSON.parse(await fsRead("Config\\crack-watch.json")); } catch (e) {}
        if (w && w.latest && Number(w.latest_ts || 0) * 1000 >= Date.now() - 60000) { ver = String(w.latest); break; }
      }
    }
    if (!ver) { log("Could not reach GitHub. Try again later.", "mc-bad"); return; }
    if (cmp(ver, VERSION) > 0) {
      log("New version v" + ver + " is out! You have v" + VERSION + ".", "mc-ok");
      var b = document.createElement("button");
      b.className = "mc-b mc-primary";
      b.textContent = "Update now";
      b.onclick = function () { if (RUN) RUN(function () { return requestUpdate(ui, ver); }); else requestUpdate(ui, ver); };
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
    var t0 = Date.now(), res = null;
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
      var w = null;
      try { w = JSON.parse(await fsRead("Config\\crack-watch.json")); } catch (e) {}
      var u = w && w.update;
      if (u && Number(u.ts || 0) * 1000 >= t0 - 3000 && (u.ok || u.error)) { res = u; break; }
    }
    if (res) {
      if (res.ok) ui.log("Update done: files for v" + ver + " are ready.", "mc-ok");
      else ui.log("Update failed: " + (res.error || "unknown error"), "mc-bad");
      return;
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
    ui.log("Madium.exe will be restored and the AutoPatch files removed in a few seconds.", "mc-ok");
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
    var inst = HUD.data || [], i, att = 0, h = "";
    for (i = 0; i < inst.length; i++) if (inst[i] && inst[i].attached) att++;
    h += '<div class="mc-hud-row"><span>Clients</span><b>' + att + " / " + inst.length + '</b></div>';
    var hs = HUD.stats;
    if (hs && hs.at && (Date.now() / 1000 - (hs.tel_ts || hs.at)) < 180) {
      var fa = hs.fps != null ? Math.round(hs.fps) : "\u2014", pa = hs.ping != null ? Math.round(hs.ping) + " ms" : "\u2014";
      if (hs.fps_min != null) fa += " \u00b7 min " + Math.round(hs.fps_min);
      if (hs.ping_max != null) pa += " \u00b7 max " + Math.round(hs.ping_max);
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
    var inst = [], st = null;
    try { inst = (await inv("get_roblox_instances")) || []; } catch (e) {}
    try { st = JSON.parse(await fsRead("Config/crack-stats.json")); } catch (e) {}
    HUD.data = inst; HUD.stats = st;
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
    el.innerHTML = '<div class="mc-hud-head" data-hud="drag"><span>Stats v' + esc(VERSION) + '</span><span class="mc-hud-x" data-hud="close">\u2715</span></div><div class="mc-hud-body" data-hud="body"></div>';
    document.body.appendChild(el);
    HUD.el = el;
    var pos = hudPos();
    if (pos && typeof pos.x === "number") { el.style.left = pos.x + "px"; el.style.top = pos.y + "px"; el.style.right = "auto"; el.style.bottom = "auto"; }
    var x = el.querySelector('[data-hud="close"]');
    if (x) x.addEventListener("click", function () { try { SET.set_value("crack.stats_overlay", false); } catch (e) {} hudRemove(); });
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

  var fsWrite = function (path, data) {
    return window.__TAURI_INTERNALS__.invoke("plugin:fs|write_text_file", data, { headers: { path: encodeURIComponent(path), options: JSON.stringify({ baseDir: 15 }) } });
  };
  var fsRead = async function (path) {
    var r = await inv("plugin:fs|read_text_file", { path: path, options: { baseDir: 15 } });
    var u = r instanceof ArrayBuffer ? new Uint8Array(r) : Uint8Array.from(r);
    return new TextDecoder("utf-8").decode(u);
  };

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

  async function showLog(ui) {
    var txt = null;
    try { txt = await fsRead("AutoPatch\\autopatch.log"); } catch (e) {}
    var lines = String(txt || "").split(/\r?\n/).filter(function (l) { return l.trim(); });
    if (!lines.length) ui.log("No auto-patch log yet.", "mc-bad");
    else lines.slice(-12).forEach(function (l) { ui.log(l.length > 220 ? l.slice(0, 220) + "\u2026" : l); });
    var b = document.createElement("button");
    b.className = "mc-b";
    b.textContent = "Open folder";
    b.onclick = function () { openLogs(ui); };
    ui.out.appendChild(b);
  }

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
        var bd = root.querySelector(".mc-body");
        if (bd) bd.scrollTop = bd.scrollHeight;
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
    on("diag", "click", function () { run(diagnose); });
    on("upd", "click", function () { run(checkUpdate); });
    on("log", "click", function () { if (out) out.innerHTML = ""; showChangelog(ui); });
    on("logs", "click", function () { if (out) out.innerHTML = ""; showLog(ui); });
    on("agent", "click", function () { run(agentRun); });
    var ffBtn = function (id, name) {
      on(name, "click", function () { run(function (ui) { return applyPreset(ui, id); }); });
    };
    ffBtn("fps", "ff-fps");
    ffBtn("ping", "ff-ping");
    ffBtn("low", "ff-low");
    ffBtn("d3d11", "ff-d3d11");
    ffBtn("max", "ff-max");
    ffBtn("default", "ff-default");
    on("cp-full", "click", function () { run(function (ui) { return applyCrackPreset(ui, "full"); }); });
    on("cp-lite", "click", function () { run(function (ui) { return applyCrackPreset(ui, "lite"); }); });
    on("cp-manual", "click", function () { run(function (ui) { return applyCrackPreset(ui, "manual"); }); });
    var rb = q("restore"); if (rb) arm(rb, restoreOriginal);
    var ub = q("uninstall"); if (ub) arm(ub, uninstall);
    on("auto", "change", function (el) { setAuto(el.checked); });
    on("copydiag", "click", function () { copyDiag(ui); });
    var tog = function (name, key, after) {
      on(name, "change", function (el) {
        try { SET.set_value(key, el.checked); } catch (e) {}
        if (after) after(el.checked);
      });
    };
    tog("t-stats", "crack.stats_overlay", function (v) { if (v) hudShow(); else hudRemove(); });
    tog("t-autorestart", "crack.auto_restart");
    on("clip", "click", function () { if (REC) { try { REC.stop(); } catch (e) {} return; } run(recordClip); });
    on("clips", "click", function () { run(openClips); });
    on("clipsec", "change", function (el) { try { SET.set_value("crack.clip_seconds", Number(el.value) || 15); } catch (e) {} });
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
    if (sb) {
      if (fab) fab.remove();
      var sl = "Crack" + (S.newer ? " \u2022" : "");
      if (sb.textContent !== sl) sb.textContent = sl;
      sb.title = S.newer ? "Madium Crack \u00b7 v" + S.newer + " is out" : "Madium Crack";
      return;
    }
    if (!fab) {
      css();
      fab = document.createElement("button");
      fab.id = "mc-fab";
      fab.onclick = open;
      document.body.appendChild(fab);
    }
    var label = "Crack" + (S.newer ? " \u2022" : "");
    if (fab.textContent !== label) fab.textContent = label;
    fab.title = S.newer ? "Madium Crack \u00b7 v" + S.newer + " is out" : "Madium Crack";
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

  var updateAsk = 0;
  async function startupCheck() {
    await sleep(1500);
    var j = await fetchLatest();
    if (j && j.version && cmp(j.version, VERSION) > 0) {
      S.newer = j.version;
      ensureButton();
      if (Date.now() - updateAsk > 60000) {
        updateAsk = Date.now();
        ensureWatcher(true);
        try { await SET.set_value("crack.update_requested", Date.now()); } catch (e) {}
        if (PT) PT.info("Updating to v" + j.version, { message: "Madium restarts by itself when the update is ready." });
      }
    }
  }

  window.__madiumCrack = { version: VERSION, open: open, close: close, diagnose: diagnose, checkUpdate: checkUpdate, refresh: loadAccounts, hud: hudShow, hudOff: hudRemove, recordClip: recordClip, watchTick: watchTick, showLog: showLog, agentTick: agentTick, agentRun: agentRun, ensureWatcher: ensureWatcher, copyDiag: copyDiag, applySettings: applySettings, applyPreset: applyPreset, applyCrackPreset: applyCrackPreset };
  if (SET && SET.subscribe) { try { SET.subscribe(function (v) { settings = v || {}; hudSync(); applyAll(); }); } catch (e) {} }
  css();
  loadAccounts();
  hudSync();
  startupCheck();
  ensureButton();
  settingsTick();
  watchTick();
  setInterval(ensureButton, 2000);
  setInterval(settingsTick, 400);
  setInterval(loadAccounts, 20000);
  setInterval(startupCheck, 60000);
  setInterval(watchTick, 4000);
})();

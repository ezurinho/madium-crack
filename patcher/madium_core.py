#!/usr/bin/env python3
"""Madium core: lifetime license patch + "Lifetime" frontend text patch.

Used by the Madium Patcher app and the cracked installer builder.
"""
import hashlib
import json
import os
import re
import shutil
import struct
import time

import brotli

DEFAULT_EXE = r"C:\Users\Administrator\AppData\Local\Madium\Bin\Madium.exe"

PATCH_A_PATTERN = (
    "49 89 36 49 89 56 08 49 89 7e 10 4d 89 46 18 "
    "48 8b 44 24 ?? 49 89 46 20 48 8b 44 24 ?? 41 88 46 28 "
    "8a 44 24 ?? 41 88 46 29 48 8b 54 24 ?? 8b 02 41 89 46 2a "
    "0f b7 42 04 66 41 89 46 2e"
)
PATCH_A_REPLACEMENT = (
    "31 c0 49 89 06 49 89 46 08 49 c7 46 10 ff ff ff ff "
    "49 89 46 18 49 89 46 20 41 c6 46 28 01 41 c6 46 29 01 "
    "41 89 46 2a 66 41 89 46 2e"
)
PATCH_C_PATTERNS = [
    ("44 8a 4e 28", "41 b1 01 90"),
    ("4c 8b 3e", "45 31 ff"),
    ("44 8a 4e 29", "41 b1 01 90"),
]
PATCH_A2_PATTERN = (
    "48 89 bd f0 03 00 00 48 89 b5 f8 03 00 00 48 8b 85 a0 05 00 00 48 89 85 00 04 00 00 "
    "4c 89 ad 08 04 00 00 48 89 9d 10 04 00 00 44 88 b5 18 04 00 00 44 88 bd 19 04 00 00 "
    "8b 85 80 05 00 00 89 85 1a 04 00 00 0f b7 85 84 05 00 00 66 89 85 1e 04 00 00"
)
PATCH_A2_LEN = 82
PATCH_A2_REPLACEMENT = (
    "31 c0 48 89 85 f0 03 00 00 48 89 85 f8 03 00 00 48 c7 85 00 04 00 00 ff ff ff ff "
    "48 89 85 08 04 00 00 48 89 85 10 04 00 00 c6 85 18 04 00 00 01 c6 85 19 04 00 00 01 "
    "89 85 1a 04 00 00 66 89 85 1e 04 00 00"
)
PATCH_B2_PATTERN = "48 83 bd ?? ?? ?? ?? ff 0f 84"

ASSET_PATH = "/_app/immutable/nodes/2.DsCc4kF3.js"
TEXT_REPLACEMENTS = [
    ('_()("Account active")', '_()("Lifetime")'),
    ('p()("Account active")', 'p()("Lifetime")'),
    ('p()("Active")', 'p()("Lifetime")'),
    ('_()("Active")', '_()("Lifetime")'),
]
BRAND_TEXT = "made by Ezur746"
BRAND_REPLACEMENTS = [
    ('l(I,e(re).base)', 'l(I,e(re).base+" \u00b7 made by Ezur746")'),
    ('l(yt,e(D).base)', 'l(yt,e(D).base+" \u00b7 made by Ezur746")'),
]
CRACK_VERSION = "1.19.0"
CRACK_TEXT = "crack v" + CRACK_VERSION
MADIUM_VERSION_FALLBACK = "4.1.2"
VERSION_TEXT = CRACK_TEXT + " \u00b7 Madium " + MADIUM_VERSION_FALLBACK
CRACK_CHANGELOG = []
CRACK_BTN_MARKER = "madium-crack-btn"
CRACK_BTN_HTML = (
    '<button id="madium-crack-btn" type="button" class="flex h-[18px] shrink-0 items-center rounded '
    'border border-line px-1.5 text-[10.5px] font-medium text-text-muted transition-colors '
    'hover:bg-bg-elevated hover:text-text-primary cursor-pointer">Crack</button>'
)
CRACK_UI_MARKER = "/*__MADIUM_CRACK_UI__*/"
RE_SUBTITLE_EXPR = re.compile(r'e\((\w+)\)\.in_game\?(\w+)\(\)\("In game"\):\2\(\)\("Home screen"\)')
RE_SUBTITLE_PATCHED = re.compile(r'\w+\.subtitle\(e\(\w+\)\)')
STATUS_SPAN_CLASS = "shrink-0 tabular-nums text-text-muted/70"
STATUS_SPAN_MARKER = 'class="%s"' % STATUS_SPAN_CLASS
STATUS_EFFECT_MARKER = "_cv.textContent"
TITLE_SPAN_CLASS = "flex h-full items-center overflow-hidden whitespace-nowrap pl-1 font-mono text-[10.5px] tabular-nums text-text-muted/70"
TITLE_SPAN_MARKER = 'class="%s"' % TITLE_SPAN_CLASS
TITLE_EFFECT_MARKER = "_tv.textContent"
TITLE_DRAG_OPEN = '<div data-tauri-drag-region="" class="titlebar-drag-region flex-1 self-stretch">'

CRACK_UI_JS = r'''/*__MADIUM_CRACK_UI__*/(function(){if(window.__madiumCrack)return;var y="__VERSION__",q="https://github.com/ezurinho/madium-crack",st=q+"/releases/latest/download/version.json",k=__FA__,_=__PT__,b=__SET__,L=__SECTIONS__,m=function(t,e){return window.__TAURI_INTERNALS__.invoke(t,e||{})},w=function(t){return new Promise(function(e){setTimeout(e,t)})},M=function(t){return String(t??"").replace(/[&<>"]/g,function(e){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[e]})},d={accounts:[],launched:{},rejoin:null,release:null,health:null,instances:[],latest:null,busy:!1,newer:""},x={},h={el:null,timer:0,data:[],stats:null},A=null;function S(t,e){var a=String(t).split("."),r=String(e).split("."),n,o;for(n=0;n<Math.max(a.length,r.length);n++)if(o=(parseInt(a[n],10)||0)-(parseInt(r[n],10)||0),o)return o;return 0}var O=null,U=0;function ut(){var t=Date.now();if(t-U>1e3){U=t;try{d.launched=JSON.parse(localStorage.getItem("accounts.launched_pids")||"{}")||{}}catch{d.launched={}}}return d.launched||{}}function D(t){var e=d.accounts||[],a,r,n,o=ut();if(!e.length)return null;if(t.user_id){for(a=0;a<e.length;a++)if(e[a].userId===t.user_id)return e[a]}for(n in o)if(o[n]===t.pid){for(a=0;a<e.length;a++)if(e[a].id===n)return e[a]}var i=d.rejoin&&d.rejoin.sessions||[];for(a=0;a<i.length;a++)if(i[a].pid===t.pid){for(r=0;r<e.length;r++)if(e[r].id===i[a].accountId)return e[r]}return e.length===1?e[0]:null}k&&(k.title=function(t){var e=D(t);return e?e.displayName||e.username||"PID #"+t.pid:t.in_game&&t.username?t.username:"PID #"+t.pid},k.subtitle=function(t){var e=D(t);return e&&e.username?"@"+e.username+(e.userId?" · ID "+e.userId:""):t.in_game?"In game":"Home screen"},k.avatar=function(t){var e=D(t);return e&&e.avatarUrl?e.avatarUrl:t.in_game&&t.avatar_url?t.avatar_url:""},k.known_user=function(t){var e=D(t);return e?{username:e.username||null,user_id:e.userId||null,avatar_url:e.avatarUrl||null}:t.in_game?{username:t.username==null?null:t.username,user_id:t.user_id==null?null:t.user_id,avatar_url:t.avatar_url==null?null:t.avatar_url}:{username:null,user_id:null,avatar_url:null}});var Y={};async function H(){try{d.accounts=await m("list_roblox_accounts")||[]}catch{d.accounts=[]}try{d.rejoin=await m("get_rejoin_state")}catch{}for(var t=0;t<d.accounts.length;t++){var e=d.accounts[t];if(e&&e.id&&!e.avatarUrl&&!Y[e.id]){Y[e.id]=!0;try{var a=await m("refresh_roblox_account",{accountId:e.id});a&&a.id&&(d.accounts[t]=a)}catch{}}}if(U=0,k&&k.refresh)try{await k.refresh()}catch{}}var dt=["#mc-fab{position:fixed;right:14px;bottom:44px;z-index:2147482000;display:inline-flex;align-items:center;height:26px;padding:0 10px;border-radius:999px;border:1px solid var(--color-border);background:var(--color-bg-elevated);color:var(--color-text-secondary);font:500 11px var(--font-sans);cursor:pointer;}","#mc-fab:hover{color:var(--color-text-primary)}","#mc-ov{position:fixed;inset:0;z-index:2147483000;display:flex;align-items:center;justify-content:center;background:rgba(0,0,0,.55);font-family:var(--font-sans)}","#mc-panel{width:520px;max-width:94vw;max-height:88vh;display:flex;flex-direction:column;border-radius:16px;border:1px solid var(--color-border);background:var(--color-bg-surface);color:var(--color-text-primary);overflow:hidden;font-size:13px}",".mc-head{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:16px 18px 12px;border-bottom:1px solid var(--color-border)}",".mc-title{font-size:15px;font-weight:600;}",".mc-sub{font-size:11px;color:var(--color-text-muted);margin-top:2px}",".mc-x{display:grid;place-items:center;width:26px;height:26px;border-radius:7px;border:0;background:transparent;color:var(--color-text-muted);cursor:pointer;font-size:13px}",".mc-x:hover{background:var(--color-bg-elevated);color:var(--color-text-primary)}",".mc-body{padding:14px 18px 18px;overflow:auto;display:flex;flex-direction:column;gap:12px}",".mc-grid{display:grid;grid-template-columns:88px 1fr;gap:6px 12px;font-size:12px}",".mc-k{color:var(--color-text-muted)}",".mc-v{color:var(--color-text-primary);word-break:break-word}",".mc-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}",".mc-b{border-radius:8px;border:1px solid var(--color-border);background:var(--color-bg-elevated);color:var(--color-text-primary);font:500 12px var(--font-sans);cursor:pointer}",".mc-b{height:30px;padding:0 12px}",".mc-b:hover{border-color:var(--color-text-muted)}",".mc-b:disabled{opacity:.5;cursor:default}",".mc-primary{background:var(--color-text-primary);color:var(--color-bg-base);border-color:transparent}",".mc-primary:hover{filter:brightness(.92)}",".mc-danger{color:var(--color-danger)}",".mc-tog{display:inline-flex;align-items:center;gap:6px;font-size:12px;color:var(--color-text-secondary);cursor:pointer;}",".mc-out{display:flex;flex-direction:column;gap:4px;font-size:12px;line-height:1.45;max-height:220px;overflow:auto}",".mc-line{display:flex;gap:8px;align-items:flex-start;padding:5px 8px;border-radius:7px;background:var(--color-bg-base);border:1px solid var(--color-border)}",".mc-ok{color:var(--color-success)}",".mc-bad{color:var(--color-warning)}",".mc-line span:last-child{color:var(--color-text-primary)}","#mc-settings{margin-top:16px;border:1px solid var(--color-border);border-radius:14px;background:var(--color-bg-surface);padding:16px 18px}",".mc-sec{font-size:10.5px;font-weight:600;text-transform:uppercase;color:var(--color-text-muted);margin-top:2px}",".mc-togs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px 10px}",".mc-sel{border-radius:8px;border:1px solid var(--color-border);background:var(--color-bg-base);color:var(--color-text-primary);outline:none}",".mc-sel{height:30px;padding:0 8px;font:12px var(--font-sans);flex:1;min-width:0}","#mc-hud{position:fixed;right:14px;bottom:80px;z-index:2147482500;width:238px;border-radius:12px;border:1px solid var(--color-border);background:var(--color-bg-surface);color:var(--color-text-primary);font:11px var(--font-sans);overflow:hidden;}",".mc-hud-head{display:flex;align-items:center;justify-content:space-between;padding:7px 10px;border-bottom:1px solid var(--color-border);cursor:grab;font-weight:600;font-size:11px;}",".mc-hud-head:active{cursor:grabbing}",".mc-hud-x{cursor:pointer;color:var(--color-text-muted);}",".mc-hud-x:hover{color:var(--color-text-primary)}",".mc-hud-body{padding:7px 10px;display:flex;flex-direction:column;gap:3px}",".mc-hud-row{display:flex;justify-content:space-between;gap:8px;color:var(--color-text-muted)}",".mc-hud-row b{color:var(--color-text-primary);font-weight:600}",".mc-hud-cli{display:flex;align-items:center;gap:6px;padding-top:4px;margin-top:3px;border-top:1px solid var(--color-border)}",".mc-hud-pid{flex:1}",".mc-hud-val{color:var(--color-text-muted)}",".mc-hud-sub{color:var(--color-text-muted);padding-left:12px}",".mc-hud-dot{width:6px;height:6px;border-radius:50%;flex-shrink:0}",".mc-hud-dot.on{background:var(--color-success)}",".mc-hud-dot.off{background:var(--color-warning)}",".mc-hud-empty{color:var(--color-text-muted);padding:2px 0}"].join(`
`);function N(){if(!document.getElementById("mc-style")){var t=document.createElement("style");t.id="mc-style",t.textContent=dt,(document.head||document.documentElement).appendChild(t)}}function G(){return'<div class="mc-head"><div><div class="mc-title">Madium Crack</div><div class="mc-sub">v'+M(y)+' · made by Ezur746</div></div><button class="mc-x" data-mc="close" aria-label="Close">✕</button></div><div class="mc-body"><div class="mc-grid"><div class="mc-k">Crack</div><div class="mc-v" data-mc="v-crack">v'+M(y)+'</div><div class="mc-k">Madium</div><div class="mc-v" data-mc="v-madium">…</div><div class="mc-k">Roblox</div><div class="mc-v" data-mc="v-roblox">…</div><div class="mc-k">Clients</div><div class="mc-v" data-mc="v-clients">…</div><div class="mc-k">Auto-patch</div><div class="mc-v" data-mc="v-watch">…</div><div class="mc-k">Blocker</div><div class="mc-v" data-mc="v-block">…</div></div><div class="mc-row"><button class="mc-b mc-primary" data-mc="diag">Diagnose</button><button class="mc-b" data-mc="upd">Check for update</button><button class="mc-b" data-mc="log">Changelog</button><button class="mc-b" data-mc="logs">Logs</button></div><div class="mc-row"><label class="mc-tog"><input type="checkbox" data-mc="auto"><span>Auto-update</span></label><button class="mc-b mc-danger" data-mc="restore">Restore original</button><button class="mc-b mc-danger" data-mc="uninstall">Uninstall</button></div><div class="mc-sec">Crack extras</div><div class="mc-togs"><label class="mc-tog"><input type="checkbox" data-mc="t-block"><span>Block Roblox updates</span></label><label class="mc-tog"><input type="checkbox" data-mc="t-autorepair"><span>Auto-repair Roblox</span></label><label class="mc-tog"><input type="checkbox" data-mc="t-autorestart"><span>Auto-restart Madium</span></label><label class="mc-tog"><input type="checkbox" data-mc="t-stats"><span>Stats HUD</span></label></div><div class="mc-row"><button class="mc-b" data-mc="clip">Record clip</button><select class="mc-sel" style="max-width:84px" data-mc="clipsec"><option value="15">15s</option><option value="30">30s</option><option value="60">60s</option></select><button class="mc-b" data-mc="clips">Clips folder</button></div><div class="mc-out" data-mc="out"></div></div>'}function mt(t){try{m("plugin:opener|open_url",{url:t})}catch{}}async function P(){try{var t=await m("hub_fetch",{url:st}),e=JSON.parse(t);return d.latest=e,e}catch{return null}}function W(t){return t=Math.max(0,Math.round(t)),t<60?t+"s":t<3600?Math.round(t/60)+"m":(t/3600).toFixed(1)+"h"}async function T(){var t=document.querySelectorAll('[data-mc="v-watch"]');if(t.length){var e=null;try{e=JSON.parse(await E("Config\\crack-watch.json"))}catch{}var a=Date.now()/1e3,r,n="mc-bad";if(e&&e.ts){var o=a-Number(e.ts);o<45?(r="running · checked "+W(o)+" ago"+(e.version?" · v"+e.version:""),n="mc-ok"):r="not running · last check "+W(o)+" ago"}else r="no heartbeat yet";for(var i=0;i<t.length;i++)t[i].textContent=r,t[i].className="mc-v "+n}}async function X(t){var e=null,a=null,r=[],n;try{e=await m("get_madium_release")}catch{}try{a=await m("inspect_install_health",{path:null})}catch{}try{r=await m("get_roblox_instances")||[]}catch{}if(d.release=e,d.health=a,d.instances=r,!!t){var o=function(C,J){var I=t.querySelector('[data-mc="'+C+'"]');I&&(I.textContent=J)},i=e&&e.Versions&&e.Versions.Software?e.Versions.Software:"?",u=e&&e.Versions&&e.Versions.FileVersion?e.Versions.FileVersion:"",s=a&&a.install&&a.install.file_version||"",p=a&&a.install?!!a.install.patched:!1,c=0;for(n=0;n<r.length;n++)r[n].attached&&c++;o("v-madium",i),o("v-roblox",(s||u||"?")+(p?" · patched":" · not patched")+(u&&s&&s!==u?" · Madium supports "+u:"")),o("v-clients",c+" attached / "+r.length+" running");var l=function(C,J){var I=t.querySelector('[data-mc="'+C+'"]');I&&(I.checked=!!J)};l("auto",x["crack.auto_update"]!==!1),l("t-stats",x["crack.stats_overlay"]===!0),l("t-block",x["crack.block_updates"]!==!1),l("t-autorepair",x["crack.auto_repair"]!==!1),l("t-autorestart",x["crack.auto_restart"]!==!1);var v=x["crack.roblox_blocked"],g=x["crack.roblox_missing"],f=x["crack.app_pending"];o("v-block",x["crack.block_updates"]===!1?"off":f?"paused · Madium "+f+" update pending":g&&g.supported?"missing "+g.supported:v&&v.version?"on · blocked "+v.version:"on");var V=t.querySelector('[data-mc="clipsec"]');V&&(V.value=String(Number(x["crack.clip_seconds"])||15)),T()}}async function pt(){var t=null,e=null,a=[],r;try{t=await m("get_madium_release")}catch{}try{e=await m("inspect_install_health",{path:null})}catch{}try{a=await m("list_installed_versions")||[]}catch{}var n=t&&t.Versions?t.Versions.FileVersion:null;if(n){for(r=0;r<a.length;r++)if(a[r]&&a[r].path&&a[r].file_version===n)return a[r].path;return e&&e.install&&e.install.valid&&e.install.path&&e.install.file_version===n?e.install.path:null}if(e&&e.install&&e.install.valid&&e.install.path)return e.install.path;for(r=0;r<a.length;r++)if(a[r]&&a[r].path)return a[r].path;return null}async function K(t){var e=t.log;e("Closing Roblox…");try{await m("kill_roblox")}catch{}await w(900),e("Checking the Roblox install…");var a=null,r=[],n;try{a=await m("get_madium_release")}catch{}var o=a&&a.Versions?a.Versions.FileVersion:null;if(a&&a.Versions&&a.Versions.Software&&S(a.Versions.Software,"__MADIUM_VER__")>0){e("This crack is for Madium __MADIUM_VER__. Madium "+a.Versions.Software+" is out, so Roblox was not changed.","mc-bad");return}if(x["crack.app_pending"]){e("Your Madium app is still older than this crack (for Madium __MADIUM_VER__). Open Madium and update it first, then repair Roblox from Madium → Versions.","mc-bad");return}var i=await pt();if(!i){e("Looking for Roblox…");try{var u=await m("detect_roblox_install",{launcher:"roblox"});u&&u.valid&&(!o||!u.file_version||u.file_version===o)&&(i=u.path)}catch{}}if(!i){e("Roblox build "+(o||"supported")+" is missing. Downloading it…");try{await b.set_value("crack.block_pause",Math.floor(Date.now()/1e3)+600)}catch{}e("Pausing the Roblox update block for the download…"),await w(6500);try{await m("download_roblox_version",{version:a&&a.Versions?a.Versions.Roblox:o,launcher:"roblox"})}catch(s){e("Download failed: "+s,"mc-bad")}try{await m("install_roblox_client",{launcher:"roblox"})}catch(s){e("Install failed: "+s,"mc-bad")}try{await b.set_value("crack.block_pause",0)}catch{}try{r=await m("list_installed_versions")||[]}catch{}for(n=0;n<r.length;n++)if(r[n]&&r[n].path&&(r[n].file_version===o||a&&a.Versions&&r[n].version===a.Versions.Roblox)){i=r[n].path;break}}if(!i)throw new Error("Roblox install not found. Open Madium → Versions and install Roblox first.");e("Installing Madium files into "+i+"…"),await m("patch_roblox_install",{path:i}),e("Launching Roblox…"),await m("launch_roblox_install",{path:i}),e("Done. Roblox is patched and starting.","mc-ok"),_&&_.success("Repair done",{message:"Roblox is patched and starting."})}async function $(t){var e=t.log,a=d.release,r=d.health,n=d.instances||[],o;try{a=await m("get_madium_release")}catch{}try{r=await m("inspect_install_health",{path:null})}catch{}try{n=await m("get_roblox_instances")||[]}catch{}var i=0,u=function(f,V){f||i++,e(V,f?"mc-ok":"mc-bad")};u(!!(r&&r.install&&r.install.valid),r&&r.install&&r.install.valid?"Madium install: "+r.install.path:"Madium install not found"),r&&r.checks&&r.checks.forEach(function(f){u(!!f.passed,(f.label||f.id||"check")+(f.passed?"":f.detail?" — "+f.detail:""))});var s=0;for(o=0;o<n.length;o++)n[o].attached&&s++;u(n.length===0||s>0,n.length===0?"No Roblox client is running":s+" of "+n.length+" Roblox client(s) attached"),n.length>s&&e("A Roblox client is running but not attached. Close it and open Roblox again from Madium.","mc-bad");var p=a&&a.Versions?a.Versions.FileVersion:null,c=r&&r.install?r.install.file_version:null;p&&c&&u(c===p,"Roblox build "+c+(c===p?" matches Madium "+(a.Versions.Software||""):" — Madium supports "+p)),p&&!c&&e("Roblox build "+p+" is missing. Open Madium → Versions → Install or repair.","mc-bad");var l=null;try{l=await m("get_running_roblox_version")}catch{}l&&e("Running Roblox: "+(typeof l=="string"?l:l.version||l.id||JSON.stringify(l)));var v=await P();if(v&&v.version){var g=S(v.version,y)>0;u(!g,"Crack v"+y+(g?" — v"+v.version+" is available":" is the latest"))}else e("Could not check GitHub for crack updates.");e(i?i+" thing(s) need attention.":"Everything looks good.",i?"mc-bad":"mc-ok")}async function Q(t){var e=t.log;e("Checking GitHub for a new crack version…");var a=await P(),r=a&&a.version?String(a.version):null;if(!r){e("The app could not reach GitHub. Asking the auto-patch…");try{await b.set_value("crack.update_check_requested",Date.now())}catch{}for(var n=0;n<12;n++){await w(2e3);var o=null;try{o=JSON.parse(await E("Config\\crack-watch.json"))}catch{}if(o&&o.latest&&Number(o.latest_ts||0)*1e3>=Date.now()-6e4){r=String(o.latest);break}}}if(!r){e("Could not reach GitHub. Try again later.","mc-bad");return}if(S(r,y)>0){e("New version v"+r+" is out! You have v"+y+".","mc-ok");var i=document.createElement("button");i.className="mc-b mc-primary",i.textContent="Update now",i.onclick=function(){O?O(function(){return Z(t,r)}):Z(t,r)},t.out.appendChild(i);var u=document.createElement("button");u.className="mc-b",u.textContent="Open download page",u.onclick=function(){mt(q+"/releases/latest")},t.out.appendChild(u)}else e("You are on the latest version (v"+y+").","mc-ok")}async function Z(t,e){t.log("Asking the auto-patch to update to v"+e+"…");try{await b.set_value("crack.update_requested",Date.now())}catch(u){t.log("Could not save the request: "+u,"mc-bad");return}t.log("Downloading v"+e+"… the auto-patch re-patches Madium when it finishes.");for(var a=0;a<45;a++){await w(2e3);var r=null;try{r=await E("AutoPatch\\crack_version.json")}catch{}var n=null;try{n=r?JSON.parse(r).version:null}catch{}if(n&&S(n,e)>=0){t.log("Updated to v"+n+". Restarting Madium…","mc-ok");var o=document.querySelector("#mc-panel .mc-sub");o&&(o.textContent="v"+n+" · made by Ezur746");var i=document.querySelector('#mc-panel [data-mc="v-crack"]');i&&(i.textContent="v"+n);return}}t.log("The update is still running in the background. Restart Madium in a minute to see the new version.","mc-bad")}async function vt(t){var e=null,a=null;try{e=await m("hub_fetch",{url:q.replace("github.com","api.github.com/repos")+"/releases/latest"})}catch{}try{a=JSON.parse(e).body}catch{}if(!a){t.log("Could not load the changelog from GitHub. You are on v"+y+".","mc-bad");return}a.split(`
`).forEach(function(r){r=r.trim(),r&&t.log(r.replace(/^-\s*/,""),r.indexOf("Madium Crack")===0?"mc-ok":"")})}function ft(t){try{b&&b.set_value&&b.set_value("crack.auto_update",!!t)}catch{}}async function ht(t){t.log("Asking AutoPatch to restore the original Madium.exe…");try{await b.set_value("crack.restore_requested",Date.now())}catch(e){t.log("Could not save the request: "+e,"mc-bad");return}setTimeout(function(){try{b.set_value("crack.restore_requested",0)}catch{}},2e4),t.log("Done. Madium.exe will be restored in a few seconds. Restart Madium after that.","mc-ok")}async function gt(t){var e=null;try{e=await m("inspect_install_health",{path:null})}catch{}var a=e&&e.install?e.install.path:null;if(a)try{await m("unpatch_roblox_install",{path:a}),t.log("Roblox files restored.","mc-ok")}catch(r){t.log("Roblox restore failed: "+r,"mc-bad")}try{await b.set_value("crack.uninstall_requested",Date.now())}catch(r){t.log("Could not save the request: "+r,"mc-bad");return}setTimeout(function(){try{b.set_value("crack.uninstall_requested",0)}catch{}},2e4),t.log("Madium.exe will be restored and the auto-patch task removed in a few seconds.","mc-ok")}function bt(t){return t=Number(t)||0,t>=1024?(t/1024).toFixed(1)+" GB":Math.round(t)+" MB"}function xt(t){if(t=Math.max(0,Math.round(t)),t<60)return t+"s";var e=Math.floor(t/60);return e<60?e+"m":Math.floor(e/60)+"h "+e%60+"m"}function tt(){return x["crack.stats_overlay"]===!0}function yt(){try{return JSON.parse(localStorage.getItem("madium.crack.hud")||"null")}catch{return null}}function _t(t,e){try{localStorage.setItem("madium.crack.hud",JSON.stringify({x:t,y:e}))}catch{}}function kt(){if(!(!h||!h.el)){var t=h.el.querySelector('[data-hud="body"]');if(t){var e=h.data||[],a,r=0,n="";for(a=0;a<e.length;a++)e[a]&&e[a].attached&&r++;n+='<div class="mc-hud-row"><span>Clients</span><b>'+r+" / "+e.length+"</b></div>";var o=h.stats;if(o&&o.at&&Date.now()/1e3-(o.tel_ts||o.at)<180){var i=o.fps!=null?Math.round(o.fps):"—",u=o.ping!=null?Math.round(o.ping)+" ms":"—";o.fps_min!=null&&(i+=" · min "+Math.round(o.fps_min)),o.ping_max!=null&&(u+=" · max "+Math.round(o.ping_max)),n+='<div class="mc-hud-row"><span>FPS</span><b>'+i+'</b></div><div class="mc-hud-row"><span>Ping</span><b>'+u+"</b></div>",o.gpu!=null&&(n+='<div class="mc-hud-row"><span>GPU</span><b>'+Math.round(o.gpu*10)/10+" ms</b></div>")}for(a=0;a<e.length;a++){var s=e[a]||{},p=Number(s.start_time)||0,c=p>1e12?p:p>1e9?p*1e3:0,l=c&&c<Date.now()?xt((Date.now()-c)/1e3):"";n+='<div class="mc-hud-cli"><span class="mc-hud-dot '+(s.attached?"on":"off")+'"></span><span class="mc-hud-pid">PID '+M(s.pid)+'</span><span class="mc-hud-val">'+bt(s.memory_mb||0)+(s.cpu_percent!=null?" · "+Number(s.cpu_percent).toFixed(1)+"%":"")+"</span></div>",(s.in_game||l)&&(n+='<div class="mc-hud-sub">'+(s.in_game?"In game":"Home")+(l?" · "+l:"")+"</div>")}e.length||(n+='<div class="mc-hud-empty">No Roblox client running</div>'),t.innerHTML=n}}}async function et(){if(!tt()){R();return}var t=[],e=null;try{t=await m("get_roblox_instances")||[]}catch{}try{e=JSON.parse(await E("Config/crack-stats.json"))}catch{}h.data=t,h.stats=e,kt()}function wt(t){var e=t.querySelector('[data-hud="drag"]');e&&e.addEventListener("mousedown",function(a){if(!(a.target&&a.target.getAttribute&&a.target.getAttribute("data-hud")==="close")){a.preventDefault();var r=t.getBoundingClientRect(),n=a.clientX-r.left,o=a.clientY-r.top,i=function(s){var p=Math.max(0,Math.min(window.innerWidth-60,s.clientX-n)),c=Math.max(0,Math.min(window.innerHeight-30,s.clientY-o));t.style.left=p+"px",t.style.top=c+"px",t.style.right="auto",t.style.bottom="auto"},u=function(){document.removeEventListener("mousemove",i),document.removeEventListener("mouseup",u);var s=t.getBoundingClientRect();_t(Math.round(s.left),Math.round(s.top))};document.addEventListener("mousemove",i),document.addEventListener("mouseup",u)}})}function j(){if(h&&!(h.el&&document.body.contains(h.el))){N();var t=document.createElement("div");t.id="mc-hud",t.innerHTML='<div class="mc-hud-head" data-hud="drag"><span>Stats v'+M(y)+'</span><span class="mc-hud-x" data-hud="close">✕</span></div><div class="mc-hud-body" data-hud="body"></div>',document.body.appendChild(t),h.el=t;var e=yt();e&&typeof e.x=="number"&&(t.style.left=e.x+"px",t.style.top=e.y+"px",t.style.right="auto",t.style.bottom="auto");var a=t.querySelector('[data-hud="close"]');a&&a.addEventListener("click",function(){try{b.set_value("crack.stats_overlay",!1)}catch{}R()}),wt(t),h.timer||(h.timer=setInterval(et,2e3)),et()}}function R(){h&&(h.timer&&(clearInterval(h.timer),h.timer=0),h.el&&(h.el.remove(),h.el=null))}function at(){tt()?j():R()}var Ct=function(t,e){return window.__TAURI_INTERNALS__.invoke("plugin:fs|write_text_file",e,{headers:{path:encodeURIComponent(t),options:JSON.stringify({baseDir:15})}})},E=async function(t){var e=await m("plugin:fs|read_text_file",{path:t,options:{baseDir:15}}),a=e instanceof ArrayBuffer?new Uint8Array(e):Uint8Array.from(e);return new TextDecoder("utf-8").decode(a)};async function rt(t,e){try{var a=await m("plugin:path|resolve_directory",{directory:15}),r=String(a).replace(/[\\/]+$/,"")+"\\"+e;await m("plugin:opener|open_path",{path:r}),t.log("Opened "+r,"mc-ok")}catch(n){t.log("Could not open "+e+": "+n,"mc-bad")}}async function Mt(t){await rt(t,"Config\\clips")}async function St(t){await rt(t,"AutoPatch")}async function nt(t){var e=null;try{e=await E("AutoPatch\\autopatch.log")}catch{}var a=String(e||"").split(/\r?\n/).filter(function(n){return n.trim()});a.length?a.slice(-12).forEach(function(n){t.log(n.length>220?n.slice(0,220)+"…":n)}):t.log("No auto-patch log yet.","mc-bad");var r=document.createElement("button");r.className="mc-b",r.textContent="Open folder",r.onclick=function(){St(t)},t.out.appendChild(r)}async function ot(t){if(!navigator.mediaDevices||!navigator.mediaDevices.getDisplayMedia||typeof MediaRecorder>"u"){t.log("Screen recording is not available in this window.","mc-bad");return}var e=Number(x["crack.clip_seconds"])||15;t.log("Pick the screen to record. Recording "+e+"s…");var a;try{a=await navigator.mediaDevices.getDisplayMedia({video:!0,audio:!1})}catch{t.log("Screen picker closed.","mc-bad");return}var r=new MediaRecorder(a),n=t.root.querySelector('[data-mc="clip"]'),o=[];r.ondataavailable=function(l){l.data&&l.data.size&&o.push(l.data)};var i=new Promise(function(l){r.onstop=l});A=r,n&&(n.textContent="Stop"),r.start(),await Promise.race([w(e*1e3),i]);try{r.stop()}catch{}await i,A=null,n&&(n.textContent="Record clip");try{a.getTracks().forEach(function(l){l.stop()})}catch{}var u=new Blob(o,{type:r.mimeType||"video/webm"}),s=new Uint8Array(await u.arrayBuffer());if(!s.length){t.log("The clip was empty. Try again.","mc-bad");return}var p=new Date,c="Config/clips/clip-"+p.getFullYear()+("0"+(p.getMonth()+1)).slice(-2)+("0"+p.getDate()).slice(-2)+"-"+("0"+p.getHours()).slice(-2)+("0"+p.getMinutes()).slice(-2)+("0"+p.getSeconds()).slice(-2)+".webm";await Ct(c,s),t.log("Clip saved: "+c+" ("+Math.round(s.length/1024)+" KB).","mc-ok"),_&&_.success("Clip saved",{message:c})}function it(t){var e=function(c){return t.querySelector('[data-mc="'+c+'"]')},a=e("out"),r={root:t,out:a,log:function(c,l){if(a){var v=document.createElement("div");v.className="mc-line "+(l||"");var g=l==="mc-ok"?"✓":l==="mc-bad"?"✗":"•";v.innerHTML="<span>"+g+"</span><span>"+M(c)+"</span>",a.appendChild(v),a.scrollTop=a.scrollHeight;var f=t.querySelector(".mc-body");f&&(f.scrollTop=f.scrollHeight)}}},n=async function(c){if(!d.busy){d.busy=!0;var l=t.querySelectorAll("button.mc-b"),v;for(v=0;v<l.length;v++)l[v].getAttribute("data-mc")!=="clip"&&(l[v].disabled=!0);a&&(a.innerHTML="");try{await c(r)}catch(g){r.log(String(g&&g.message?g.message:g),"mc-bad")}for(d.busy=!1,v=0;v<l.length;v++)l[v].disabled=!1;X(t)}};O=n;var o=function(c,l){c.addEventListener("click",function(){if(c.getAttribute("data-armed")==="1"){c.removeAttribute("data-armed"),c.textContent=c.getAttribute("data-label")||c.textContent,n(l);return}c.setAttribute("data-armed","1"),c.setAttribute("data-label",c.textContent),c.textContent="Click again to confirm",setTimeout(function(){c.getAttribute("data-armed")==="1"&&(c.removeAttribute("data-armed"),c.textContent=c.getAttribute("data-label")||c.textContent)},4e3)})},i=function(c,l,v){var g=e(c);g&&g.addEventListener(l,function(){v(g)})};i("diag","click",function(){n($)}),i("upd","click",function(){n(Q)}),i("log","click",function(){a&&(a.innerHTML=""),vt(r)}),i("logs","click",function(){a&&(a.innerHTML=""),nt(r)});var u=e("restore");u&&o(u,ht);var s=e("uninstall");s&&o(s,gt),i("auto","change",function(c){ft(c.checked)});var p=function(c,l,v){i(c,"change",function(g){try{b.set_value(l,g.checked)}catch{}v&&v(g.checked)})};p("t-stats","crack.stats_overlay",function(c){c?j():R()}),p("t-block","crack.block_updates"),p("t-autorepair","crack.auto_repair"),p("t-autorestart","crack.auto_restart"),i("clip","click",function(){if(A){try{A.stop()}catch{}return}n(ot)}),i("clips","click",function(){n(Mt)}),i("clipsec","change",function(c){try{b.set_value("crack.clip_seconds",Number(c.value)||15)}catch{}}),X(t)}function B(){if(!document.getElementById("mc-ov")){N();var t=document.createElement("div");t.id="mc-ov";var e=document.createElement("div");e.id="mc-panel",e.innerHTML=G(),t.appendChild(e),document.body.appendChild(t),t.addEventListener("click",function(r){r.target===t&&z()});var a=e.querySelector('[data-mc="close"]');a&&(a.onclick=z),it(e)}}function z(){var t=document.getElementById("mc-ov");t&&t.remove()}document.addEventListener("click",function(t){var e=t.target;e&&e.closest&&e.closest("#madium-crack-btn")&&(t.preventDefault(),t.stopPropagation(),B())},!0);function F(){var t=document.getElementById("madium-crack-btn"),e=document.getElementById("mc-fab");if(t){e&&e.remove();var a="Crack"+(d.newer?" •":"");t.textContent!==a&&(t.textContent=a),t.title=d.newer?"Madium Crack · v"+d.newer+" is out":"Madium Crack";return}e||(N(),e=document.createElement("button"),e.id="mc-fab",e.onclick=B,document.body.appendChild(e));var r="Crack"+(d.newer?" •":"");e.textContent!==r&&(e.textContent=r),e.title=d.newer?"Madium Crack · v"+d.newer+" is out":"Madium Crack"}L&&!L.some(function(t){return t.id==="crack"})&&L.push({id:"crack",label:"Crack",icon:"sparkles",settings:[]});function ct(){var t=document.querySelector(".settings-scroll"),e=document.querySelector("nav button[data-glide-active]"),a=!!(t&&e&&e.textContent.trim()==="Crack"),r=document.getElementById("mc-settings");if(!a){r&&r.remove();return}var n=t.firstElementChild;if(n&&!(r&&r.parentElement===n)){r&&r.remove();var o=document.createElement("div");o.id="mc-settings",o.innerHTML=G();var i=o.querySelector('[data-mc="close"]');i&&(i.style.display="none"),n.appendChild(o),it(o)}}async function lt(){var t=x["crack.roblox_missing"];if(!(!t||!t.supported||x["crack.auto_repair"]===!1||d.busy)&&!(Date.now()-(Number(x["crack.auto_repair_last"])||0)<18e5)){d.busy=!0;try{await b.set_value("crack.auto_repair_last",Date.now())}catch{}_&&_.warning("Roblox build missing",{message:"Auto-repair is fixing it…"});try{await K({log:function(){}})}catch(e){_&&_.error("Auto-repair failed",{message:String(e)})}d.busy=!1}}async function Rt(){await w(5e3);var t=await P();t&&t.version&&S(t.version,y)>0&&(d.newer=t.version,F(),_&&_.info("Crack v"+t.version+" is out",{message:"You have v"+y+". Open the Crack panel to update."}))}if(window.__madiumCrack={version:y,open:B,close:z,repair:K,diagnose:$,checkUpdate:Q,refresh:H,hud:j,hudOff:R,recordClip:ot,autoRepair:lt,watchTick:T,showLog:nt},b&&b.subscribe)try{b.subscribe(function(t){x=t||{},at()})}catch{}N(),H(),at(),Rt(),F(),ct(),T(),setInterval(F,2e3),setInterval(ct,400),setInterval(H,2e4),setInterval(lt,15e3),setInterval(T,4e3)})();'''


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def hex_bytes(spec):
    out = bytearray()
    for tok in spec.split():
        out.append(None if tok == "??" else int(tok, 16))
    return bytes(out)


def pattern_regex(spec):
    parts = []
    for tok in spec.split():
        parts.append(b"." if tok == "??" else re.escape(bytes([int(tok, 16)])))
    return re.compile(b"".join(parts), re.DOTALL)


def parse_sections(data):
    if len(data) < 0x40 or data[:2] != b"MZ":
        return None
    e_lfanew = struct.unpack_from("<I", data, 0x3C)[0]
    if e_lfanew + 0x18 > len(data) or data[e_lfanew:e_lfanew + 4] != b"PE\0\0":
        return None
    nsec = struct.unpack_from("<H", data, e_lfanew + 6)[0]
    opt_size = struct.unpack_from("<H", data, e_lfanew + 20)[0]
    sec_off = e_lfanew + 24 + opt_size
    sections = []
    for i in range(nsec):
        p = sec_off + i * 40
        if p + 40 > len(data):
            return None
        name = data[p:p + 8].rstrip(b"\0")
        vsize, vaddr, rsize, roff = struct.unpack_from("<IIII", data, p + 8)
        sections.append((name, vaddr, max(vsize, rsize), roff, rsize))
    return sections


def image_base(data):
    e = struct.unpack_from("<I", data, 0x3C)[0]
    opt = e + 24
    magic = struct.unpack_from("<H", data, opt)[0]
    if magic == 0x20B:
        return struct.unpack_from("<Q", data, opt + 0x18)[0]
    return struct.unpack_from("<I", data, opt + 0x1C)[0]


def rva_to_off(sections, rva):
    for name, vaddr, span, roff, rsize in sections:
        if vaddr <= rva < vaddr + span:
            off = rva - vaddr + roff
            if off < roff + rsize:
                return off
    return None


def off_to_rva(sections, off):
    for name, vaddr, span, roff, rsize in sections:
        if roff <= off < roff + rsize:
            return off - roff + vaddr
    return None


def find_patch_a(data):
    return [m.start() for m in pattern_regex(PATCH_A_PATTERN).finditer(data)]


def find_patch_b(data, off_a):
    start = max(0, off_a - 0x2000)
    window = data[start:off_a]
    cands = []
    for m in re.finditer(re.escape(bytes.fromhex("4883f8ff0f84")), window):
        pos = start + m.start()
        rel = struct.unpack_from("<i", data, pos + 6)[0]
        tgt = pos + 10 + rel
        if pos < tgt < pos + 0x1000:
            cands.append(pos)
    return cands[0] if len(cands) == 1 else None


def find_patch_a2(data):
    return [m.start() for m in pattern_regex(PATCH_A2_PATTERN).finditer(data)]


def find_patch_b2(data, off_a):
    start = max(0, off_a - 0x2000)
    window = data[start:off_a]
    for m in pattern_regex(PATCH_B2_PATTERN).finditer(window):
        pos = start + m.start()
        je = pos + 8
        rel = struct.unpack_from("<i", data, je + 2)[0]
        tgt = je + 6 + rel
        if pos < tgt < pos + 0x1000:
            return pos
    return None


def find_patch_c(data, sections):
    idx = data.find(b"LicenseStatus")
    if idx < 0:
        return None
    str_rva = off_to_rva(sections, idx)
    if str_rva is None:
        return None
    text = [s for s in sections if s[0].startswith(b".text")]
    if not text:
        return None
    _, tvaddr, _, troff, trsize = text[0]
    tb = data[troff:troff + trsize]
    refs = []
    for i in range(len(tb) - 7):
        if tb[i] in (0x48, 0x4C, 0x49, 0x4D) and tb[i + 1] == 0x8D and (tb[i + 2] & 0xC7) == 0x05:
            disp = struct.unpack_from("<i", tb, i + 3)[0]
            if tvaddr + i + 7 + disp == str_rva:
                refs.append(tvaddr + i)
    for ref in refs:
        ro = rva_to_off(sections, ref)
        if ro is None:
            continue
        wstart = max(0, ro - 0x100)
        wend = min(len(data), ro + 0x200)
        win = data[wstart:wend]
        edits = []
        ok = True
        for pat_hex, rep_hex in PATCH_C_PATTERNS:
            pat = bytes.fromhex(pat_hex.replace(" ", ""))
            hits = [wstart + m.start() for m in re.finditer(re.escape(pat), win)]
            if len(hits) != 1:
                ok = False
                break
            edits.append((hits[0], pat, bytes.fromhex(rep_hex.replace(" ", ""))))
        if ok:
            return edits
    return None


def is_patched(data):
    if hex_bytes(PATCH_A_REPLACEMENT) in data:
        return True
    if hex_bytes(PATCH_A2_REPLACEMENT) in data:
        return True
    sections = parse_sections(data)
    if sections is None:
        return False
    idx = data.find(b"LicenseStatus")
    if idx < 0:
        return False
    str_rva = off_to_rva(sections, idx)
    if str_rva is None:
        return False
    text = [s for s in sections if s[0].startswith(b".text")]
    if not text:
        return False
    _, tvaddr, _, troff, trsize = text[0]
    tb = data[troff:troff + trsize]
    for i in range(len(tb) - 7):
        if tb[i] in (0x48, 0x4C, 0x49, 0x4D) and tb[i + 1] == 0x8D and (tb[i + 2] & 0xC7) == 0x05:
            disp = struct.unpack_from("<i", tb, i + 3)[0]
            if tvaddr + i + 7 + disp == str_rva:
                ro = rva_to_off(sections, tvaddr + i)
                if ro is None:
                    continue
                win = data[max(0, ro - 0x100):ro + 0x200]
                if bytes.fromhex("448a4e28") not in win and bytes.fromhex("41b10190") in win:
                    return True
    return False


def build_patched(data):
    """Apply the license patch. Returns (patched_bytes, method) or (None, reason)."""
    sections = parse_sections(data)
    if sections is None:
        return None, "not a valid PE"
    hits = find_patch_a(data)
    if len(hits) == 1:
        off_a = hits[0]
        rep = hex_bytes(PATCH_A_REPLACEMENT)
        rep = rep + b"\x90" * (61 - len(rep))
        out = bytearray(data)
        out[off_a:off_a + 61] = rep
        off_b = find_patch_b(data, off_a)
        if off_b is not None:
            je = off_b + 4
            rel = struct.unpack_from("<i", data, je + 2)[0]
            tgt = je + 6 + rel
            new_rel = tgt - (je + 5)
            out[je:je + 6] = b"\xe9" + struct.pack("<i", new_rel) + b"\x90"
        return bytes(out), "A" + ("+B" if off_b is not None else "")
    hits2 = find_patch_a2(data)
    if len(hits2) == 1:
        off_a = hits2[0]
        rep_bytes = hex_bytes(PATCH_A2_REPLACEMENT)
        rep_bytes = rep_bytes + b"\x90" * (PATCH_A2_LEN - len(rep_bytes))
        out = bytearray(data)
        out[off_a:off_a + PATCH_A2_LEN] = rep_bytes
        off_b = find_patch_b2(data, off_a)
        if off_b is not None:
            je = off_b + 8
            rel = struct.unpack_from("<i", data, je + 2)[0]
            tgt = je + 6 + rel
            new_rel = tgt - (je + 5)
            out[je:je + 6] = b"\xe9" + struct.pack("<i", new_rel) + b"\x90"
        return bytes(out), "A2" + ("+B" if off_b is not None else "")
    edits = find_patch_c(data, sections)
    if edits:
        out = bytearray(data)
        for off, pat, rep in edits:
            out[off:off + len(pat)] = rep
        return bytes(out), "C"
    return None, "no patch pattern matched (A hits=%d, A2 hits=%d)" % (len(hits), len(hits2))


ASSET_PATH_RE = re.compile(rb"/_app/immutable/[A-Za-z0-9_./-]+\.js")
TEXT_MARKERS = ('p()("Account active")', 'p()("Active")', 'l(I,e(re).base)', 'p()("Lifetime")', BRAND_TEXT)
RE_ACCOUNT_ACTIVE = re.compile(r'\(\s*"Account active"\s*\)')
RE_ACTIVE = re.compile(r'\(\s*"Active"\s*\)')
RE_PAUSED = re.compile(r'\(\s*"Paused"\s*\)')
RE_BRAND_FALLBACK = re.compile(r'\b\w+\(\w+,\w+\(\w+\)\.base\)')
RE_CRACK_TEXT = re.compile(r'crack v\d+(?:\.\d+)*')
RE_MADIUM_TEXT = re.compile(r'Madium \d+(?:\.\d+)+')
RE_FALLBACK_VER = re.compile(r'\?\?"\d+(?:\.\d+)+\"')
RE_STATUS_TEMPLATE = re.compile(r'(<footer class="statusbar[^\']*?)(</footer>)')
RE_STATUS_TPL_VAR = re.compile(r'(\w+)=v\(\'<footer class="statusbar')
RE_TITLE_TPL_VAR = re.compile(r'(\w+)=v\(\'<main class="app-shell')
RE_RELEASE_MODULE = re.compile(r'\b\w+=(\w+)\.release\b')
RE_STORE_GET = re.compile(r'(\w+)\(\w+,"\$release",\w+\)')


def _active_is_account(text, pos):
    """True when the "Active" string is the account status, not the track toggle next to "Paused"."""
    return not RE_PAUSED.search(text[pos:pos + 60])


def _entry_for_path(data, sections, ib, path_bytes, idx):
    path_rva = off_to_rva(sections, idx)
    if path_rva is None:
        return None
    needle = struct.pack("<QQ", ib + path_rva, len(path_bytes))
    t = data.find(needle)
    if t < 0:
        return None
    # next 16-byte entry is the data entry
    va, ln = struct.unpack_from("<QQ", data, t + 16)
    rva = va - ib
    off = rva_to_off(sections, rva)
    if off is None:
        return None
    return t + 16, off, ln


def _find_asset_entry(data, sections, ib):
    """Return (table_entry_off, data_off, data_len) for ASSET_PATH."""
    path_bytes = ASSET_PATH.encode()
    idx = data.find(path_bytes)
    if idx < 0:
        return None
    return _entry_for_path(data, sections, ib, path_bytes, idx)


def _find_text_asset(data, sections, ib):
    """Find the frontend asset that holds the account text, whatever its hashed name is."""
    seen = set()
    for m in ASSET_PATH_RE.finditer(data):
        path_bytes = m.group(0)
        if path_bytes in seen:
            continue
        seen.add(path_bytes)
        ent = _entry_for_path(data, sections, ib, path_bytes, m.start())
        if ent is None:
            continue
        entry_off, off, ln = ent
        try:
            js = brotli.decompress(data[off:off + ln]).decode("utf-8")
        except Exception:
            continue
        if any(mk in js for mk in TEXT_MARKERS):
            return entry_off, off, ln, js
    return None


def _read_asset(data):
    sections = parse_sections(data)
    if sections is None:
        return None, "not a valid PE"
    ib = image_base(data)
    ent = _find_asset_entry(data, sections, ib)
    if ent is not None:
        entry_off, off, ln = ent
        try:
            js = brotli.decompress(data[off:off + ln]).decode("utf-8")
        except Exception:
            js = None
        if js is not None and any(mk in js for mk in TEXT_MARKERS):
            return (entry_off, off, ln, js), None
    a = _find_text_asset(data, sections, ib)
    if a is not None:
        return a, None
    if ent is None:
        return None, "frontend asset not found"
    entry_off, off, ln = ent
    try:
        js = brotli.decompress(data[off:off + ln])
    except Exception as e:
        return None, "asset decompress failed: %s" % e
    return (entry_off, off, ln, js.decode("utf-8")), None


def has_lifetime_text(data):
    a, _ = _read_asset(data)
    if a is None:
        return False
    text = a[3]
    if '("Lifetime")' not in text:
        return False
    if RE_ACCOUNT_ACTIVE.search(text):
        return False
    for m in RE_ACTIVE.finditer(text):
        if _active_is_account(text, m.end()):
            return False
    return True


def has_brand_text(data):
    a, _ = _read_asset(data)
    if a is None:
        return False
    return BRAND_TEXT in a[3]


def has_version_text(data):
    a, _ = _read_asset(data)
    if a is None:
        return False
    text = a[3]
    return CRACK_TEXT in text and STATUS_SPAN_MARKER in text and TITLE_SPAN_MARKER in text


def app_build(data):
    """Madium app version family of an exe: "4.1.2" (Headless mode frontend), "4.1.1" (151 KB frontend), "4.1.0" (135 KB one)."""
    a, _ = _read_asset(data)
    if a is None:
        return ""
    text = a[3]
    if "Headless mode" in text or "Auto Execute is empty. Put scripts in it first" in text:
        return "4.1.2"
    ln = a[2]
    if ln > 140000:
        return "4.1.1"
    if ln > 100000:
        return "4.1.0"
    return ""


def has_crack_ui(data):
    a, _ = _read_asset(data)
    if a is None:
        return False
    return CRACK_UI_MARKER in a[3]


def _status_span_html():
    return '<span class="%s">%s</span>' % (STATUS_SPAN_CLASS, VERSION_TEXT)


def _title_span_html():
    return '<span class="%s">%s</span>' % (TITLE_SPAN_CLASS, VERSION_TEXT)


def _patch_status_effect(text):
    """Make the status bar version text follow the live Madium version. Returns (text, edits)."""
    rel_m = RE_RELEASE_MODULE.search(text)
    sg_m = RE_STORE_GET.search(text)
    tpl_m = RE_STATUS_TPL_VAR.search(text)
    if not (rel_m and sg_m and tpl_m):
        return text, 0
    tpl = tpl_m.group(1)
    bm = re.search(r'var (\w+)=' + re.escape(tpl) + r'\(\),(\w+)=s\(\1\);', text)
    if not bm:
        return text, 0
    comp = None
    for m in re.finditer(r'function \w+\(\w+,\w+\)\{\w+\(\w+,!0\);', text[:bm.start()]):
        comp = m
    if comp is None:
        return text, 0
    ctx_m = re.search(r'_t\(\w+,"\$[a-z_]+",(\w+)\)', text[comp.end():bm.start()])
    if not ctx_m:
        ctx_m = re.search(r'\w+\(\w+,"\$[a-z_]+",(\w+)\)', text[comp.end():bm.start()])
    if not ctx_m:
        return text, 0
    ctx = ctx_m.group(1)
    win_start = bm.end()
    win = text[win_start:win_start + 4000]
    km = re.search(r'(\w+)=t\((\w+),2\),(\w+)=s\(\1\),(\w+)=t\(\3,2\);', win)
    if not km:
        return text, 0
    btn = km.group(1)
    eff_m = re.search(r'(\w+)\(\(\)=>\{[\w$]\(' + re.escape(btn) + r',"aria-label"', win)
    if not eff_m:
        return text, 0
    eff = eff_m.group(1)
    decl_end = win_start + km.end()
    cm = re.search(r'(\w+)\("click",' + re.escape(btn) + r',\(\)=>\w+\(\w+,!0\)\)', text[decl_end:decl_end + 600])
    if not cm:
        return text, 0
    click_end = decl_end + cm.end()
    rel, sg = rel_m.group(1), sg_m.group(1)
    effect = ',%s(()=>{try{_cv.textContent="%s \u00b7 Madium "+(%s(%s.release,"$release",%s)?.software??"%s")}catch{}})' % (
        eff, CRACK_TEXT, sg, rel, ctx, MADIUM_VERSION_FALLBACK)
    out = text[:decl_end - 1] + ',_cv=t(%s,1);' % btn + text[decl_end:click_end] + effect + text[click_end:]
    return out, 2


def _patch_title_effect(text):
    """Make the titlebar version text follow the live Madium version. Returns (text, edits)."""
    rel_m = RE_RELEASE_MODULE.search(text)
    sg_m = RE_STORE_GET.search(text)
    tpl_m = RE_TITLE_TPL_VAR.search(text)
    if not (rel_m and sg_m and tpl_m):
        return text, 0
    tpl = tpl_m.group(1)
    bm = re.search(r'var (\w+)=' + re.escape(tpl) + r'\(\),(\w+)=s\(\1\),(\w+)=s\(\2\),(\w+)=s\(\3\);', text)
    if not bm:
        return text, 0
    head = bm.group(3)
    comp = None
    for m in re.finditer(r'function \w+\(\w+,\w+\)\{\w+\(\w+,!0\);', text[:bm.start()]):
        comp = m
    if comp is None:
        return text, 0
    ctx_m = re.search(r'_t\(\w+,"\$[a-z_]+",(\w+)\)', text[comp.end():bm.start()])
    if not ctx_m:
        ctx_m = re.search(r'\w+\(\w+,"\$[a-z_]+",(\w+)\)', text[comp.end():bm.start()])
    if not ctx_m:
        return text, 0
    ctx = ctx_m.group(1)
    decl_end = bm.end()
    win = text[decl_end:decl_end + 400]
    nm = re.search(r'(\w+)\(%s\);' % re.escape(head), win)
    if not nm:
        return text, 0
    eff_m = re.search(r'(\w+)\(\w+=>\{[\w$]\(', text[decl_end:decl_end + 4000])
    if not eff_m:
        return text, 0
    eff = eff_m.group(1)
    rel, sg = rel_m.group(1), sg_m.group(1)
    effect = '%s(()=>{try{_tv.textContent="%s \u00b7 Madium "+(%s(%s.release,"$release",%s)?.software??"%s")}catch{}});' % (
        eff, CRACK_TEXT, sg, rel, ctx, MADIUM_VERSION_FALLBACK)
    ins = decl_end + nm.end()
    out = text[:decl_end - 1] + ',_tv=t(%s,2).firstChild;' % head + text[decl_end:ins] + effect + text[ins:]
    return out, 2


def _apply_crack_ui(text):
    """Add or refresh the Crack button, the Crack panel (Repair, Diagnose, updates, changelog) and the
    Clients panel account names. Returns (text, edits)."""
    fa = re.search(r'(\w+)\.known_user\(', text)
    pt = re.search(r'(\w+)\.loading\(', text)
    st = re.search(r'(\w+)\.set_value\(', text)
    sec = None
    for m in re.finditer(r'\w+\(\w+,21,\(\)=>(\w+),\w+=>\w+\.id,', text):
        if "settings-nav-pill" in text[m.end():m.end() + 4000]:
            sec = m
    if not (fa and pt and st and sec):
        return text, 0
    edits = 0
    if RE_SUBTITLE_EXPR.search(text):
        text, n = RE_SUBTITLE_EXPR.subn(lambda m: fa.group(1) + '.subtitle(e(' + m.group(1) + '))', text, count=1)
        edits += n
    js = (CRACK_UI_JS
          .replace("__VERSION__", CRACK_VERSION)
          .replace("__CHANGELOG__", json.dumps(CRACK_CHANGELOG))
          .replace("__FA__", fa.group(1))
          .replace("__PT__", pt.group(1))
          .replace("__SET__", st.group(1))
          .replace("__SECTIONS__", sec.group(1))
          .replace("__MADIUM_VER__", MADIUM_VERSION_FALLBACK))
    if CRACK_UI_MARKER in text:
        head = text.split(CRACK_UI_MARKER)[0].rstrip()
        out = head + "\n" + js
        if out == text:
            return text, edits
        return out, edits + 1
    text = text.rstrip() + "\n" + js
    edits += 1
    return text, edits


def _apply_version_text(text):
    """Add the crack + Madium version text: welcome header + titlebar + status bar + crack UI.
    Returns (text, edits)."""
    edits = 0
    if RE_CRACK_TEXT.search(text):
        found = RE_CRACK_TEXT.findall(text)
        if any(f != CRACK_TEXT for f in found):
            text, n = RE_CRACK_TEXT.subn(CRACK_TEXT, text)
            edits += n
    elif BRAND_TEXT + '"' in text:
        text = text.replace(BRAND_TEXT + '"', BRAND_TEXT + ' \u00b7 ' + CRACK_TEXT + '"', 1)
        edits += 1
    if STATUS_SPAN_MARKER not in text:
        m = RE_STATUS_TEMPLATE.search(text)
        if m:
            text = text[:m.start(2)] + _status_span_html() + text[m.start(2):]
            edits += 1
    if STATUS_EFFECT_MARKER not in text:
        text, n = _patch_status_effect(text)
        edits += n
    if TITLE_SPAN_MARKER not in text:
        drag = TITLE_DRAG_OPEN + '</div>'
        if drag in text:
            text = text.replace(drag, TITLE_DRAG_OPEN + _title_span_html() + '</div>', 1)
            edits += 1
    if TITLE_EFFECT_MARKER not in text:
        text, n = _patch_title_effect(text)
        edits += n
    if CRACK_BTN_MARKER not in text:
        m = RE_STATUS_TEMPLATE.search(text)
        if m:
            text = text[:m.start(2)] + CRACK_BTN_HTML + text[m.start(2):]
            edits += 1
    text, n = _apply_crack_ui(text)
    edits += n
    return text, edits


def apply_text_patches(data, lifetime=True, brand=True, version=True):
    """Rewrite the embedded frontend asset: "Lifetime" account text, "made by Ezur746" brand
    and the crack + Madium version text.

    Exact replacements handle 4.1.0, 4.1.1 and 4.1.2; regex fallbacks keep working when a new version
    renames the minified helpers.
    Returns (new_bytes, info) or (None, reason).
    """
    a, err = _read_asset(data)
    if a is None:
        return None, err
    entry_off, off, ln, text = a
    changed = 0
    if lifetime:
        for old, new in TEXT_REPLACEMENTS:
            n = text.count(old)
            if n:
                text = text.replace(old, new)
                changed += n
        text, n = RE_ACCOUNT_ACTIVE.subn('("Lifetime")', text)
        changed += n
        parts = []
        last = 0
        for m in RE_ACTIVE.finditer(text):
            if not _active_is_account(text, m.end()):
                continue
            parts.append(text[last:m.start()])
            parts.append('("Lifetime")')
            last = m.end()
            changed += 1
        if parts:
            parts.append(text[last:])
            text = ''.join(parts)
    if brand and BRAND_TEXT not in text:
        for old, new in BRAND_REPLACEMENTS:
            n = text.count(old)
            if n:
                text = text.replace(old, new)
                changed += n
        if BRAND_TEXT not in text:
            text, n = RE_BRAND_FALLBACK.subn(lambda m: m.group(0) + '+" \u00b7 made by Ezur746"', text, count=1)
            changed += n
    if version:
        text, n = _apply_version_text(text)
        changed += n
    if changed == 0:
        return bytes(data), "already"
    raw = text.encode("utf-8")
    comp = brotli.compress(raw, quality=11, lgwin=22, lgblock=24)
    if len(comp) > ln:
        for kw in ({"quality": 11, "lgwin": 24, "lgblock": 24}, {"quality": 11, "lgwin": 24, "lgblock": 18}, {"quality": 11, "lgwin": 24, "mode": brotli.MODE_TEXT, "lgblock": 18}):
            try:
                c = brotli.compress(raw, **kw)
            except Exception:
                continue
            if len(c) < len(comp):
                comp = c
            if len(comp) <= ln:
                break
    if len(comp) > ln:
        return None, "recompressed asset too big (%d > %d)" % (len(comp), ln)
    out = bytearray(data)
    out[off:off + len(comp)] = comp
    if len(comp) < ln:
        out[off + len(comp):off + ln] = b"\x00" * (ln - len(comp))
    struct.pack_into("<Q", out, entry_off + 8, len(comp))
    return bytes(out), "text(%d edits, %d -> %d bytes)" % (changed, ln, len(comp))


apply_lifetime_text = apply_text_patches


def build_full(data, lifetime=True, brand=True, version=True):
    """Apply license patch + frontend text patches. Returns (bytes, notes) or (None, reason)."""
    notes = []
    out = data
    if not is_patched(out):
        patched, method = build_patched(out)
        if patched is None:
            return None, method
        out = patched
        notes.append("license=" + method)
    else:
        notes.append("license=already")
    need_l = lifetime and not has_lifetime_text(out)
    need_b = brand and not has_brand_text(out)
    need_v = version and not (has_version_text(out) and has_crack_ui(out))
    if need_l or need_b or need_v:
        res, info = apply_text_patches(out, lifetime=need_l, brand=need_b, version=need_v)
        if res is None:
            return None, "text patch: " + info
        out = res
        notes.append(info)
    else:
        notes.append("text=already")
    return out, ", ".join(notes)


def verify(data):
    return {
        "sha256": sha256(data),
        "license_patched": is_patched(data),
        "lifetime_text": has_lifetime_text(data),
        "brand_text": has_brand_text(data),
        "version_text": has_version_text(data),
        "crack_ui": has_crack_ui(data),
        "size": len(data),
    }


def backup_file(data, backup_dir):
    os.makedirs(backup_dir, exist_ok=True)
    h = sha256(data)
    path = os.path.join(backup_dir, "Madium-%s.exe.orig" % h[:12])
    if not os.path.exists(path):
        with open(path, "wb") as f:
            f.write(data)
    return path


def original_backups(exe_path):
    """Candidate original Madium.exe backups for this install."""
    exe_path = os.path.abspath(exe_path)
    exe_dir = os.path.dirname(exe_path)
    base = os.path.dirname(exe_dir) if os.path.basename(exe_dir).lower() == "bin" else exe_dir
    out = [exe_path + ".orig"]
    for d in (os.path.join(base, "AutoPatch", "backups"), os.path.join(base, "backups"), os.path.join(exe_dir, "backups")):
        try:
            for n in sorted(os.listdir(d)):
                if n.lower().endswith(".exe.orig"):
                    out.append(os.path.join(d, n))
        except Exception:
            pass
    return out


def _norm_asset_text(text):
    """Frontend text with the crack-only parts removed, so patched builds of the same
    Madium version compare equal across crack versions."""
    text = text.split(CRACK_UI_MARKER)[0]
    text = text.replace(CRACK_BTN_HTML, "")
    text = RE_SUBTITLE_EXPR.sub("__SUB__", text)
    text = RE_SUBTITLE_PATCHED.sub("__SUB__", text)
    text = RE_CRACK_TEXT.sub("crack vX", text)
    text = RE_MADIUM_TEXT.sub("Madium X", text)
    return RE_FALLBACK_VER.sub('??"V"', text)


def _same_build(data, probe):
    a, _ = _read_asset(data)
    b, _ = _read_asset(probe)
    if a is None or b is None:
        return False
    return _norm_asset_text(a[3]) == _norm_asset_text(b[3])


def rebuild_from_original(data, exe_path):
    """Rebuild a patched exe from an original backup when the text patch does not fit in place.
    Returns (bytes, note) or (None, reason)."""
    for p in original_backups(exe_path):
        try:
            orig = open(p, "rb").read()
        except Exception:
            continue
        v = verify(orig)
        if v["license_patched"] or v["lifetime_text"] or v["brand_text"] or v["version_text"] or v["crack_ui"]:
            continue
        same = False
        for lt, br, vt in ((True, True, True), (True, True, False), (True, False, False), (False, False, False)):
            try:
                probe, _ = build_full(orig, lifetime=lt, brand=br, version=vt)
            except Exception:
                probe = None
            if probe is not None and _same_build(data, probe):
                same = True
                break
        if not same:
            continue
        out, notes = build_full(orig)
        if out is None:
            continue
        return out, "rebuilt from %s (%s)" % (os.path.basename(p), notes)
    return None, "no matching original backup"


def apply_file(exe_path, new_data):
    """Write new_data to exe_path, handling a running Madium (rename trick)."""
    folder = os.path.dirname(exe_path)
    tmp = os.path.join(folder, "Madium.exe.new")
    with open(tmp, "wb") as f:
        f.write(new_data)
    want = sha256(new_data)
    try:
        os.replace(tmp, exe_path)
    except PermissionError:
        old = exe_path + ".old"
        if os.path.exists(old):
            try:
                os.remove(old)
            except Exception:
                old = exe_path + ".old.%d" % int(time.time())
        os.rename(exe_path, old)
        try:
            os.replace(tmp, exe_path)
        except Exception:
            try:
                os.rename(old, exe_path)
            except Exception:
                pass
            raise
    got = sha256(open(exe_path, "rb").read())
    if got != want:
        raise RuntimeError("hash mismatch after swap")
    return want

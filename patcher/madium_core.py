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
CRACK_VERSION = "1.15.0"
CRACK_TEXT = "crack v" + CRACK_VERSION
MADIUM_VERSION_FALLBACK = "4.1.1"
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

CRACK_UI_JS = r'''/*__MADIUM_CRACK_UI__*/(function(){if(window.__madiumCrack)return;var w="__VERSION__",L="https://github.com/ezurinho/madium-crack",Ee=L+"/releases/latest/download/version.json",y=__FA__,b=__PT__,h=__SET__,q=__SECTIONS__,s=function(e,t){return window.__TAURI_INTERNALS__.invoke(e,t||{})},I=function(e){return new Promise(function(t){setTimeout(t,e)})},R=function(e){return String(e??"").replace(/[&<>"]/g,function(t){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[t]})},p={accounts:[],launched:{},rejoin:null,release:null,health:null,instances:[],latest:null,busy:!1,schedStamp:""},u={},g={el:null,timer:0,data:[],mem:null,stats:null},k={attached:{},last:0,times:[],userClosed:0},N=null,K={last:0};function D(e,t){var a=String(e).split("."),r=String(t).split("."),n,o;for(n=0;n<Math.max(a.length,r.length);n++)if(o=(parseInt(a[n],10)||0)-(parseInt(r[n],10)||0),o)return o;return 0}var O=null,P=0;function X(){var e=Date.now();if(e-P>1e3){P=e;try{p.launched=JSON.parse(localStorage.getItem("accounts.launched_pids")||"{}")||{}}catch{p.launched={}}}return p.launched||{}}function V(e){var t=p.accounts||[],a,r,n,o=X();if(!t.length)return null;if(e.user_id){for(a=0;a<t.length;a++)if(t[a].userId===e.user_id)return t[a]}for(n in o)if(o[n]===e.pid){for(a=0;a<t.length;a++)if(t[a].id===n)return t[a]}var c=p.rejoin&&p.rejoin.sessions||[];for(a=0;a<c.length;a++)if(c[a].pid===e.pid){for(r=0;r<t.length;r++)if(t[r].id===c[a].accountId)return t[r]}return t.length===1?t[0]:null}if(y){y.title=function(e){var t=V(e);return t?t.displayName||t.username||"PID #"+e.pid:e.in_game&&e.username?e.username:"PID #"+e.pid},y.subtitle=function(e){var t=V(e);return t&&t.username?"@"+t.username+(t.userId?" · ID "+t.userId:""):e.in_game?"In game":"Home screen"},y.avatar=function(e){var t=V(e);return t&&t.avatarUrl?t.avatarUrl:e.in_game&&e.avatar_url?e.avatar_url:""},y.known_user=function(e){var t=V(e);return t?{username:t.username||null,user_id:t.userId||null,avatar_url:t.avatarUrl||null}:e.in_game?{username:e.username==null?null:e.username,user_id:e.user_id==null?null:e.user_id,avatar_url:e.avatar_url==null?null:e.avatar_url}:{username:null,user_id:null,avatar_url:null}};var Q=y.kill,Z=y.kill_all;Q&&(y.kill=function(){return k.userClosed=Date.now(),Q.apply(y,arguments)}),Z&&(y.kill_all=function(){return k.userClosed=Date.now(),Z.apply(y,arguments)})}var ee={};async function U(){try{p.accounts=await s("list_roblox_accounts")||[]}catch{p.accounts=[]}try{p.rejoin=await s("get_rejoin_state")}catch{}for(var e=0;e<p.accounts.length;e++){var t=p.accounts[e];if(t&&t.id&&!t.avatarUrl&&!ee[t.id]){ee[t.id]=!0;try{var a=await s("refresh_roblox_account",{accountId:t.id});a&&a.id&&(p.accounts[e]=a)}catch{}}}if(P=0,y&&y.refresh)try{await y.refresh()}catch{}}var Ie=["#mc-fab{position:fixed;right:14px;bottom:44px;z-index:2147482000;display:inline-flex;align-items:center;height:26px;padding:0 10px;border-radius:999px;border:1px solid var(--color-border);background:var(--color-bg-elevated);color:var(--color-text-secondary);font:500 11px var(--font-sans);cursor:pointer;}","#mc-fab:hover{color:var(--color-text-primary)}","#mc-ov{position:fixed;inset:0;z-index:2147483000;display:flex;align-items:center;justify-content:center;background:rgba(0,0,0,.55);font-family:var(--font-sans)}","#mc-panel{width:560px;max-width:94vw;max-height:88vh;display:flex;flex-direction:column;border-radius:16px;border:1px solid var(--color-border);background:var(--color-bg-surface);color:var(--color-text-primary);overflow:hidden;font-size:13px}",".mc-head{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:16px 18px 12px;border-bottom:1px solid var(--color-border)}",".mc-title{font-size:15px;font-weight:600;}",".mc-sub{font-size:11px;color:var(--color-text-muted);margin-top:2px}",".mc-x{display:grid;place-items:center;width:26px;height:26px;border-radius:7px;border:0;background:transparent;color:var(--color-text-muted);cursor:pointer;font-size:13px}",".mc-x:hover{background:var(--color-bg-elevated);color:var(--color-text-primary)}",".mc-body{padding:14px 18px 18px;overflow:auto;display:flex;flex-direction:column;gap:12px}",".mc-grid{display:grid;grid-template-columns:88px 1fr;gap:6px 12px;font-size:12px}",".mc-k{color:var(--color-text-muted)}",".mc-v{color:var(--color-text-primary);word-break:break-word}",".mc-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}",".mc-b,.mc-hud-b{border-radius:8px;border:1px solid var(--color-border);background:var(--color-bg-elevated);color:var(--color-text-primary);font:500 12px var(--font-sans);cursor:pointer}",".mc-b{height:30px;padding:0 12px}",".mc-b:hover,.mc-hud-b:hover{border-color:var(--color-text-muted)}",".mc-b:disabled{opacity:.5;cursor:default}",".mc-primary{background:var(--color-text-primary);color:var(--color-bg-base);border-color:transparent}",".mc-primary:hover{filter:brightness(.92)}",".mc-danger{color:var(--color-danger)}",".mc-tog{display:inline-flex;align-items:center;gap:6px;font-size:12px;color:var(--color-text-secondary);cursor:pointer;}",".mc-out{display:flex;flex-direction:column;gap:4px;font-size:12px;line-height:1.45;max-height:220px;overflow:auto}",".mc-line{display:flex;gap:8px;align-items:flex-start;padding:5px 8px;border-radius:7px;background:var(--color-bg-base);border:1px solid var(--color-border)}",".mc-ok{color:var(--color-success)}",".mc-bad{color:var(--color-warning)}",".mc-line span:last-child{color:var(--color-text-primary)}","#mc-settings{margin-top:16px;border:1px solid var(--color-border);border-radius:14px;background:var(--color-bg-surface);padding:16px 18px}",".mc-sec{font-size:10.5px;font-weight:600;text-transform:uppercase;color:var(--color-text-muted);margin-top:2px}",".mc-togs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px 10px}",".mc-in,.mc-ta,.mc-sel{border-radius:8px;border:1px solid var(--color-border);background:var(--color-bg-base);color:var(--color-text-primary);outline:none}",".mc-in{height:30px;padding:0 10px;font:12px var(--font-sans);flex:1;min-width:0;box-sizing:border-box}",".mc-ta{width:100%;min-height:58px;resize:vertical;padding:8px 10px;font:11.5px var(--font-mono)}",".mc-sel{height:30px;padding:0 8px;font:12px var(--font-sans);flex:1;min-width:0}",".mc-in:focus,.mc-ta:focus{border-color:var(--color-text-muted)}","#mc-hud{position:fixed;right:14px;bottom:80px;z-index:2147482500;width:238px;border-radius:12px;border:1px solid var(--color-border);background:var(--color-bg-surface);color:var(--color-text-primary);font:11px var(--font-sans);overflow:hidden;}",".mc-hud-head{display:flex;align-items:center;justify-content:space-between;padding:7px 10px;border-bottom:1px solid var(--color-border);cursor:grab;font-weight:600;font-size:11px;}",".mc-hud-head:active{cursor:grabbing}",".mc-hud-x{cursor:pointer;color:var(--color-text-muted);}",".mc-hud-x:hover{color:var(--color-text-primary)}",".mc-hud-body{padding:7px 10px;display:flex;flex-direction:column;gap:3px}",".mc-hud-row{display:flex;justify-content:space-between;gap:8px;color:var(--color-text-muted)}",".mc-hud-row b{color:var(--color-text-primary);font-weight:600}",".mc-hud-cli{display:flex;align-items:center;gap:6px;padding-top:4px;margin-top:3px;border-top:1px solid var(--color-border)}",".mc-hud-pid{flex:1}",".mc-hud-val{color:var(--color-text-muted)}",".mc-hud-sub{color:var(--color-text-muted);padding-left:12px}",".mc-hud-dot{width:6px;height:6px;border-radius:50%;flex-shrink:0}",".mc-hud-dot.on{background:var(--color-success)}",".mc-hud-dot.off{background:var(--color-warning)}",".mc-hud-empty{color:var(--color-text-muted);padding:2px 0}",".mc-hud-foot{padding:6px 10px 8px;border-top:1px solid var(--color-border)}",".mc-hud-b{width:100%;height:24px;border-radius:7px;font-size:11px}"].join(`
`);function j(){if(!document.getElementById("mc-style")){var e=document.createElement("style");e.id="mc-style",e.textContent=Ie,(document.head||document.documentElement).appendChild(e)}}function te(){return'<div class="mc-head"><div><div class="mc-title">Madium Crack</div><div class="mc-sub">v'+R(w)+' · made by Ezur746</div></div><button class="mc-x" data-mc="close" aria-label="Close">✕</button></div><div class="mc-body"><div class="mc-grid"><div class="mc-k">Crack</div><div class="mc-v" data-mc="v-crack">v'+R(w)+'</div><div class="mc-k">Madium</div><div class="mc-v" data-mc="v-madium">…</div><div class="mc-k">Roblox</div><div class="mc-v" data-mc="v-roblox">…</div><div class="mc-k">Clients</div><div class="mc-v" data-mc="v-clients">…</div><div class="mc-k">Blocker</div><div class="mc-v" data-mc="v-block">…</div></div><div class="mc-row"><button class="mc-b mc-primary" data-mc="repair">Repair now</button><button class="mc-b" data-mc="launch">Launch Roblox</button><button class="mc-b" data-mc="diag">Diagnose</button><button class="mc-b" data-mc="upd">Check for update</button></div><div class="mc-row"><label class="mc-tog"><input type="checkbox" data-mc="auto"><span>Auto-update</span></label><button class="mc-b" data-mc="log">Changelog</button><button class="mc-b mc-danger" data-mc="restore">Restore original</button><button class="mc-b mc-danger" data-mc="uninstall">Uninstall</button></div><div class="mc-sec">Extras</div><div class="mc-togs"><label class="mc-tog"><input type="checkbox" data-mc="t-stats"><span>Stats HUD</span></label><label class="mc-tog"><input type="checkbox" data-mc="t-crash"><span>Crash recovery</span></label><label class="mc-tog"><input type="checkbox" data-mc="t-rpc"><span>Discord RPC</span></label><label class="mc-tog"><input type="checkbox" data-mc="t-tray"><span>Close to tray</span></label><label class="mc-tog"><input type="checkbox" data-mc="t-top"><span>Always on top</span></label><label class="mc-tog"><input type="checkbox" data-mc="t-autoexec"><span>Auto-execute</span></label><label class="mc-tog"><input type="checkbox" data-mc="t-autorepair"><span>Auto-repair Roblox</span></label><label class="mc-tog"><input type="checkbox" data-mc="t-autotrim"><span>Auto-trim Roblox</span></label></div><div class="mc-row"><input class="mc-in" data-mc="fav" placeholder="Favorite game: place ID or URL"><button class="mc-b" data-mc="join">Join favorite</button><label class="mc-tog"><input type="checkbox" data-mc="t-autojoin"><span>Auto-join</span></label></div><div class="mc-sec">Script scheduler</div><textarea class="mc-ta" data-mc="code" placeholder="Luau code to run on attached clients"></textarea><div class="mc-row"><input class="mc-in" style="max-width:96px" data-mc="time" placeholder="HH:MM"><button class="mc-b" data-mc="runnow">Run now</button><button class="mc-b" data-mc="schedsave">Save schedule</button></div><div class="mc-sec">More</div><div class="mc-row"><label class="mc-tog"><input type="checkbox" data-mc="t-block"><span>Block Roblox updates</span></label><select class="mc-sel" data-mc="theme"><option value="">Theme: Default</option><option value="neon">Neon</option><option value="sunset">Sunset</option><option value="ice">Ice</option><option value="matrix">Matrix</option><option value="gold">Gold</option><option value="rose">Rose</option><option value="mint">Mint</option><option value="violet">Violet</option><option value="ocean">Ocean</option><option value="ember">Ember</option></select></div><div class="mc-row"><button class="mc-b" data-mc="clip">Record clip</button><select class="mc-sel" style="max-width:84px" data-mc="clipsec"><option value="15">15s</option><option value="30">30s</option><option value="60">60s</option></select><button class="mc-b" data-mc="clips">Clips folder</button><button class="mc-b" data-mc="logs">Logs</button><button class="mc-b" data-mc="export">Export setup</button><button class="mc-b" data-mc="import">Import setup</button></div><div class="mc-out" data-mc="out"></div></div>'}function ae(e){try{s("plugin:opener|open_url",{url:e})}catch{}}async function H(){try{var e=await s("hub_fetch",{url:Ee}),t=JSON.parse(e);return p.latest=t,t}catch{return null}}async function re(e){var t=null,a=null,r=[],n;try{t=await s("get_madium_release")}catch{}try{a=await s("inspect_install_health",{path:null})}catch{}try{r=await s("get_roblox_instances")||[]}catch{}if(p.release=t,p.health=a,p.instances=r,!!e){var o=function(C,E){var S=e.querySelector('[data-mc="'+C+'"]');S&&(S.textContent=E)},c=t&&t.Versions&&t.Versions.Software?t.Versions.Software:"?",m=t&&t.Versions&&t.Versions.FileVersion?t.Versions.FileVersion:"",v=a&&a.install&&a.install.file_version||"",d=a&&a.install?!!a.install.patched:!1,l=0;for(n=0;n<r.length;n++)r[n].attached&&l++;o("v-madium",c),o("v-roblox",(v||m||"?")+(d?" · patched":" · not patched")+(m&&v&&v!==m?" · Madium supports "+m:"")),o("v-clients",l+" attached / "+r.length+" running");var i=function(C,E){var S=e.querySelector('[data-mc="'+C+'"]');S&&(S.checked=!!E)};i("auto",u["crack.auto_update"]!==!1),i("t-stats",u["crack.stats_overlay"]===!0),i("t-crash",u["crack.crash_recovery"]===!0),i("t-rpc",u["discord.rich_presence"]!==!1),i("t-tray",u["window.close_to_tray"]===!0),i("t-top",u["window.always_on_top"]===!0),i("t-autoexec",u["roblox.auto_execute"]===!0),i("t-autojoin",u["crack.auto_join"]===!0),i("t-block",u["crack.block_updates"]!==!1),i("t-autorepair",u["crack.auto_repair"]!==!1),i("t-autotrim",u["crack.auto_trim"]===!0);var f=u["crack.roblox_blocked"],x=u["crack.roblox_missing"],_=u["crack.app_pending"];o("v-block",u["crack.block_updates"]===!1?"off":_?"paused · Madium "+_+" update pending":x&&x.supported?"missing "+x.supported:f&&f.version?"on · blocked "+f.version:"on");var A=function(C,E){var S=e.querySelector('[data-mc="'+C+'"]');S&&document.activeElement!==S&&(S.value=E==null?"":String(E))};A("fav",u["crack.favorite_game"]||""),A("code",u["crack.script_code"]||""),A("time",u["crack.script_time"]||"");var Re=e.querySelector('[data-mc="theme"]');Re&&(Re.value=u["crack.theme"]||"");var Me=e.querySelector('[data-mc="clipsec"]');Me&&(Me.value=String(Number(u["crack.clip_seconds"])||15))}}async function F(){var e=null,t=null,a=[],r;try{e=await s("get_madium_release")}catch{}try{t=await s("inspect_install_health",{path:null})}catch{}try{a=await s("list_installed_versions")||[]}catch{}var n=e&&e.Versions?e.Versions.FileVersion:null;if(n){for(r=0;r<a.length;r++)if(a[r]&&a[r].path&&a[r].file_version===n)return a[r].path;return t&&t.install&&t.install.valid&&t.install.path&&t.install.file_version===n?t.install.path:null}if(t&&t.install&&t.install.valid&&t.install.path)return t.install.path;for(r=0;r<a.length;r++)if(a[r]&&a[r].path)return a[r].path;return null}async function De(e){var t=await F();if(!t){var a=null;try{a=await s("get_madium_release")}catch{}var r=a&&a.Versions?a.Versions.FileVersion:"";e.log(r?"Roblox build "+r+" is missing. Press Repair now to download it.":"Roblox is not installed or needs a Repair first.","mc-bad");return}try{await s("launch_roblox_install",{path:t}),e.log("Launching Roblox…","mc-ok")}catch(n){e.log("Launch failed: "+n,"mc-bad")}}async function z(e){var t=e.log;t("Closing Roblox…");try{await s("kill_roblox")}catch{}await I(900),t("Checking the Roblox install…");var a=null,r=[],n;try{a=await s("get_madium_release")}catch{}var o=a&&a.Versions?a.Versions.FileVersion:null;if(a&&a.Versions&&a.Versions.Software&&D(a.Versions.Software,"__MADIUM_VER__")>0){t("This crack is for Madium __MADIUM_VER__. Madium "+a.Versions.Software+" is out, so Roblox was not changed.","mc-bad");return}if(u["crack.app_pending"]){t("Your Madium app is still older than this crack (for Madium __MADIUM_VER__). Open Madium and update it first, then press Repair now.","mc-bad");return}var c=await F();if(!c){t("Looking for Roblox…");try{var m=await s("detect_roblox_install",{launcher:"roblox"});m&&m.valid&&(!o||!m.file_version||m.file_version===o)&&(c=m.path)}catch{}}if(!c){t("Roblox build "+(o||"supported")+" is missing. Downloading it…");try{await h.set_value("crack.block_pause",Math.floor(Date.now()/1e3)+600)}catch{}t("Pausing the Roblox update block for the download…"),await I(6500);try{await s("download_roblox_version",{version:a&&a.Versions?a.Versions.Roblox:o,launcher:"roblox"})}catch(i){t("Download failed: "+i,"mc-bad")}try{await s("install_roblox_client",{launcher:"roblox"})}catch(i){t("Install failed: "+i,"mc-bad")}try{await h.set_value("crack.block_pause",0)}catch{}try{r=await s("list_installed_versions")||[]}catch{}for(n=0;n<r.length;n++)if(r[n]&&r[n].path&&(r[n].file_version===o||a&&a.Versions&&r[n].version===a.Versions.Roblox)){c=r[n].path;break}}if(!c)throw new Error("Roblox install not found. Open Madium → Versions and install Roblox first.");t("Installing Madium files into "+c+"…"),await s("patch_roblox_install",{path:c});var v=String(u["crack.favorite_game"]||"").trim(),d=[];try{d=await s("get_roblox_instances")||[]}catch{}var l=u["crack.auto_join"]===!0&&v?ie(d):null;l?(t("Joining favorite game with "+(l.displayName||l.username||l.id)+"…"),await s("launch_roblox_account",{accountId:l.id,gameTarget:v,installPath:c})):(t("Launching Roblox…"),await s("launch_roblox_install",{path:c})),t("Done. Roblox is patched and starting.","mc-ok"),b&&b.success("Repair done",{message:"Roblox is patched and starting."})}async function ne(e){var t=e.log,a=p.release,r=p.health,n=p.instances||[],o;try{a=await s("get_madium_release")}catch{}try{r=await s("inspect_install_health",{path:null})}catch{}try{n=await s("get_roblox_instances")||[]}catch{}var c=0,m=function(_,A){_||c++,t(A,_?"mc-ok":"mc-bad")};m(!!(r&&r.install&&r.install.valid),r&&r.install&&r.install.valid?"Madium install: "+r.install.path:"Madium install not found"),r&&r.checks&&r.checks.forEach(function(_){m(!!_.passed,(_.label||_.id||"check")+(_.passed?"":_.detail?" — "+_.detail:""))});var v=0;for(o=0;o<n.length;o++)n[o].attached&&v++;m(n.length===0||v>0,n.length===0?"No Roblox client is running":v+" of "+n.length+" Roblox client(s) attached"),n.length>v&&t("A Roblox client is running but not attached. Press Repair now.","mc-bad");var d=a&&a.Versions?a.Versions.FileVersion:null,l=r&&r.install?r.install.file_version:null;d&&l&&m(l===d,"Roblox build "+l+(l===d?" matches Madium "+(a.Versions.Software||""):" — Madium supports "+d));var i=null;try{i=await s("get_running_roblox_version")}catch{}i&&t("Running Roblox: "+(typeof i=="string"?i:i.version||i.id||JSON.stringify(i)));var f=await H();if(f&&f.version){var x=D(f.version,w)>0;m(!x,"Crack v"+w+(x?" — v"+f.version+" is available":" is the latest"))}else t("Could not check GitHub for crack updates.");t(c?c+" thing(s) need attention.":"Everything looks good.",c?"mc-bad":"mc-ok")}async function oe(e){var t=e.log;t("Checking GitHub for a new crack version…");var a=await H();if(!a||!a.version){t("Could not reach GitHub. Try again later.","mc-bad");return}if(D(a.version,w)>0){t("New version v"+a.version+" is out! You have v"+w+".","mc-ok");var r=document.createElement("button");r.className="mc-b mc-primary",r.textContent="Update now",r.onclick=function(){O?O(function(){return ce(e,a.version)}):ce(e,a.version)},e.out.appendChild(r);var n=document.createElement("button");n.className="mc-b",n.textContent="Open download page",n.onclick=function(){ae(L+"/releases/latest")},e.out.appendChild(n)}else t("You are on the latest version (v"+w+").","mc-ok")}async function ce(e,t){e.log("Asking the auto-patch to update to v"+t+"…");try{await h.set_value("crack.update_requested",Date.now())}catch(m){e.log("Could not save the request: "+m,"mc-bad");return}e.log("Downloading v"+t+"… the auto-patch re-patches Madium when it finishes.");for(var a=0;a<45;a++){await I(2e3);var r=null;try{r=await G("AutoPatch\\crack_version.json")}catch{}var n=null;try{n=r?JSON.parse(r).version:null}catch{}if(n&&D(n,t)>=0){e.log("Updated to v"+n+". Restart Madium to see the new version.","mc-ok");var o=document.querySelector("#mc-panel .mc-sub");o&&(o.textContent="v"+n+" · made by Ezur746");var c=document.querySelector('#mc-panel [data-mc="v-crack"]');c&&(c.textContent="v"+n);return}}e.log("The update is still running in the background. Restart Madium in a minute to see the new version.","mc-bad")}async function Te(e){var t=null,a=null;try{t=await s("hub_fetch",{url:L.replace("github.com","api.github.com/repos")+"/releases/latest"})}catch{}try{a=JSON.parse(t).body}catch{}if(!a){e.log("Could not load the changelog from GitHub. You are on v"+w+".","mc-bad");return}a.split(`
`).forEach(function(r){r=r.trim(),r&&e.log(r.replace(/^-\s*/,""),r.indexOf("Madium Crack")===0?"mc-ok":"")})}function Ae(e){try{h&&h.set_value&&h.set_value("crack.auto_update",!!e)}catch{}}async function Ne(e){e.log("Asking AutoPatch to restore the original Madium.exe…");try{await h.set_value("crack.restore_requested",Date.now())}catch(t){e.log("Could not save the request: "+t,"mc-bad");return}setTimeout(function(){try{h.set_value("crack.restore_requested",0)}catch{}},2e4),e.log("Done. Madium.exe will be restored in a few seconds. Restart Madium after that.","mc-ok")}async function Ve(e){var t=null;try{t=await s("inspect_install_health",{path:null})}catch{}var a=t&&t.install?t.install.path:null;if(a)try{await s("unpatch_roblox_install",{path:a}),e.log("Roblox files restored.","mc-ok")}catch(r){e.log("Roblox restore failed: "+r,"mc-bad")}try{await h.set_value("crack.uninstall_requested",Date.now())}catch(r){e.log("Could not save the request: "+r,"mc-bad");return}setTimeout(function(){try{h.set_value("crack.uninstall_requested",0)}catch{}},2e4),e.log("Madium.exe will be restored and the auto-patch task removed in a few seconds.","mc-ok")}function je(e){e=String(e||"").trim();var t=e.match(/placeId=(\d+)/i)||e.match(/games\/(\d+)/i)||e.match(/^(\d+)$/);return t?t[1]:""}function ie(e){var t=p.accounts||[],a=X(),r,n;for(e=e||[],r=0;r<t.length;r++){var o=t[r];if(!(!o||!o.id||o.credentialState==="expired")){var c=!1;for(n=0;n<e.length;n++)e[n]&&e[n].user_id&&e[n].user_id===o.userId&&(c=!0);if(a[o.id])for(n=0;n<e.length;n++)e[n]&&e[n].pid===a[o.id]&&(c=!0);if(!c)return o}}return null}async function le(e){var t=String(u["crack.favorite_game"]||"").trim();if(!t){e.log("Set a favorite game first (place ID or game URL).","mc-bad");return}var a=await F(),r=[];try{r=await s("get_roblox_instances")||[]}catch{}var n=ie(r);if(n&&a){e.log("Joining favorite game with "+(n.displayName||n.username||n.id)+"…");var o=await s("launch_roblox_account",{accountId:n.id,gameTarget:t,installPath:a});e.log("Launched"+(o&&o.pid?" (PID #"+o.pid+")":"")+".","mc-ok"),b&&b.success("Joining favorite game",{message:n.displayName||n.username||""});return}var c=je(t);if(!c){e.log("Could not read a place ID from that value.","mc-bad");return}ae("roblox://placeId="+c),e.log("Opening roblox://placeId="+c+"…","mc-ok")}async function se(){var e=[];try{e=await s("get_roblox_instances")||[]}catch{}p.instances=e;var t=[],a;for(a=0;a<e.length;a++)e[a]&&e[a].attached&&t.push(e[a].pid);return t}async function ue(e,t){var a=await se();if(!a.length)return e.log("No attached Roblox client. Open Roblox first.","mc-bad"),0;var r=0,n;for(n=0;n<a.length;n++)try{await s("execute_in_instance",{pid:a[n],code:t}),r++}catch(o){e.log("PID #"+a[n]+": "+(o&&o.message?o.message:o),"mc-bad")}return e.log("Ran the script on "+r+" client(s).",r?"mc-ok":"mc-bad"),r}async function Le(e){var t=e.root.querySelector('[data-mc="code"]'),a=String(t?t.value:u["crack.script_code"]||"").trim();if(!a){e.log("Write a script first.","mc-bad");return}await ue(e,a)}async function qe(e){var t=e.root.querySelector('[data-mc="code"]'),a=e.root.querySelector('[data-mc="time"]'),r=t?t.value:String(u["crack.script_code"]||""),n=(a?a.value:String(u["crack.script_time"]||"")).trim();if(n&&!/^([01]\d|2[0-3]):[0-5]\d$/.test(n)){e.log("Time must be HH:MM (24h), for example 21:30.","mc-bad");return}try{await h.set_value("crack.script_code",r),await h.set_value("crack.script_time",n)}catch{}e.log(n?"Schedule saved: every day at "+n+".":"Schedule saved: off (no time set).","mc-ok")}async function de(){var e=String(u["crack.script_time"]||"").trim();if(e){var t=String(u["crack.script_code"]||"").trim();if(t){var a=new Date,r=("0"+a.getHours()).slice(-2)+":"+("0"+a.getMinutes()).slice(-2);if(r===e){var n=a.getFullYear()+"-"+("0"+(a.getMonth()+1)).slice(-2)+"-"+("0"+a.getDate()).slice(-2)+" "+e;if(!(p.schedStamp===n||u["crack.script_last"]===n)){var o=await se();if(o.length){p.schedStamp=n;try{h.set_value("crack.script_last",n)}catch{}var c=0,m;for(m=0;m<o.length;m++)try{await s("execute_in_instance",{pid:o[m],code:t}),c++}catch{}c&&b&&b.success("Scheduled script ran",{message:c+" client(s)"})}}}}}}function M(e){return e=Number(e)||0,e>=1024?(e/1024).toFixed(1)+" GB":Math.round(e)+" MB"}function Oe(e){if(e=Math.max(0,Math.round(e)),e<60)return e+"s";var t=Math.floor(e/60);return t<60?t+"m":Math.floor(t/60)+"h "+t%60+"m"}function me(){return u["crack.stats_overlay"]===!0}function Pe(){try{return JSON.parse(localStorage.getItem("madium.crack.hud")||"null")}catch{return null}}function Ue(e,t){try{localStorage.setItem("madium.crack.hud",JSON.stringify({x:e,y:t}))}catch{}}function He(){if(!(!g||!g.el)){var e=g.el.querySelector('[data-hud="body"]');if(e){var t=g.data||[],a=g.mem,r,n=0,o="";for(r=0;r<t.length;r++)t[r]&&t[r].attached&&n++;o+='<div class="mc-hud-row"><span>Clients</span><b>'+n+" / "+t.length+"</b></div>",a&&(o+='<div class="mc-hud-row"><span>Memory</span><b>'+R(a.load)+"%</b></div>",o+='<div class="mc-hud-row"><span>Used</span><b>'+M((a.total-a.available)/1048576)+" / "+M(a.total/1048576)+"</b></div>",o+='<div class="mc-hud-row"><span>Roblox</span><b>'+(a.roblox_clients||0)+" · "+M((a.roblox_bytes||0)/1048576)+"</b></div>");var c=g.stats;if(c&&c.at&&Date.now()/1e3-(c.tel_ts||c.at)<180){var m=c.fps!=null?Math.round(c.fps):"—",v=c.ping!=null?Math.round(c.ping)+" ms":"—";c.fps_min!=null&&(m+=" · min "+Math.round(c.fps_min)),c.ping_max!=null&&(v+=" · max "+Math.round(c.ping_max)),o+='<div class="mc-hud-row"><span>FPS</span><b>'+m+'</b></div><div class="mc-hud-row"><span>Ping</span><b>'+v+"</b></div>",c.gpu!=null&&(o+='<div class="mc-hud-row"><span>GPU</span><b>'+Math.round(c.gpu*10)/10+" ms</b></div>")}for(r=0;r<t.length;r++){var d=t[r]||{},l=Number(d.start_time)||0,i=l>1e12?l:l>1e9?l*1e3:0,f=i&&i<Date.now()?Oe((Date.now()-i)/1e3):"";o+='<div class="mc-hud-cli"><span class="mc-hud-dot '+(d.attached?"on":"off")+'"></span><span class="mc-hud-pid">PID '+R(d.pid)+'</span><span class="mc-hud-val">'+M(d.memory_mb||0)+(d.cpu_percent!=null?" · "+Number(d.cpu_percent).toFixed(1)+"%":"")+"</span></div>",(d.in_game||f)&&(o+='<div class="mc-hud-sub">'+(d.in_game?"In game":"Home")+(f?" · "+f:"")+"</div>")}t.length||(o+='<div class="mc-hud-empty">No Roblox client running</div>'),e.innerHTML=o}}}async function B(){if(!me()){T();return}var e=[],t=null,a=null;try{e=await s("get_roblox_instances")||[]}catch{}try{t=await s("get_memory_status")}catch{}try{a=JSON.parse(await G("Config/crack-stats.json"))}catch{}g.data=e,g.mem=t,g.stats=a,He()}function Fe(e){var t=e.querySelector('[data-hud="drag"]');t&&t.addEventListener("mousedown",function(a){if(!(a.target&&a.target.getAttribute&&a.target.getAttribute("data-hud")==="close")){a.preventDefault();var r=e.getBoundingClientRect(),n=a.clientX-r.left,o=a.clientY-r.top,c=function(v){var d=Math.max(0,Math.min(window.innerWidth-60,v.clientX-n)),l=Math.max(0,Math.min(window.innerHeight-30,v.clientY-o));e.style.left=d+"px",e.style.top=l+"px",e.style.right="auto",e.style.bottom="auto"},m=function(){document.removeEventListener("mousemove",c),document.removeEventListener("mouseup",m);var v=e.getBoundingClientRect();Ue(Math.round(v.left),Math.round(v.top))};document.addEventListener("mousemove",c),document.addEventListener("mouseup",m)}})}function J(){if(g&&!(g.el&&document.body.contains(g.el))){j();var e=document.createElement("div");e.id="mc-hud",e.innerHTML='<div class="mc-hud-head" data-hud="drag"><span>Stats v'+R(w)+'</span><span class="mc-hud-x" data-hud="close">✕</span></div><div class="mc-hud-body" data-hud="body"></div><div class="mc-hud-foot"><button class="mc-hud-b" data-hud="trim">Trim Roblox</button></div>',document.body.appendChild(e),g.el=e;var t=Pe();t&&typeof t.x=="number"&&(e.style.left=t.x+"px",e.style.top=t.y+"px",e.style.right="auto",e.style.bottom="auto");var a=e.querySelector('[data-hud="close"]');a&&a.addEventListener("click",function(){try{h.set_value("crack.stats_overlay",!1)}catch{}T()});var r=e.querySelector('[data-hud="trim"]');r&&r.addEventListener("click",async function(){try{var n=await s("clean_memory",{areas:["roblox"]});b&&b.success("Freed "+M((n&&n.freed?n.freed:0)/1048576),{message:"Roblox memory trimmed"}),B()}catch(o){b&&b.error("Couldn't trim Roblox memory",{message:String(o)})}}),Fe(e),g.timer||(g.timer=setInterval(B,2e3)),B()}}function T(){g&&(g.timer&&(clearInterval(g.timer),g.timer=0),g.el&&(g.el.remove(),g.el=null))}function pe(){me()?J():T()}async function ze(){var e=p.health&&p.health.install?p.health.install.path:null;if(!e)try{var t=await s("inspect_install_health",{path:null});t&&t.install&&t.install.path&&(e=t.install.path)}catch{}if(e)try{await s("launch_roblox_install",{path:e}),b&&b.warning("Roblox closed — relaunched",{message:"Crash recovery is on."})}catch{}}function Be(){if(!(!y||!y.instances||!y.instances.subscribe))try{y.instances.subscribe(function(e){var t=Date.now(),a={},r,n,o=[];for(e=e||[],r=0;r<e.length;r++)e[r]&&e[r].attached&&(a[e[r].pid]=e[r]);for(n in k.attached)a[n]||o.push(n);k.attached=a,o.length&&u["crack.crash_recovery"]===!0&&(t-k.userClosed<8e3||t-k.last<6e3||(k.times=k.times.filter(function(c){return t-c<3e5}),!(k.times.length>=3)&&(k.last=t,k.times.push(t),setTimeout(ze,2500))))})}catch{}}var Je={neon:"0a0618,120a2a,1b1040,2a1a5c,e9e4ff,b9aee6,8a7fc0,3a2a6a,2a1f52,b16cff,c48bff",sunset:"1a0f0d,241512,2f1c17,3d241d,ffe9d6,e6c3a8,b08a72,4a2a20,3a2018,ff7a45,ff9466",ice:"07131c,0c1c28,12283a,1a364d,e3f4ff,b3d4ea,7fa3bd,1e3d55,16304a,4cc9ff,74d6ff",matrix:"04120a,071a0e,0b2414,10301b,d6ffe0,a6e6b8,6fa882,1a4a2a,123a20,35e06a,5cf08a",gold:"14100a,1e1810,2a2216,3a2f1c,fff4d6,e6d3a3,b09a6a,4a3a1e,3a2c16,f5b942,ffd166",rose:"160a12,22101c,2e1626,3e1e33,ffe6f2,e6b8d0,b07f9c,4a2440,3a1c32,ff5fa2,ff85b8",mint:"06140f,0a1f18,0f2a20,15372a,eafff5,b6e6d0,7fb09c,1e4a38,16382a,3ddc97,6ff0b8",violet:"100a1a,181028,211638,2c1e4a,f0e8ff,c9b8e6,9480b0,3a2a5a,2c2046,a78bfa,c4b0ff",ocean:"04121a,081c28,0c2636,103046,e6f7ff,b3dcee,7aa6bd,1a3d55,123044,38bdf8,7dd3fc",ember:"1a0a06,26120a,33190f,452215,ffe9dd,e6bfa8,b0806a,4a2a1c,3a2014,ff6b35,ff8f5f"};function Ye(e){var t=Je[e];if(!t)return"";var a=t.split(","),r=function(n,o){return"--theme-"+n+":"+o+" !important;"};return":root{"+[r("bg-base","#"+a[0]),r("bg-surface","#"+a[1]),r("bg-elevated","#"+a[2]),r("bg-active","#"+a[3]),r("text-primary","#"+a[4]),r("text-secondary","#"+a[5]),r("text-muted","#"+a[6]),r("faint","#"+a[6]),r("border","#"+a[7]),r("border-subtle","#"+a[8]),r("line","#"+a[8]),r("card-bg","#"+a[1]),r("card-border","#"+a[7]),r("card-hover","#"+a[2]),r("accent","#"+a[9]),r("accent-hover","#"+a[10]),r("accent-soft","#"+a[9]+"26"),r("accent-border","#"+a[9]+"66"),r("accent-fg","#"+a[0]),r("input-bg","#"+a[0]),r("input-border","#"+a[7]),r("input-focus","#"+a[9])].join("")+"}"}function Y(){var e=u["crack.theme"]||"",t=document.getElementById("mc-theme"),a=Ye(e);if(!a){t&&t.remove();return}t||(t=document.createElement("style"),t.id="mc-theme",(document.head||document.documentElement).appendChild(t)),t.textContent=a}var fe=function(e,t){return window.__TAURI_INTERNALS__.invoke("plugin:fs|write_text_file",t,{headers:{path:encodeURIComponent(e),options:JSON.stringify({baseDir:15})}})},G=async function(e){var t=await s("plugin:fs|read_text_file",{path:e,options:{baseDir:15}}),a=t instanceof ArrayBuffer?new Uint8Array(t):Uint8Array.from(t);return new TextDecoder("utf-8").decode(a)},ve="Config/crack-setup.json",he=["crack.auto_update","crack.stats_overlay","crack.crash_recovery","crack.favorite_game","crack.auto_join","crack.script_code","crack.script_time","crack.block_updates","crack.theme","crack.clip_seconds","crack.auto_repair","discord.rich_presence","window.close_to_tray","window.always_on_top","roblox.auto_execute"];async function be(e){var t={version:w,ts:Date.now(),settings:{},accounts:[]};he.forEach(function(a){u[a]!==void 0&&(t.settings[a]=u[a])}),(p.accounts||[]).forEach(function(a){t.accounts.push({id:a.id,userId:a.userId,username:a.username,displayName:a.displayName,alias:a.alias,description:a.description,gameTarget:a.gameTarget,avatarUrl:a.avatarUrl})}),await fe(ve,new TextEncoder().encode(JSON.stringify(t,null,2))),e.log("Setup saved to Config\\crack-setup.json ("+Object.keys(t.settings).length+" settings, "+t.accounts.length+" accounts).","mc-ok")}async function ge(e){var t=null;try{t=await G(ve)}catch{}if(!t){e.log("No setup file found. Press Export setup first.","mc-bad");return}var a=JSON.parse(t),r=a&&a.settings?a.settings:{},n=0,o;for(o in r)if(he.indexOf(o)>=0)try{await h.set_value(o,r[o]),n++}catch{}e.log("Setup loaded from Config\\crack-setup.json ("+n+" settings).","mc-ok")}async function xe(e,t){try{var a=await s("plugin:path|resolve_directory",{directory:15}),r=String(a).replace(/[\\/]+$/,"")+"\\"+t;await s("plugin:opener|open_path",{path:r}),e.log("Opened "+r,"mc-ok")}catch(n){e.log("Could not open "+t+": "+n,"mc-bad")}}async function Ge(e){await xe(e,"Config\\clips")}async function We(e){await xe(e,"AutoPatch")}async function ye(e){if(!navigator.mediaDevices||!navigator.mediaDevices.getDisplayMedia||typeof MediaRecorder>"u"){e.log("Screen recording is not available in this window.","mc-bad");return}var t=Number(u["crack.clip_seconds"])||15;e.log("Pick the screen to record. Recording "+t+"s…");var a;try{a=await navigator.mediaDevices.getDisplayMedia({video:!0,audio:!1})}catch{e.log("Screen picker closed.","mc-bad");return}var r=new MediaRecorder(a),n=e.root.querySelector('[data-mc="clip"]'),o=[];r.ondataavailable=function(i){i.data&&i.data.size&&o.push(i.data)};var c=new Promise(function(i){r.onstop=i});N=r,n&&(n.textContent="Stop"),r.start(),await Promise.race([I(t*1e3),c]);try{r.stop()}catch{}await c,N=null,n&&(n.textContent="Record clip");try{a.getTracks().forEach(function(i){i.stop()})}catch{}var m=new Blob(o,{type:r.mimeType||"video/webm"}),v=new Uint8Array(await m.arrayBuffer());if(!v.length){e.log("The clip was empty. Try again.","mc-bad");return}var d=new Date,l="Config/clips/clip-"+d.getFullYear()+("0"+(d.getMonth()+1)).slice(-2)+("0"+d.getDate()).slice(-2)+"-"+("0"+d.getHours()).slice(-2)+("0"+d.getMinutes()).slice(-2)+("0"+d.getSeconds()).slice(-2)+".webm";await fe(l,v),e.log("Clip saved: "+l+" ("+Math.round(v.length/1024)+" KB).","mc-ok"),b&&b.success("Clip saved",{message:l})}function _e(e){var t=function(l){return e.querySelector('[data-mc="'+l+'"]')},a=t("out"),r={root:e,out:a,log:function(l,i){if(a){var f=document.createElement("div");f.className="mc-line "+(i||"");var x=i==="mc-ok"?"✓":i==="mc-bad"?"✗":"•";f.innerHTML="<span>"+x+"</span><span>"+R(l)+"</span>",a.appendChild(f),a.scrollTop=a.scrollHeight}}},n=async function(l){if(!p.busy){p.busy=!0;var i=e.querySelectorAll("button.mc-b"),f;for(f=0;f<i.length;f++)i[f].getAttribute("data-mc")!=="clip"&&(i[f].disabled=!0);a&&(a.innerHTML="");try{await l(r)}catch(x){r.log(String(x&&x.message?x.message:x),"mc-bad")}for(p.busy=!1,f=0;f<i.length;f++)i[f].disabled=!1;re(e)}};O=n;var o=function(l,i){l.addEventListener("click",function(){if(l.getAttribute("data-armed")==="1"){l.removeAttribute("data-armed"),l.textContent=l.getAttribute("data-label")||l.textContent,n(i);return}l.setAttribute("data-armed","1"),l.setAttribute("data-label",l.textContent),l.textContent="Click again to confirm",setTimeout(function(){l.getAttribute("data-armed")==="1"&&(l.removeAttribute("data-armed"),l.textContent=l.getAttribute("data-label")||l.textContent)},4e3)})},c=function(l,i,f){var x=t(l);x&&x.addEventListener(i,function(){f(x)})};c("repair","click",function(){n(z)}),c("launch","click",function(){n(De)}),c("diag","click",function(){n(ne)}),c("upd","click",function(){n(oe)}),c("log","click",function(){a&&(a.innerHTML=""),Te(r)});var m=t("restore");m&&o(m,Ne);var v=t("uninstall");v&&o(v,Ve),c("auto","change",function(l){Ae(l.checked)}),c("join","click",function(){n(le)}),c("runnow","click",function(){n(Le)}),c("schedsave","click",function(){n(qe)});var d=function(l,i,f){c(l,"change",function(x){try{h.set_value(i,x.checked)}catch{}f&&f(x.checked)})};d("t-stats","crack.stats_overlay",function(l){l?J():T()}),d("t-crash","crack.crash_recovery"),d("t-rpc","discord.rich_presence"),d("t-tray","window.close_to_tray"),d("t-top","window.always_on_top"),d("t-autoexec","roblox.auto_execute"),d("t-autojoin","crack.auto_join"),d("t-block","crack.block_updates"),d("t-autorepair","crack.auto_repair"),d("t-autotrim","crack.auto_trim"),c("theme","change",function(l){try{h.set_value("crack.theme",l.value)}catch{}Y()}),c("export","click",function(){n(be)}),c("import","click",function(){n(ge)}),c("clip","click",function(){if(N){try{N.stop()}catch{}return}n(ye)}),c("clips","click",function(){n(Ge)}),c("logs","click",function(){n(We)}),c("clipsec","change",function(l){try{h.set_value("crack.clip_seconds",Number(l.value)||15)}catch{}}),c("fav","change",function(l){try{h.set_value("crack.favorite_game",l.value.trim())}catch{}}),c("code","change",function(l){try{h.set_value("crack.script_code",l.value)}catch{}}),c("time","change",function(l){try{h.set_value("crack.script_time",l.value.trim())}catch{}}),re(e)}function W(){if(!document.getElementById("mc-ov")){j();var e=document.createElement("div");e.id="mc-ov";var t=document.createElement("div");t.id="mc-panel",t.innerHTML=te(),e.appendChild(t),document.body.appendChild(e),e.addEventListener("click",function(r){r.target===e&&$()});var a=t.querySelector('[data-mc="close"]');a&&(a.onclick=$),_e(t)}}function $(){var e=document.getElementById("mc-ov");e&&e.remove()}document.addEventListener("click",function(e){var t=e.target;t&&t.closest&&t.closest("#madium-crack-btn")&&(e.preventDefault(),e.stopPropagation(),W())},!0);function we(){var e=document.getElementById("madium-crack-btn"),t=document.getElementById("mc-fab");if(e){t&&t.remove();return}if(!t){j();var a=document.createElement("button");a.id="mc-fab",a.textContent="Crack",a.title="Madium Crack",a.onclick=W,document.body.appendChild(a)}}q&&!q.some(function(e){return e.id==="crack"})&&q.push({id:"crack",label:"Crack",icon:"sparkles",settings:[]});function ke(){var e=document.querySelector(".settings-scroll"),t=document.querySelector("nav button[data-glide-active]"),a=!!(e&&t&&t.textContent.trim()==="Crack"),r=document.getElementById("mc-settings");if(!a){r&&r.remove();return}var n=e.firstElementChild;if(n&&!(r&&r.parentElement===n)){r&&r.remove();var o=document.createElement("div");o.id="mc-settings",o.innerHTML=te();var c=o.querySelector('[data-mc="close"]');c&&(c.style.display="none"),n.appendChild(o),_e(o)}}async function Se(){var e=u["crack.roblox_missing"];if(!(!e||!e.supported||u["crack.auto_repair"]===!1||p.busy)&&!(Date.now()-(Number(u["crack.auto_repair_last"])||0)<18e5)){p.busy=!0;try{await h.set_value("crack.auto_repair_last",Date.now())}catch{}b&&b.warning("Roblox build missing",{message:"Auto-repair is fixing it…"});try{await z({log:function(){}})}catch(t){b&&b.error("Auto-repair failed",{message:String(t)})}p.busy=!1}}async function Ce(){if(u["crack.auto_trim"]===!0&&!(Date.now()-K.last<6e5)){var e=null;try{e=await s("get_memory_status")}catch{return}if(!(!e||(Number(e.roblox_bytes)||0)<3221225472)){K.last=Date.now();try{var t=await s("clean_memory",{areas:["roblox"]});b&&b.success("Freed "+M((t&&t.freed?t.freed:0)/1048576),{message:"Auto-trim: Roblox memory was high"})}catch{}}}}async function $e(){await I(5e3);var e=await H();e&&e.version&&D(e.version,w)>0&&b&&b.info("Crack v"+e.version+" is out",{message:"You have v"+w+". Open the Crack panel to update."})}if(window.__madiumCrack={version:w,open:W,close:$,repair:z,diagnose:ne,checkUpdate:oe,refresh:U,hud:J,hudOff:T,joinFavorite:le,runScript:ue,schedTick:de,cr:k,recordClip:ye,exportSetup:be,importSetup:ge,applyTheme:Y,autoRepair:Se,autoTrim:Ce},h&&h.subscribe)try{h.subscribe(function(e){u=e||{},pe(),Y()})}catch{}j(),U(),Be(),pe(),$e(),we(),ke(),setInterval(we,2e3),setInterval(ke,400),setInterval(U,2e4),setInterval(de,1e4),setInterval(Se,15e3),setInterval(Ce,3e4)})();'''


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
    """Madium app version family of an exe: "4.1.1" for the 151 KB frontend, "4.1.0" for the 135 KB one."""
    a, _ = _read_asset(data)
    if a is None:
        return ""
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

    Exact replacements handle 4.1.0 and 4.1.1; regex fallbacks keep working when a new version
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

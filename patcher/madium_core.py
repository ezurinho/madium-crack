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
CRACK_VERSION = "1.24.0"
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

CRACK_UI_JS = r'''/*__MADIUM_CRACK_UI__*/(function(){if(window.__madiumCrack)return;var _="__VERSION__",J="https://github.com/ezurinho/madium-crack",Ct=J+"/releases/latest/download/version.json",R=__FA__,C=__PT__,b=__SET__,B=__SECTIONS__,v=function(e,t){return window.__TAURI_INTERNALS__.invoke(e,t||{})},M=function(e){return new Promise(function(t){setTimeout(t,e)})},O=function(e){return String(e??"").replace(/[&<>"]/g,function(t){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[t]})},p={accounts:[],launched:{},rejoin:null,release:null,health:null,instances:[],latest:null,busy:!1,newer:""},x={},y={el:null,timer:0,data:[],stats:null},j=null;function I(e,t){var r=String(e).split("."),a=String(t).split("."),n,o;for(n=0;n<Math.max(r.length,a.length);n++)if(o=(parseInt(r[n],10)||0)-(parseInt(a[n],10)||0),o)return o;return 0}var H=null,F=0;function St(){var e=Date.now();if(e-F>1e3){F=e;try{p.launched=JSON.parse(localStorage.getItem("accounts.launched_pids")||"{}")||{}}catch{p.launched={}}}return p.launched||{}}function U(e){var t=p.accounts||[],r,a,n,o=St();if(!t.length)return null;if(e.user_id){for(r=0;r<t.length;r++)if(t[r].userId===e.user_id)return t[r]}for(n in o)if(o[n]===e.pid){for(r=0;r<t.length;r++)if(t[r].id===n)return t[r]}var c=p.rejoin&&p.rejoin.sessions||[];for(r=0;r<c.length;r++)if(c[r].pid===e.pid){for(a=0;a<t.length;a++)if(t[a].id===c[r].accountId)return t[a]}return t.length===1?t[0]:null}R&&(R.title=function(e){var t=U(e);return t?t.displayName||t.username||"PID #"+e.pid:e.in_game&&e.username?e.username:"PID #"+e.pid},R.subtitle=function(e){var t=U(e);return t&&t.username?"@"+t.username+(t.userId?" · ID "+t.userId:""):e.in_game?"In game":"Home screen"},R.avatar=function(e){var t=U(e);return t&&t.avatarUrl?t.avatarUrl:e.in_game&&e.avatar_url?e.avatar_url:""},R.known_user=function(e){var t=U(e);return t?{username:t.username||null,user_id:t.userId||null,avatar_url:t.avatarUrl||null}:e.in_game?{username:e.username==null?null:e.username,user_id:e.user_id==null?null:e.user_id,avatar_url:e.avatar_url==null?null:e.avatar_url}:{username:null,user_id:null,avatar_url:null}});var et={};async function z(){try{p.accounts=await v("list_roblox_accounts")||[]}catch{p.accounts=[]}try{p.rejoin=await v("get_rejoin_state")}catch{}for(var e=0;e<p.accounts.length;e++){var t=p.accounts[e];if(t&&t.id&&!t.avatarUrl&&!et[t.id]){et[t.id]=!0;try{var r=await v("refresh_roblox_account",{accountId:t.id});r&&r.id&&(p.accounts[e]=r)}catch{}}}if(F=0,R&&R.refresh)try{await R.refresh()}catch{}}var Mt=["#mc-fab{position:fixed;right:14px;bottom:44px;z-index:2147482000;display:inline-flex;align-items:center;height:26px;padding:0 10px;border-radius:999px;border:1px solid var(--color-border);background:var(--color-bg-elevated);color:var(--color-text-secondary);font:500 11px var(--font-sans);cursor:pointer;}","#mc-fab:hover{color:var(--color-text-primary)}","#mc-ov{position:fixed;inset:0;z-index:2147483000;display:flex;align-items:center;justify-content:center;background:rgba(0,0,0,.55);font-family:var(--font-sans)}","#mc-panel{width:520px;max-width:94vw;max-height:88vh;display:flex;flex-direction:column;border-radius:16px;border:1px solid var(--color-border);background:var(--color-bg-surface);color:var(--color-text-primary);overflow:hidden;font-size:13px}",".mc-head{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:16px 18px 12px;border-bottom:1px solid var(--color-border)}",".mc-title{font-size:15px;font-weight:600;}",".mc-sub{font-size:11px;color:var(--color-text-muted);margin-top:2px}",".mc-x{display:grid;place-items:center;width:26px;height:26px;border-radius:7px;border:0;background:transparent;color:var(--color-text-muted);cursor:pointer;font-size:13px}",".mc-x:hover{background:var(--color-bg-elevated);color:var(--color-text-primary)}",".mc-body{padding:14px 18px 18px;overflow:auto;display:flex;flex-direction:column;gap:12px}",".mc-grid{display:grid;grid-template-columns:88px 1fr;gap:6px 12px;font-size:12px}",".mc-k{color:var(--color-text-muted)}",".mc-v{color:var(--color-text-primary);word-break:break-word}",".mc-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}",".mc-b{border-radius:8px;border:1px solid var(--color-border);background:var(--color-bg-elevated);color:var(--color-text-primary);font:500 12px var(--font-sans);cursor:pointer}",".mc-b{height:30px;padding:0 12px}",".mc-b:hover{border-color:var(--color-text-muted)}",".mc-b:disabled{opacity:.5;cursor:default}",".mc-primary{background:var(--color-text-primary);color:var(--color-bg-base);border-color:transparent}",".mc-primary:hover{filter:brightness(.92)}",".mc-danger{color:var(--color-danger)}",".mc-tog{display:inline-flex;align-items:center;gap:6px;font-size:12px;color:var(--color-text-secondary);cursor:pointer;}",".mc-out{display:flex;flex-direction:column;gap:4px;font-size:12px;line-height:1.45;max-height:220px;overflow:auto}",".mc-line{display:flex;gap:8px;align-items:flex-start;padding:5px 8px;border-radius:7px;background:var(--color-bg-base);border:1px solid var(--color-border)}",".mc-ok{color:var(--color-success)}",".mc-bad{color:var(--color-warning)}",".mc-line span:last-child{color:var(--color-text-primary)}","#mc-settings{margin-top:16px;border:1px solid var(--color-border);border-radius:14px;background:var(--color-bg-surface);padding:16px 18px}",".mc-sec{font-size:10.5px;font-weight:600;text-transform:uppercase;color:var(--color-text-muted);margin-top:2px}",".mc-togs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px 10px}",".mc-sel{border-radius:8px;border:1px solid var(--color-border);background:var(--color-bg-base);color:var(--color-text-primary);outline:none}",".mc-sel{height:30px;padding:0 8px;font:12px var(--font-sans);flex:1;min-width:0}","#mc-hud{position:fixed;right:14px;bottom:80px;z-index:2147482500;width:238px;border-radius:12px;border:1px solid var(--color-border);background:var(--color-bg-surface);color:var(--color-text-primary);font:11px var(--font-sans);overflow:hidden;}",".mc-hud-head{display:flex;align-items:center;justify-content:space-between;padding:7px 10px;border-bottom:1px solid var(--color-border);cursor:grab;font-weight:600;font-size:11px;}",".mc-hud-head:active{cursor:grabbing}",".mc-hud-x{cursor:pointer;color:var(--color-text-muted);}",".mc-hud-x:hover{color:var(--color-text-primary)}",".mc-hud-body{padding:7px 10px;display:flex;flex-direction:column;gap:3px}",".mc-hud-row{display:flex;justify-content:space-between;gap:8px;color:var(--color-text-muted)}",".mc-hud-row b{color:var(--color-text-primary);font-weight:600}",".mc-hud-cli{display:flex;align-items:center;gap:6px;padding-top:4px;margin-top:3px;border-top:1px solid var(--color-border)}",".mc-hud-pid{flex:1}",".mc-hud-val{color:var(--color-text-muted)}",".mc-hud-sub{color:var(--color-text-muted);padding-left:12px}",".mc-hud-dot{width:6px;height:6px;border-radius:50%;flex-shrink:0}",".mc-hud-dot.on{background:var(--color-success)}",".mc-hud-dot.off{background:var(--color-warning)}",".mc-hud-empty{color:var(--color-text-muted);padding:2px 0}"].join(`
`);function P(){if(!document.getElementById("mc-style")){var e=document.createElement("style");e.id="mc-style",e.textContent=Mt,(document.head||document.documentElement).appendChild(e)}}function at(){return'<div class="mc-head"><div><div class="mc-title">Madium Crack</div><div class="mc-sub">v'+O(_)+' · made by Ezur746</div></div><button class="mc-x" data-mc="close" aria-label="Close">✕</button></div><div class="mc-body"><div class="mc-grid"><div class="mc-k">Crack</div><div class="mc-v" data-mc="v-crack">v'+O(_)+'</div><div class="mc-k">Madium</div><div class="mc-v" data-mc="v-madium">…</div><div class="mc-k">Roblox</div><div class="mc-v" data-mc="v-roblox">…</div><div class="mc-k">Clients</div><div class="mc-v" data-mc="v-clients">…</div><div class="mc-k">Auto-patch</div><div class="mc-v" data-mc="v-watch">…</div><div class="mc-k">Update</div><div class="mc-v" data-mc="v-update">…</div><div class="mc-k">Blocker</div><div class="mc-v" data-mc="v-block">…</div><div class="mc-k">Agent</div><div class="mc-v" data-mc="v-agent">…</div><div class="mc-k">Failed</div><div class="mc-v" data-mc="v-failed">…</div></div><div class="mc-row"><button class="mc-b mc-primary" data-mc="diag">Diagnose</button><button class="mc-b mc-primary" data-mc="repair">Repair everything</button><button class="mc-b" data-mc="agent">Run agent now</button><button class="mc-b" data-mc="upd">Check for update</button><button class="mc-b" data-mc="log">Changelog</button><button class="mc-b" data-mc="logs">Logs</button><button class="mc-b mc-primary" data-mc="watch-start" hidden>Start watcher</button></div><div class="mc-row"><label class="mc-tog"><input type="checkbox" data-mc="auto"><span>Auto-update</span></label><button class="mc-b" data-mc="pause">Pause 1 h</button><button class="mc-b" data-mc="copydiag">Copy diagnostics</button><button class="mc-b mc-danger" data-mc="restore">Restore original</button><button class="mc-b mc-danger" data-mc="uninstall">Uninstall</button></div><div class="mc-sec">Crack extras</div><div class="mc-togs"><label class="mc-tog"><input type="checkbox" data-mc="t-block"><span>Block Roblox updates</span></label><label class="mc-tog"><input type="checkbox" data-mc="t-autorepair"><span>Auto-repair Roblox</span></label><label class="mc-tog"><input type="checkbox" data-mc="t-autorestart"><span>Auto-restart Madium</span></label><label class="mc-tog"><input type="checkbox" data-mc="t-stats"><span>Stats HUD</span></label></div><div class="mc-row"><button class="mc-b" data-mc="clip">Record clip</button><select class="mc-sel" style="max-width:84px" data-mc="clipsec"><option value="15">15s</option><option value="30">30s</option><option value="60">60s</option></select><button class="mc-b" data-mc="clips">Clips folder</button></div><div class="mc-out" data-mc="out"></div></div>'}function At(e){try{v("plugin:opener|open_url",{url:e})}catch{}}async function Y(){try{var e=await v("hub_fetch",{url:Ct}),t=JSON.parse(e);return p.latest=t,t}catch{return null}}function S(e){return e=Math.max(0,Math.round(e)),e<60?e+"s":e<3600?Math.round(e/60)+"m":(e/3600).toFixed(1)+"h"}function G(e){var t=e&&e.update?e.update:null;return t&&!t.ok&&e&&Number(e.latest_ts||0)>Number(t.ts||0)&&(!e.latest||I(e.latest,e.version)<=0)?{ok:!0,error:"",files:[],ts:Number(e.latest_ts||0),stale:!0}:t}async function T(){try{var e=await v("get_roblox_instances")||[],t=0,r=!1,a;for(a=0;a<e.length;a++)e[a].attached&&t++,e[a].in_game&&(r=!0);await gt("Config\\crack-agent-obs.json",JSON.stringify({ts:Date.now(),clients:e.length,attached:t,in_game:r}))}catch{}var n=document.querySelectorAll('[data-mc="v-watch"]');if(!n.length){L();return}var o=null,c=null;try{o=JSON.parse(await w("Config\\crack-watch.json"))}catch{}try{c=JSON.parse(await w("Config\\crack-failed.json"))}catch{}var l=Date.now()/1e3,s,d="mc-bad";if(o&&o.ts){var i=l-Number(o.ts);i<45?(s="running · checked "+S(i)+" ago"+(o.version?" · v"+o.version:""),d="mc-ok"):s="not running · last check "+S(i)+" ago"}else s="no heartbeat yet";for(var u=0;u<n.length;u++)n[u].textContent=s,n[u].className="mc-v "+d;for(var m=document.querySelectorAll('[data-mc="watch-start"]'),f=0;f<m.length;f++)m[f].hidden=d==="mc-ok";var h=document.querySelectorAll('[data-mc="v-update"]'),g=G(o),E="not checked",N="";g?g.ok?(E="ok"+(o&&o.latest?" · latest v"+o.latest:""),N=" mc-ok"):(E="failed: "+(g.error||"unknown error"),N=" mc-bad"):o&&o.latest&&(E="latest v"+o.latest,N=" mc-ok");for(var D=0;D<h.length;D++)h[D].textContent=E,h[D].className="mc-v"+N;for(var V=document.querySelectorAll('[data-mc="v-failed"]'),A=0;A<V.length;A++)V[A].textContent=c&&c.reason?c.reason:"none",V[A].className="mc-v"+(c&&c.reason?" mc-bad":"");W(),L()}async function rt(e){var t=e.log,r,a=null,n=null,o="";t("Starting the auto-patch watcher…");try{n=await v("plugin:path|resolve_directory",{directory:15})}catch{n=null}if(n){o=String(n).replace(/[\\/]+$/,"")+"\\AutoPatch\\MadiumAutoPatch.exe";try{await v("plugin:opener|open_path",{path:o})}catch(c){t("Could not start the watcher: "+c,"mc-bad")}}else t("Could not find the Madium folder.","mc-bad");for(r=0;r<12;r++){await M(1e3);try{a=JSON.parse(await w("Config\\crack-watch.json"))}catch{a=null}if(a&&a.ts&&Date.now()/1e3-Number(a.ts)<20){t("Auto-patch is running (v"+(a.version||"?")+").","mc-ok"),T();return}}t("The watcher did not answer. Run Arreglar-Madium.exe as admin, or start MadiumAutoPatch.exe from "+(o||"AutoPatch")+".","mc-bad"),T()}async function L(){var e=document.querySelectorAll('[data-mc="v-agent"]');if(e.length){var t=null;try{t=JSON.parse(await w("Config\\crack-agent.json"))}catch{}var r=Date.now()/1e3,a,n="mc-bad";if(t&&t.ts){var o=r-Number(t.ts);o>60?a="not running · last check "+S(o)+" ago":t.status==="ok"?(a="checked "+S(o)+" ago · all good",n="mc-ok"):t.status==="fixed"?(a="fixed: "+t.summary+(t.case_no?" (case #"+t.case_no+")":"")+" · "+S(o)+" ago",n="mc-ok"):t.status==="manual"?a="needs manual: "+t.summary+" · "+S(o)+" ago":a=t.summary+" · checked "+S(o)+" ago"}else a="no report yet";if(!t||!t.ts||r-Number(t.ts)>60){var c=null;try{c=JSON.parse(await w("Config\\crack-failed.json"))}catch{}c&&c.reason&&(a="patch failed: "+c.reason,n="mc-bad")}for(var l=0;l<e.length;l++)e[l].textContent=a,e[l].className="mc-v "+n}}async function nt(e){var t=e.log,r=Date.now(),a=null,n;t("Asking the Crack Agent to check everything…");try{await b.set_value("crack.agent_run_requested",r)}catch(h){t("Could not save the request: "+h,"mc-bad");return}for(n=0;n<20;n++){await M(1e3);try{a=JSON.parse(await w("Config\\crack-agent.json"))}catch{a=null}if(a&&Number(a.ts)*1e3>=r-1500)break;a=null}if(!a){t("The agent is busy or the auto-patch is not running.","mc-bad");return}var o=a.cases||[],c;for(n=0;n<o.length;n++)if(o[n].state!=="ok"&&o[n].state!=="fixed"){t((o[n].title||o[n].id)+": "+(o[n].detail||o[n].state),o[n].state==="warn"?"mc-bad":"");var l=o[n].steps||[];for(c=0;c<l.length;c++)t(c+1+". "+l[c])}a.status==="ok"?t("Agent: all good ("+(a.checks||10)+" checks).","mc-ok"):a.status==="fixed"?t("Agent fixed it: "+a.summary+(a.case_no?" (case #"+a.case_no+")":""),"mc-ok"):a.status==="manual"?t("Agent needs a manual fix: "+a.summary,"mc-bad"):t("Agent found something: "+a.summary,"mc-bad");var s=a.history||[];for(n=Math.max(0,s.length-4);n<s.length;n++)t((s[n].ok?"✓ ":"✗ ")+s[n].id+" — "+s[n].detail,s[n].ok?"mc-ok":"mc-bad");var d=a.learned||{},i=Object.keys(d),u=0;for(n=0;n<i.length&&u<3;n++){var m=d[i[n]],f=m&&m.best?(m.fixes||{})[m.best]:null;!f||!(f.ok||f.fail)||(t("Agent learned: "+i[n]+" → "+m.best+" ("+(f.ok||0)+"/"+((f.ok||0)+(f.fail||0))+")","mc-ok"),u++)}L()}async function ot(e){var t=e.log,r=(e.root?e.root.querySelector('[data-mc="repair"]'):null)||document.querySelector('#mc-panel [data-mc="repair"]');r&&(r.disabled=!0),t("Asking the watcher to repair everything…");try{try{await b.set_value("crack.repair_requested",1)}catch(h){t("Could not save the request: "+h,"mc-bad");return}var a=Date.now(),n=0,o=null,c;for(c=0;c<90;c++){await M(1e3);var l=null;try{l=JSON.parse(await w("Config\\crack-repair.json"))}catch{l=null}if(!(!l||l.ts&&Number(l.ts)*1e3<a-3e3)){if(l.state==="running"){var s=l.steps||[];for(s.length<n&&(n=0);n<s.length;n++){var d=s[n]||{};t((d.ok===!1?"✗ ":"✓ ")+(d.name||"step")+(d.detail?" — "+d.detail:""),d.ok===!1?"mc-bad":"mc-ok")}}else if(l.state==="done"){o=l;break}}}if(!o){t("The watcher did not answer. Try again in a minute.","mc-bad");return}var i=o.steps||[],u=0,m=[];for(c=0;c<i.length;c++){var f=i[c]||{};f.ok===!1?m.push(f):u++}for(t("Repair done: "+u+" ok, "+m.length+" failed",m.length?"mc-bad":"mc-ok"),c=0;c<m.length;c++)t("✗ "+(m[c].name||"step")+(m[c].detail?" — "+m[c].detail:""),"mc-bad");m.length||t("Everything is repaired.","mc-ok")}finally{r&&(r.disabled=!1)}}async function ct(e){var t=null,r=null,a=[],n;try{t=await v("get_madium_release")}catch{}try{r=await v("inspect_install_health",{path:null})}catch{}try{a=await v("get_roblox_instances")||[]}catch{}if(p.release=t,p.health=r,p.instances=a,!!e){var o=function(u,m){var f=e.querySelector('[data-mc="'+u+'"]');f&&(f.textContent=m)},c=t&&t.Versions&&t.Versions.Software?t.Versions.Software:"?",l=t&&t.Versions&&t.Versions.FileVersion?t.Versions.FileVersion:"",s=r&&r.install&&r.install.file_version||"",d=r&&r.install?!!r.install.patched:!1,i=0;for(n=0;n<a.length;n++)a[n].attached&&i++;o("v-madium",c),o("v-roblox",(s||l||"?")+(d?" · patched":" · not patched")+(l&&s&&s!==l?" · Madium supports "+l:"")),o("v-clients",i+" attached / "+a.length+" running"),X(e),T()}}function it(){var e=x["crack.block_pause"];return typeof e=="number"&&e>Date.now()/1e3?e:0}function Bt(){return document.getElementById("mc-panel")||document.getElementById("mc-settings")}function W(){for(var e=document.querySelectorAll("#mc-panel,#mc-settings"),t=0;t<e.length;t++)X(e[t])}function X(e){if(e){var t=function(d,i){var u=e.querySelector('[data-mc="'+d+'"]');u&&(u.checked=!!i)};t("auto",x["crack.auto_update"]!==!1),t("t-stats",x["crack.stats_overlay"]===!0),t("t-block",x["crack.block_updates"]!==!1),t("t-autorepair",x["crack.auto_repair"]!==!1),t("t-autorestart",x["crack.auto_restart"]!==!1);var r=x["crack.roblox_blocked"],a=x["crack.roblox_missing"],n=x["crack.app_pending"],o=it(),c=function(d,i){var u=e.querySelector('[data-mc="'+d+'"]');u&&(u.textContent=i)};c("v-block",x["crack.block_updates"]===!1?"off":o?"paused "+$(o-Date.now()/1e3):n?"paused · Madium "+n+" update pending":a&&a.supported?"missing "+a.supported:r&&r.version?"on · blocked "+r.version:"on");var l=e.querySelector('[data-mc="pause"]');l&&(l.textContent=o?"Paused "+$(o-Date.now()/1e3):"Pause 1 h");var s=e.querySelector('[data-mc="clipsec"]');s&&(s.value=String(Number(x["crack.clip_seconds"])||15))}}function lt(e){var t=it(),r=t?0:Math.floor(Date.now()/1e3)+3600;x["crack.block_pause"]=r;try{b.set_value("crack.block_pause",r)}catch{}W(),e.log(r?"Roblox updates unblocked for 1 hour.":"Roblox update block is back on.","mc-ok")}async function st(e){var t=null,r=null,a=null,n=null,o="";try{t=await v("get_madium_release")}catch{}try{r=await v("inspect_install_health",{path:null})}catch{}try{a=JSON.parse(await w("Config\\crack-watch.json"))}catch{}try{n=JSON.parse(await w("AutoPatch\\crack_version.json"))}catch{}try{o=await w("AutoPatch\\autopatch.log")}catch{}var c=t&&t.Versions&&t.Versions.Software?t.Versions.Software:"?",l=t&&t.Versions&&t.Versions.FileVersion?t.Versions.FileVersion:"?",s=r&&r.install||{},d=G(a),i=Date.now()/1e3,u="Update "+(d?d.ok?"ok":"failed: "+(d.error||"?"):"not checked");u+=" · latest "+(a&&a.latest||p.latest&&p.latest.version||"?"),a&&a.latest_ts&&(u+=" · checked "+S(i-Number(a.latest_ts))+" ago");var m=["Madium Crack v"+_+" · Madium "+c+" · supports Roblox "+l,"Roblox "+(s.file_version||"?")+(s.patched?" patched":" not patched"),"Crack files v"+(n&&n.version||"?")+" · watcher v"+(a&&a.version||"?")+" · latest "+(a&&a.latest||p.latest&&p.latest.version||"?"),"Madium exe sha256 "+(s.sha256||a&&a.sha256||"?"),u],f=String(o||"").split(/\r?\n/).filter(function(g){return g.trim()}).slice(-8);m.push("--- log ---");for(var h=0;h<f.length;h++)m.push(f[h]);try{if(!navigator.clipboard||!navigator.clipboard.writeText)throw new Error("no clipboard");await navigator.clipboard.writeText(m.join(`
`)),e.log("Diagnostics copied to the clipboard.","mc-ok")}catch(g){e.log("Could not copy diagnostics: "+g,"mc-bad")}}async function Rt(){var e=null,t=null,r=[],a;try{e=await v("get_madium_release")}catch{}try{t=await v("inspect_install_health",{path:null})}catch{}try{r=await v("list_installed_versions")||[]}catch{}var n=e&&e.Versions?e.Versions.FileVersion:null;if(n){for(a=0;a<r.length;a++)if(r[a]&&r[a].path&&r[a].file_version===n)return r[a].path;return t&&t.install&&t.install.valid&&t.install.path&&t.install.file_version===n?t.install.path:null}if(t&&t.install&&t.install.valid&&t.install.path)return t.install.path;for(a=0;a<r.length;a++)if(r[a]&&r[a].path)return r[a].path;return null}async function ut(e){var t=e.log;t("Closing Roblox…");try{await v("kill_roblox")}catch{}await M(900),t("Checking the Roblox install…");var r=null,a=[],n;try{r=await v("get_madium_release")}catch{}var o=r&&r.Versions?r.Versions.FileVersion:null;if(r&&r.Versions&&r.Versions.Software&&I(r.Versions.Software,"__MADIUM_VER__")>0){t("This crack is for Madium __MADIUM_VER__. Madium "+r.Versions.Software+" is out, so Roblox was not changed.","mc-bad");return}if(x["crack.app_pending"]){t("Your Madium app is still older than this crack (for Madium __MADIUM_VER__). Open Madium and update it first, then repair Roblox from Madium → Versions.","mc-bad");return}var c=await Rt();if(!c){t("Looking for Roblox…");try{var l=await v("detect_roblox_install",{launcher:"roblox"});l&&l.valid&&(!o||!l.file_version||l.file_version===o)&&(c=l.path)}catch{}}if(!c){t("Roblox build "+(o||"supported")+" is missing. Downloading it…");try{await b.set_value("crack.block_pause",Math.floor(Date.now()/1e3)+600)}catch{}t("Pausing the Roblox update block for the download…"),await M(6500);try{await v("download_roblox_version",{version:r&&r.Versions?r.Versions.Roblox:o,launcher:"roblox"})}catch(s){t("Download failed: "+s,"mc-bad")}try{await v("install_roblox_client",{launcher:"roblox"})}catch(s){t("Install failed: "+s,"mc-bad")}try{await b.set_value("crack.block_pause",0)}catch{}try{a=await v("list_installed_versions")||[]}catch{}for(n=0;n<a.length;n++)if(a[n]&&a[n].path&&(a[n].file_version===o||r&&r.Versions&&a[n].version===r.Versions.Roblox)){c=a[n].path;break}}if(!c)throw new Error("Roblox install not found. Open Madium → Versions and install Roblox first.");t("Installing Madium files into "+c+"…"),await v("patch_roblox_install",{path:c}),t("Launching Roblox…"),await v("launch_roblox_install",{path:c}),t("Done. Roblox is patched and starting.","mc-ok"),C&&C.success("Repair done",{message:"Roblox is patched and starting."})}async function dt(e){var t=e.log,r=p.release,a=p.health,n=p.instances||[],o;try{r=await v("get_madium_release")}catch{}try{a=await v("inspect_install_health",{path:null})}catch{}try{n=await v("get_roblox_instances")||[]}catch{}var c=0,l=function(k,Jt){k||c++,t(Jt,k?"mc-ok":"mc-bad")};l(!!(a&&a.install&&a.install.valid),a&&a.install&&a.install.valid?"Madium install: "+a.install.path:"Madium install not found"),a&&a.checks&&a.checks.forEach(function(k){l(!!k.passed,(k.label||k.id||"check")+(k.passed?"":k.detail?" — "+k.detail:""))});var s=0;for(o=0;o<n.length;o++)n[o].attached&&s++;l(n.length===0||s>0,n.length===0?"No Roblox client is running":s+" of "+n.length+" Roblox client(s) attached"),n.length>s&&t("A Roblox client is running but not attached. Close it and open Roblox again from Madium.","mc-bad");var d=r&&r.Versions?r.Versions.FileVersion:null,i=a&&a.install?a.install.file_version:null;d&&i&&l(i===d,"Roblox build "+i+(i===d?" matches Madium "+(r.Versions.Software||""):" — Madium supports "+d)),d&&!i&&t("Roblox build "+d+" is missing. Open Madium → Versions → Install or repair.","mc-bad");var u=null;try{u=await v("get_running_roblox_version")}catch{}u&&t("Running Roblox: "+(typeof u=="string"?u:u.version||u.id||JSON.stringify(u)));var m=await Y();if(m&&m.version){var f=I(m.version,_)>0;l(!f,"Crack v"+_+(f?" — v"+m.version+" is available":" is the latest"))}else t("Could not check GitHub for crack updates.");var h=null,g=null;try{h=JSON.parse(await w("Config\\crack-watch.json"))}catch{}try{g=JSON.parse(await w("Config\\crack-agent.json"))}catch{}var E=Date.now()/1e3;if(h&&h.ts){var N=E-Number(h.ts);l(N<45,N<45?"Auto-patch: running · v"+(h.version||"?"):"Auto-patch is not running (last check "+S(N)+" ago)");var D=G(h);D&&!D.ok?l(!1,"Update failed: "+(D.error||"unknown error")):h.latest&&l(!0,"Update check: latest v"+h.latest)}else l(!1,"Auto-patch: no heartbeat yet");if(g&&g.ts){var V=E-Number(g.ts);V>60?l(!1,"Agent is not running (last check "+S(V)+" ago)"):g.status==="ok"?l(!0,"Agent: all good"):g.status==="fixed"?l(!0,"Agent fixed: "+(g.summary||"")):l(!1,"Agent: "+(g.summary||g.status||"needs attention"))}else l(!1,"Agent: no report yet");var A=null;try{A=JSON.parse(await w("Config\\crack-failed.json"))}catch{}A&&A.reason&&l(!1,"Last patch failed: "+A.reason),t(c?c+" thing(s) need attention.":"Everything looks good.",c?"mc-bad":"mc-ok")}async function mt(e){var t=e.log;t("Checking GitHub for a new crack version…");var r=await Y(),a=r&&r.version?String(r.version):null;if(!a){t("The app could not reach GitHub. Asking the auto-patch…");try{await b.set_value("crack.update_check_requested",Date.now())}catch{}for(var n=0;n<12;n++){await M(2e3);var o=null;try{o=JSON.parse(await w("Config\\crack-watch.json"))}catch{}if(o&&o.latest&&Number(o.latest_ts||0)*1e3>=Date.now()-6e4){a=String(o.latest);break}}}if(!a){t("Could not reach GitHub. Try again later.","mc-bad");return}if(I(a,_)>0){t("New version v"+a+" is out! You have v"+_+".","mc-ok");var c=document.createElement("button");c.className="mc-b mc-primary",c.textContent="Update now",c.onclick=function(){H?H(function(){return pt(e,a)}):pt(e,a)},e.out.appendChild(c);var l=document.createElement("button");l.className="mc-b",l.textContent="Open download page",l.onclick=function(){At(J+"/releases/latest")},e.out.appendChild(l)}else t("You are on the latest version (v"+_+").","mc-ok")}async function pt(e,t){e.log("Asking the auto-patch to update to v"+t+"…");try{await b.set_value("crack.update_requested",Date.now())}catch(u){e.log("Could not save the request: "+u,"mc-bad");return}e.log("Downloading v"+t+"… the auto-patch re-patches Madium when it finishes.");for(var r=Date.now(),a=null,n=0;n<45;n++){await M(2e3);var o=null;try{o=await w("AutoPatch\\crack_version.json")}catch{}var c=null;try{c=o?JSON.parse(o).version:null}catch{}if(c&&I(c,t)>=0){e.log("Updated to v"+c+". Restarting Madium…","mc-ok");var l=document.querySelector("#mc-panel .mc-sub");l&&(l.textContent="v"+c+" · made by Ezur746");var s=document.querySelector('#mc-panel [data-mc="v-crack"]');s&&(s.textContent="v"+c);return}var d=null;try{d=JSON.parse(await w("Config\\crack-watch.json"))}catch{}var i=d&&d.update;if(i&&Number(i.ts||0)*1e3>=r-3e3&&(i.ok||i.error)){a=i;break}}if(a){a.ok?e.log("Update done: files for v"+t+" are ready.","mc-ok"):e.log("Update failed: "+(a.error||"unknown error"),"mc-bad");return}e.log("The update is still running in the background. Restart Madium in a minute to see the new version.","mc-bad")}async function Nt(e){var t=null,r=null;try{t=await v("hub_fetch",{url:J.replace("github.com","api.github.com/repos")+"/releases/latest"})}catch{}try{r=JSON.parse(t).body}catch{}if(!r){e.log("Could not load the changelog from GitHub. You are on v"+_+".","mc-bad");return}r.split(`
`).forEach(function(a){a=a.trim(),a&&e.log(a.replace(/^-\s*/,""),a.indexOf("Madium Crack")===0?"mc-ok":"")})}function Dt(e){try{b&&b.set_value&&b.set_value("crack.auto_update",!!e)}catch{}}async function Et(e){e.log("Asking AutoPatch to restore the original Madium.exe…");try{await b.set_value("crack.restore_requested",Date.now())}catch(t){e.log("Could not save the request: "+t,"mc-bad");return}setTimeout(function(){try{b.set_value("crack.restore_requested",0)}catch{}},2e4),e.log("Done. Madium.exe will be restored in a few seconds. Restart Madium after that.","mc-ok")}async function It(e){var t=null;try{t=await v("inspect_install_health",{path:null})}catch{}var r=t&&t.install?t.install.path:null;if(r)try{await v("unpatch_roblox_install",{path:r}),e.log("Roblox files restored.","mc-ok")}catch(a){e.log("Roblox restore failed: "+a,"mc-bad")}try{await b.set_value("crack.uninstall_requested",Date.now())}catch(a){e.log("Could not save the request: "+a,"mc-bad");return}setTimeout(function(){try{b.set_value("crack.uninstall_requested",0)}catch{}},2e4),e.log("Madium.exe will be restored and the auto-patch task removed in a few seconds.","mc-ok")}function Tt(e){return e=Number(e)||0,e>=1024?(e/1024).toFixed(1)+" GB":Math.round(e)+" MB"}function $(e){if(e=Math.max(0,Math.round(e)),e<60)return e+"s";var t=Math.floor(e/60);return t<60?t+"m":Math.floor(t/60)+"h "+t%60+"m"}function ft(){return x["crack.stats_overlay"]===!0}function Vt(){try{return JSON.parse(localStorage.getItem("madium.crack.hud")||"null")}catch{return null}}function Ot(e,t){try{localStorage.setItem("madium.crack.hud",JSON.stringify({x:e,y:t}))}catch{}}function qt(){if(!(!y||!y.el)){var e=y.el.querySelector('[data-hud="body"]');if(e){var t=y.data||[],r,a=0,n="";for(r=0;r<t.length;r++)t[r]&&t[r].attached&&a++;n+='<div class="mc-hud-row"><span>Clients</span><b>'+a+" / "+t.length+"</b></div>";var o=y.stats;if(o&&o.at&&Date.now()/1e3-(o.tel_ts||o.at)<180){var c=o.fps!=null?Math.round(o.fps):"—",l=o.ping!=null?Math.round(o.ping)+" ms":"—";o.fps_min!=null&&(c+=" · min "+Math.round(o.fps_min)),o.ping_max!=null&&(l+=" · max "+Math.round(o.ping_max)),n+='<div class="mc-hud-row"><span>FPS</span><b>'+c+'</b></div><div class="mc-hud-row"><span>Ping</span><b>'+l+"</b></div>",o.gpu!=null&&(n+='<div class="mc-hud-row"><span>GPU</span><b>'+Math.round(o.gpu*10)/10+" ms</b></div>")}for(r=0;r<t.length;r++){var s=t[r]||{},d=Number(s.start_time)||0,i=d>1e12?d:d>1e9?d*1e3:0,u=i&&i<Date.now()?$((Date.now()-i)/1e3):"";n+='<div class="mc-hud-cli"><span class="mc-hud-dot '+(s.attached?"on":"off")+'"></span><span class="mc-hud-pid">PID '+O(s.pid)+'</span><span class="mc-hud-val">'+Tt(s.memory_mb||0)+(s.cpu_percent!=null?" · "+Number(s.cpu_percent).toFixed(1)+"%":"")+"</span></div>",(s.in_game||u)&&(n+='<div class="mc-hud-sub">'+(s.in_game?"In game":"Home")+(u?" · "+u:"")+"</div>")}t.length||(n+='<div class="mc-hud-empty">No Roblox client running</div>'),e.innerHTML=n}}}async function vt(){if(!ft()){q();return}var e=[],t=null;try{e=await v("get_roblox_instances")||[]}catch{}try{t=JSON.parse(await w("Config/crack-stats.json"))}catch{}y.data=e,y.stats=t,qt()}function jt(e){var t=e.querySelector('[data-hud="drag"]');t&&t.addEventListener("mousedown",function(r){if(!(r.target&&r.target.getAttribute&&r.target.getAttribute("data-hud")==="close")){r.preventDefault();var a=e.getBoundingClientRect(),n=r.clientX-a.left,o=r.clientY-a.top,c=function(s){var d=Math.max(0,Math.min(window.innerWidth-60,s.clientX-n)),i=Math.max(0,Math.min(window.innerHeight-30,s.clientY-o));e.style.left=d+"px",e.style.top=i+"px",e.style.right="auto",e.style.bottom="auto"},l=function(){document.removeEventListener("mousemove",c),document.removeEventListener("mouseup",l);var s=e.getBoundingClientRect();Ot(Math.round(s.left),Math.round(s.top))};document.addEventListener("mousemove",c),document.addEventListener("mouseup",l)}})}function K(){if(y&&!(y.el&&document.body.contains(y.el))){P();var e=document.createElement("div");e.id="mc-hud",e.innerHTML='<div class="mc-hud-head" data-hud="drag"><span>Stats v'+O(_)+'</span><span class="mc-hud-x" data-hud="close">✕</span></div><div class="mc-hud-body" data-hud="body"></div>',document.body.appendChild(e),y.el=e;var t=Vt();t&&typeof t.x=="number"&&(e.style.left=t.x+"px",e.style.top=t.y+"px",e.style.right="auto",e.style.bottom="auto");var r=e.querySelector('[data-hud="close"]');r&&r.addEventListener("click",function(){try{b.set_value("crack.stats_overlay",!1)}catch{}q()}),jt(e),y.timer||(y.timer=setInterval(vt,2e3)),vt()}}function q(){y&&(y.timer&&(clearInterval(y.timer),y.timer=0),y.el&&(y.el.remove(),y.el=null))}function ht(){ft()?K():q()}var gt=function(e,t){return window.__TAURI_INTERNALS__.invoke("plugin:fs|write_text_file",t,{headers:{path:encodeURIComponent(e),options:JSON.stringify({baseDir:15})}})},w=async function(e){var t=await v("plugin:fs|read_text_file",{path:e,options:{baseDir:15}}),r=t instanceof ArrayBuffer?new Uint8Array(t):Uint8Array.from(t);return new TextDecoder("utf-8").decode(r)};async function bt(e,t){try{var r=await v("plugin:path|resolve_directory",{directory:15}),a=String(r).replace(/[\\/]+$/,"")+"\\"+t;await v("plugin:opener|open_path",{path:a}),e.log("Opened "+a,"mc-ok")}catch(n){e.log("Could not open "+t+": "+n,"mc-bad")}}async function Ut(e){await bt(e,"Config\\clips")}async function Pt(e){await bt(e,"AutoPatch")}async function yt(e){var t=null;try{t=await w("AutoPatch\\autopatch.log")}catch{}var r=String(t||"").split(/\r?\n/).filter(function(n){return n.trim()});r.length?r.slice(-12).forEach(function(n){e.log(n.length>220?n.slice(0,220)+"…":n)}):e.log("No auto-patch log yet.","mc-bad");var a=document.createElement("button");a.className="mc-b",a.textContent="Open folder",a.onclick=function(){Pt(e)},e.out.appendChild(a)}async function xt(e){if(!navigator.mediaDevices||!navigator.mediaDevices.getDisplayMedia||typeof MediaRecorder>"u"){e.log("Screen recording is not available in this window.","mc-bad");return}var t=Number(x["crack.clip_seconds"])||15;e.log("Pick the screen to record. Recording "+t+"s…");var r;try{r=await navigator.mediaDevices.getDisplayMedia({video:!0,audio:!1})}catch{e.log("Screen picker closed.","mc-bad");return}var a=new MediaRecorder(r),n=e.root.querySelector('[data-mc="clip"]'),o=[];a.ondataavailable=function(u){u.data&&u.data.size&&o.push(u.data)};var c=new Promise(function(u){a.onstop=u});j=a,n&&(n.textContent="Stop"),a.start(),await Promise.race([M(t*1e3),c]);try{a.stop()}catch{}await c,j=null,n&&(n.textContent="Record clip");try{r.getTracks().forEach(function(u){u.stop()})}catch{}var l=new Blob(o,{type:a.mimeType||"video/webm"}),s=new Uint8Array(await l.arrayBuffer());if(!s.length){e.log("The clip was empty. Try again.","mc-bad");return}var d=new Date,i="Config/clips/clip-"+d.getFullYear()+("0"+(d.getMonth()+1)).slice(-2)+("0"+d.getDate()).slice(-2)+"-"+("0"+d.getHours()).slice(-2)+("0"+d.getMinutes()).slice(-2)+("0"+d.getSeconds()).slice(-2)+".webm";await gt(i,s),e.log("Clip saved: "+i+" ("+Math.round(s.length/1024)+" KB).","mc-ok"),C&&C.success("Clip saved",{message:i})}function kt(e){var t=function(i){return e.querySelector('[data-mc="'+i+'"]')},r=t("out"),a={root:e,out:r,log:function(i,u){if(r){var m=document.createElement("div");m.className="mc-line "+(u||"");var f=u==="mc-ok"?"✓":u==="mc-bad"?"✗":"•";m.innerHTML="<span>"+f+"</span><span>"+O(i)+"</span>",r.appendChild(m),r.scrollTop=r.scrollHeight;var h=e.querySelector(".mc-body");h&&(h.scrollTop=h.scrollHeight)}}},n=async function(i){if(!p.busy){p.busy=!0;var u=e.querySelectorAll("button.mc-b"),m;for(m=0;m<u.length;m++)u[m].getAttribute("data-mc")!=="clip"&&(u[m].disabled=!0);r&&(r.innerHTML="");try{await i(a)}catch(f){a.log(String(f&&f.message?f.message:f),"mc-bad")}for(p.busy=!1,m=0;m<u.length;m++)u[m].disabled=!1;ct(e)}};H=n;var o=function(i,u){i.addEventListener("click",function(){if(i.getAttribute("data-armed")==="1"){i.removeAttribute("data-armed"),i.textContent=i.getAttribute("data-label")||i.textContent,n(u);return}i.setAttribute("data-armed","1"),i.setAttribute("data-label",i.textContent),i.textContent="Click again to confirm",setTimeout(function(){i.getAttribute("data-armed")==="1"&&(i.removeAttribute("data-armed"),i.textContent=i.getAttribute("data-label")||i.textContent)},4e3)})},c=function(i,u,m){var f=t(i);f&&f.addEventListener(u,function(){m(f)})};c("diag","click",function(){n(dt)}),c("repair","click",function(){n(ot)}),c("upd","click",function(){n(mt)}),c("log","click",function(){r&&(r.innerHTML=""),Nt(a)}),c("logs","click",function(){r&&(r.innerHTML=""),yt(a)}),c("agent","click",function(){n(nt)}),c("watch-start","click",function(){n(rt)});var l=t("restore");l&&o(l,Et);var s=t("uninstall");s&&o(s,It),c("auto","change",function(i){Dt(i.checked)}),c("pause","click",function(){lt(a)}),c("copydiag","click",function(){st(a)});var d=function(i,u,m){c(i,"change",function(f){try{b.set_value(u,f.checked)}catch{}m&&m(f.checked)})};d("t-stats","crack.stats_overlay",function(i){i?K():q()}),d("t-block","crack.block_updates"),d("t-autorepair","crack.auto_repair"),d("t-autorestart","crack.auto_restart"),c("clip","click",function(){if(j){try{j.stop()}catch{}return}n(xt)}),c("clips","click",function(){n(Ut)}),c("clipsec","change",function(i){try{b.set_value("crack.clip_seconds",Number(i.value)||15)}catch{}}),ct(e)}function Q(){if(!document.getElementById("mc-ov")){P();var e=document.createElement("div");e.id="mc-ov";var t=document.createElement("div");t.id="mc-panel",t.innerHTML=at(),e.appendChild(t),document.body.appendChild(e),e.addEventListener("click",function(a){a.target===e&&Z()});var r=t.querySelector('[data-mc="close"]');r&&(r.onclick=Z),kt(t)}}function Z(){var e=document.getElementById("mc-ov");e&&e.remove()}document.addEventListener("click",function(e){var t=e.target;t&&t.closest&&t.closest("#madium-crack-btn")&&(e.preventDefault(),e.stopPropagation(),Q())},!0);function tt(){var e=document.getElementById("madium-crack-btn"),t=document.getElementById("mc-fab");if(e){t&&t.remove();var r="Crack"+(p.newer?" •":"");e.textContent!==r&&(e.textContent=r),e.title=p.newer?"Madium Crack · v"+p.newer+" is out":"Madium Crack";return}t||(P(),t=document.createElement("button"),t.id="mc-fab",t.onclick=Q,document.body.appendChild(t));var a="Crack"+(p.newer?" •":"");t.textContent!==a&&(t.textContent=a),t.title=p.newer?"Madium Crack · v"+p.newer+" is out":"Madium Crack"}B&&!B.some(function(e){return e.id==="crack"})&&B.push({id:"crack",label:"Crack",icon:"sparkles",settings:[]});function wt(){var e=document.querySelector(".settings-scroll"),t=document.querySelector("nav button[data-glide-active]"),r=!!(e&&t&&t.textContent.trim()==="Crack"),a=document.getElementById("mc-settings");if(!r){a&&a.remove();return}var n=e.firstElementChild;if(n&&!(a&&a.parentElement===n)){a&&a.remove();var o=document.createElement("div");o.id="mc-settings",o.innerHTML=at();var c=o.querySelector('[data-mc="close"]');c&&(c.style.display="none"),n.appendChild(o),kt(o)}}async function _t(){var e=x["crack.roblox_missing"];if(!(!e||!e.supported||x["crack.auto_repair"]===!1||p.busy)&&!(Date.now()-(Number(x["crack.auto_repair_last"])||0)<18e5)){p.busy=!0;try{await b.set_value("crack.auto_repair_last",Date.now())}catch{}C&&C.warning("Roblox build missing",{message:"Auto-repair is fixing it…"});try{await ut({log:function(){}})}catch(t){C&&C.error("Auto-repair failed",{message:String(t)})}p.busy=!1}}async function Lt(){await M(5e3);var e=await Y();e&&e.version&&I(e.version,_)>0&&(p.newer=e.version,tt(),C&&C.info("Crack v"+e.version+" is out",{message:"You have v"+_+". Open the Crack panel to update."}))}if(window.__madiumCrack={version:_,open:Q,close:Z,repair:ut,repairRun:ot,diagnose:dt,checkUpdate:mt,refresh:z,hud:K,hudOff:q,recordClip:xt,autoRepair:_t,watchTick:T,showLog:yt,agentTick:L,agentRun:nt,watcherStart:rt,copyDiag:st,pauseBlock:lt,applySettings:X},b&&b.subscribe)try{b.subscribe(function(e){x=e||{},ht(),W()})}catch{}P(),z(),ht(),Lt(),tt(),wt(),T(),setInterval(tt,2e3),setInterval(wt,400),setInterval(z,2e4),setInterval(_t,15e3),setInterval(T,4e3)})();'''


_PROC_CACHE = {"ts": 0.0, "procs": None}
PROC_SNAPSHOT_TTL = 1.0


def _snapshot_procs(max_age=None):
    """Cached Toolhelp snapshot {pid: (lower_name, ppid)}. Never spawns a process."""
    import ctypes
    import ctypes.wintypes as wt
    if max_age is None:
        max_age = PROC_SNAPSHOT_TTL
    now = time.time()
    cached = _PROC_CACHE.get("procs")
    if cached is not None and now - float(_PROC_CACHE.get("ts") or 0) < max_age:
        return cached
    try:
        class PROCESSENTRY32W(ctypes.Structure):
            _fields_ = [
                ("dwSize", wt.DWORD), ("cntUsage", wt.DWORD), ("th32ProcessID", wt.DWORD),
                ("th32DefaultHeapID", ctypes.c_size_t), ("th32ModuleID", wt.DWORD), ("cntThreads", wt.DWORD),
                ("th32ParentProcessID", wt.DWORD), ("pcPriClassBase", ctypes.c_long), ("dwFlags", wt.DWORD),
                ("szExeFile", wt.WCHAR * 260),
            ]
        k32 = ctypes.windll.kernel32
        k32.CreateToolhelp32Snapshot.restype = wt.HANDLE
        k32.CreateToolhelp32Snapshot.argtypes = [wt.DWORD, wt.DWORD]
        k32.Process32FirstW.restype = wt.BOOL
        k32.Process32FirstW.argtypes = [wt.HANDLE, ctypes.c_void_p]
        k32.Process32NextW.restype = wt.BOOL
        k32.Process32NextW.argtypes = [wt.HANDLE, ctypes.c_void_p]
        k32.CloseHandle.restype = wt.BOOL
        k32.CloseHandle.argtypes = [wt.HANDLE]
        snap = k32.CreateToolhelp32Snapshot(0x2, 0)
        if not snap or int(snap) == ctypes.c_void_p(-1).value:
            return None
        out = {}
        try:
            entry = PROCESSENTRY32W()
            entry.dwSize = ctypes.sizeof(PROCESSENTRY32W)
            if not k32.Process32FirstW(snap, ctypes.byref(entry)):
                return None
            while True:
                out[int(entry.th32ProcessID)] = (entry.szExeFile.lower(), int(entry.th32ParentProcessID))
                if not k32.Process32NextW(snap, ctypes.byref(entry)):
                    break
        finally:
            k32.CloseHandle(snap)
        _PROC_CACHE["ts"] = now
        _PROC_CACHE["procs"] = out
        return out
    except Exception:
        return None


def list_process_names():
    """Lower-case names of running processes from the cached Toolhelp snapshot."""
    snap = _snapshot_procs()
    if not snap:
        return set()
    return {name for name, _ppid in snap.values()}


def find_process_pids(name):
    """Running PIDs for name from the cached Toolhelp snapshot."""
    snap = _snapshot_procs()
    if not snap:
        return []
    low = name.lower()
    return [pid for pid, (pname, _ppid) in snap.items() if pname == low]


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
    if nsec <= 0 or sec_off + nsec * 40 > len(data):
        return None
    sections = []
    for i in range(nsec):
        p = sec_off + i * 40
        name = data[p:p + 8].rstrip(b"\0")
        vsize, vaddr, rsize, roff = struct.unpack_from("<IIII", data, p + 8)
        if rsize and roff + rsize > len(data):
            return None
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
    cands = []
    for m in pattern_regex(PATCH_B2_PATTERN).finditer(window):
        pos = start + m.start()
        je = pos + 8
        rel = struct.unpack_from("<i", data, je + 2)[0]
        tgt = je + 6 + rel
        if pos < tgt < pos + 0x1000 and data[pos + 21:pos + 24] == b"\x48\x8b\x8d":
            cands.append(pos)
    return cands[0] if len(cands) == 1 else None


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
    b = app_build(data) or "?"
    return None, "Madium %s is not supported yet (this crack is for %s). Press Check for update." % (b, MADIUM_VERSION_FALLBACK)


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


KNOWN_ASSET_FP = {
    "77892c603fef9e8767ea96f857aa6b0ff429d09e180f9bc5843221daf2c60d0a": "4.1.2",
    "2bd3b4528fa0583302712eb79acd60758a9ff2d6a773d71c4558c51dc72e78ce": "4.1.1",
    "dd6c54f2a1559e66f2c5249b2f7d8b168a6ca9cad42a673eab8118714b511fcc": "4.1.0",
}


def _asset_fingerprint(text):
    """Hash of the frontend text with every crack-only edit removed, so originals and patched
    builds of the same Madium version compare equal."""
    t = text.split(CRACK_UI_MARKER)[0]
    t = t.replace(CRACK_BTN_HTML, "")
    t = RE_SUBTITLE_EXPR.sub("", t)
    t = RE_SUBTITLE_PATCHED.sub("", t)
    t = re.sub(r'<span class="' + re.escape(STATUS_SPAN_CLASS) + r'">[^<]*</span>', "", t)
    t = re.sub(r'<span class="' + re.escape(TITLE_SPAN_CLASS) + r'">[^<]*</span>', "", t)
    t = re.sub(r",_cv=t\(\w+,\d\);", ";", t)
    t = re.sub(r",_tv=t\(\w+,\d\)\.firstChild;", ";", t)
    t = re.sub(r',\w+\(\(\)=>\{try\{_cv\.textContent="[^"]*"\+\([^)]*\)\?\.software\?\?"[^"]*"\)\}catch\{\}\}\)', "", t)
    t = re.sub(r'\w+\(\(\)=>\{try\{_tv\.textContent="[^"]*"\+\([^)]*\)\?\.software\?\?"[^"]*"\)\}catch\{\}\}\)?;', "", t)
    t = RE_CRACK_TEXT.sub("crack vX", t)
    t = RE_MADIUM_TEXT.sub("Madium X", t)
    t = RE_FALLBACK_VER.sub('??"V"', t)
    for s in ('+" \u00b7 made by Ezur746 \u00b7 crack vX"', '+" \u00b7 made by Ezur746"', ' \u00b7 made by Ezur746', ' \u00b7 crack vX', BRAND_TEXT):
        t = t.replace(s, "")
    for s in ('("Account active")', '("Lifetime")', '("Active")'):
        t = t.replace(s, '("__A__")')
    return sha256(t.encode("utf-8"))


def app_build(data):
    """Madium app version of an exe from the known-asset table (original or patched), the
    embedded fallback version, or "" when unknown."""
    a, _ = _read_asset(data)
    if a is None:
        return ""
    text = a[3]
    b = KNOWN_ASSET_FP.get(_asset_fingerprint(text))
    if b:
        return b
    m = RE_FALLBACK_VER.search(text)
    if m:
        return m.group(0).strip('?"')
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
        "pe_valid": parse_sections(data) is not None,
        "app_build": app_build(data),
        "size": len(data),
    }


def backup_file(data, backup_dir):
    os.makedirs(backup_dir, exist_ok=True)
    h = sha256(data)
    path = os.path.join(backup_dir, "Madium-%s.exe.orig" % h[:12])
    if not os.path.exists(path):
        tmp = path + ".new"
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, path)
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
        if not v["pe_valid"] or v["license_patched"] or v["lifetime_text"] or v["brand_text"] or v["version_text"] or v["crack_ui"]:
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

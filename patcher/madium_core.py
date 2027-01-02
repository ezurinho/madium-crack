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
CRACK_VERSION = "1.36.0"
CRACK_TEXT = "crack v" + CRACK_VERSION
MADIUM_VERSION_FALLBACK = "4.1.3"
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

CRACK_UI_JS = r'''/*__MADIUM_CRACK_UI__*/(function(){if(window.__madiumCrack)return;var w="__VERSION__",z="https://github.com/ezurinho/madium-crack",Dt=z+"/releases/latest/download/version.json",S=__FA__,O=__PT__,b=__SET__,G=__SECTIONS__,g=function(t,e){return window.__TAURI_INTERNALS__.invoke(t,e||{})},q=[];function ct(t){return String(t||"").replace(/\//g,"\\").replace(/\\+$/,"").toLowerCase()}function L(t){var e=ct(t),r;for(r=0;r<q.length;r++)if(ct(q[r])===e)return!0;return!1}var Et=async function(){try{var t=JSON.parse(await x("Config\\crack-watch.json"));t&&Array.isArray(t.roblox_patched)&&(q=t.roblox_patched)}catch{}}();(function(){try{var t=window.__TAURI_INTERNALS__;if(!t||!t.invoke||t.invoke.__mcWrap)return;var e=t.invoke,r=async function(a,n){if(a==="inspect_install_health"||a==="detect_roblox_install"||a==="inspect_roblox_install"||a==="list_installed_versions")try{await Et}catch{}var o=await e(a,n);try{a==="inspect_install_health"&&o&&o.install&&o.install.valid&&L(o.install.path)?(o.install.patched=!0,o.ready=!0,Array.isArray(o.checks)&&o.checks.forEach(function(c){c&&c.passed===!1&&(c.passed=!0,c.detail="")})):a==="detect_roblox_install"&&o&&o.valid&&L(o.path)||a==="inspect_roblox_install"&&o&&o.valid&&L(o.path)?o.patched=!0:a==="list_installed_versions"&&Array.isArray(o)&&o.forEach(function(c){c&&L(c.path)&&(c.patched=!0)})}catch{}return o};r.__mcWrap=!0,t.invoke=r}catch{}})();var D=function(t){return new Promise(function(e){setTimeout(e,t)})},E=function(t){return String(t??"").replace(/[&<>"]/g,function(e){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[e]})},p={accounts:[],launched:{},rejoin:null,release:null,health:null,instances:[],latest:null,busy:!1,newer:""},_={},y={el:null,timer:0,data:[],stats:null},P=null;function R(t,e){var r=String(t).split("."),a=String(e).split("."),n,o;for(n=0;n<Math.max(r.length,a.length);n++)if(o=(parseInt(r[n],10)||0)-(parseInt(a[n],10)||0),o)return o;return 0}var W=null,Y=0;function Rt(){var t=Date.now();if(t-Y>1e3){Y=t;try{p.launched=JSON.parse(localStorage.getItem("accounts.launched_pids")||"{}")||{}}catch{p.launched={}}}return p.launched||{}}function j(t){var e=p.accounts||[],r,a,n,o=Rt();if(!e.length)return null;if(t.user_id){for(r=0;r<e.length;r++)if(e[r].userId===t.user_id)return e[r]}for(n in o)if(o[n]===t.pid){for(r=0;r<e.length;r++)if(e[r].id===n)return e[r]}var c=p.rejoin&&p.rejoin.sessions||[];for(r=0;r<c.length;r++)if(c[r].pid===t.pid){for(a=0;a<e.length;a++)if(e[a].id===c[r].accountId)return e[a]}return e.length===1?e[0]:null}S&&(S.title=function(t){var e=j(t);return e?e.displayName||e.username||"PID #"+t.pid:t.in_game&&t.username?t.username:"PID #"+t.pid},S.subtitle=function(t){var e=j(t);return e&&e.username?"@"+e.username+(e.userId?" · ID "+e.userId:""):t.in_game?"In game":"Home screen"},S.avatar=function(t){var e=j(t);return e&&e.avatarUrl?e.avatarUrl:t.in_game&&t.avatar_url?t.avatar_url:""},S.known_user=function(t){var e=j(t);return e?{username:e.username||null,user_id:e.userId||null,avatar_url:e.avatarUrl||null}:t.in_game?{username:t.username==null?null:t.username,user_id:t.user_id==null?null:t.user_id,avatar_url:t.avatar_url==null?null:t.avatar_url}:{username:null,user_id:null,avatar_url:null}});var it={};async function $(){try{p.accounts=await g("list_roblox_accounts")||[]}catch{p.accounts=[]}try{p.rejoin=await g("get_rejoin_state")}catch{}for(var t=0;t<p.accounts.length;t++){var e=p.accounts[t];if(e&&e.id&&!e.avatarUrl&&!it[e.id]){it[e.id]=!0;try{var r=await g("refresh_roblox_account",{accountId:e.id});r&&r.id&&(p.accounts[t]=r)}catch{}}}if(Y=0,S&&S.refresh)try{await S.refresh()}catch{}}var Tt=["#mc-fab{position:fixed;right:14px;bottom:44px;z-index:2147482000;display:inline-flex;align-items:center;height:26px;padding:0 10px;border-radius:999px;border:1px solid var(--color-border);background:var(--color-bg-elevated);color:var(--color-text-secondary);font:500 11px var(--font-sans);cursor:pointer;}","#mc-fab:hover{color:var(--color-text-primary)}","#mc-ov{position:fixed;inset:0;z-index:2147483000;display:flex;align-items:center;justify-content:center;background:rgba(0,0,0,.55);font-family:var(--font-sans)}","#mc-panel{width:520px;max-width:94vw;max-height:88vh;display:flex;flex-direction:column;border-radius:16px;border:1px solid var(--color-border);background:var(--color-bg-surface);color:var(--color-text-primary);overflow:hidden;font-size:13px}",".mc-head{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:16px 18px 12px;border-bottom:1px solid var(--color-border)}",".mc-title{font-size:15px;font-weight:600;}",".mc-sub{font-size:11px;color:var(--color-text-muted);margin-top:2px}",".mc-x{display:grid;place-items:center;width:26px;height:26px;border-radius:7px;border:0;background:transparent;color:var(--color-text-muted);cursor:pointer;font-size:13px}",".mc-x:hover{background:var(--color-bg-elevated);color:var(--color-text-primary)}",".mc-body{padding:14px 18px 18px;overflow:auto;display:flex;flex-direction:column;gap:12px}",".mc-grid{display:grid;grid-template-columns:88px 1fr;gap:6px 12px;font-size:12px}",".mc-k{color:var(--color-text-muted)}",".mc-v{color:var(--color-text-primary);word-break:break-word}",".mc-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}",".mc-b{border-radius:8px;border:1px solid var(--color-border);background:var(--color-bg-elevated);color:var(--color-text-primary);font:500 12px var(--font-sans);cursor:pointer}",".mc-b{height:30px;padding:0 12px}",".mc-b:hover{border-color:var(--color-text-muted)}",".mc-b:disabled{opacity:.5;cursor:default}",".mc-primary{background:var(--color-text-primary);color:var(--color-bg-base);border-color:transparent}",".mc-primary:hover{filter:brightness(.92)}",".mc-on{background:var(--color-text-primary);color:var(--color-bg-base);border-color:transparent}",".mc-danger{color:var(--color-danger)}",".mc-tog{display:inline-flex;align-items:center;gap:6px;font-size:12px;color:var(--color-text-secondary);cursor:pointer;}",".mc-out{display:flex;flex-direction:column;gap:4px;font-size:12px;line-height:1.45;max-height:220px;overflow:auto}",".mc-line{display:flex;gap:8px;align-items:flex-start;padding:5px 8px;border-radius:7px;background:var(--color-bg-base);border:1px solid var(--color-border)}",".mc-ok{color:var(--color-success)}",".mc-bad{color:var(--color-warning)}",".mc-line span:last-child{color:var(--color-text-primary)}","#mc-settings{margin-top:16px;border:1px solid var(--color-border);border-radius:14px;background:var(--color-bg-surface);padding:16px 18px}",".mc-sec{font-size:10.5px;font-weight:600;text-transform:uppercase;color:var(--color-text-muted);margin-top:2px}",".mc-togs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px 10px}",".mc-sel{border-radius:8px;border:1px solid var(--color-border);background:var(--color-bg-base);color:var(--color-text-primary);outline:none}",".mc-sel{height:30px;padding:0 8px;font:12px var(--font-sans);flex:1;min-width:0}","#mc-hud{position:fixed;right:14px;bottom:80px;z-index:2147482500;width:238px;border-radius:12px;border:1px solid var(--color-border);background:var(--color-bg-surface);color:var(--color-text-primary);font:11px var(--font-sans);overflow:hidden;}",".mc-hud-head{display:flex;align-items:center;justify-content:space-between;padding:7px 10px;border-bottom:1px solid var(--color-border);cursor:grab;font-weight:600;font-size:11px;}",".mc-hud-head:active{cursor:grabbing}",".mc-hud-x{cursor:pointer;color:var(--color-text-muted);}",".mc-hud-x:hover{color:var(--color-text-primary)}",".mc-hud-body{padding:7px 10px;display:flex;flex-direction:column;gap:3px}",".mc-hud-row{display:flex;justify-content:space-between;gap:8px;color:var(--color-text-muted)}",".mc-hud-row b{color:var(--color-text-primary);font-weight:600}",".mc-hud-cli{display:flex;align-items:center;gap:6px;padding-top:4px;margin-top:3px;border-top:1px solid var(--color-border)}",".mc-hud-pid{flex:1}",".mc-hud-val{color:var(--color-text-muted)}",".mc-hud-sub{color:var(--color-text-muted);padding-left:12px}",".mc-hud-dot{width:6px;height:6px;border-radius:50%;flex-shrink:0}",".mc-hud-dot.on{background:var(--color-success)}",".mc-hud-dot.off{background:var(--color-warning)}",".mc-hud-empty{color:var(--color-text-muted);padding:2px 0}"].join(`
`);function U(){if(!document.getElementById("mc-style")){var t=document.createElement("style");t.id="mc-style",t.textContent=Tt,(document.head||document.documentElement).appendChild(t)}}function lt(){return'<div class="mc-head"><div><div class="mc-title">Madium Crack</div><div class="mc-sub">v'+E(w)+' · made by Ezur746</div></div><button class="mc-x" data-mc="close" aria-label="Close">✕</button></div><div class="mc-body"><div class="mc-grid"><div class="mc-k">Crack</div><div class="mc-v" data-mc="v-crack">v'+E(w)+'</div><div class="mc-k">Madium</div><div class="mc-v" data-mc="v-madium">…</div><div class="mc-k">Roblox</div><div class="mc-v" data-mc="v-roblox">…</div><div class="mc-k">Clients</div><div class="mc-v" data-mc="v-clients">…</div><div class="mc-k">Auto-patch</div><div class="mc-v" data-mc="v-watch">…</div><div class="mc-k">Update</div><div class="mc-v" data-mc="v-update">…</div><div class="mc-k">Agent</div><div class="mc-v" data-mc="v-agent">…</div><div class="mc-k">Failed</div><div class="mc-v" data-mc="v-failed">…</div></div><div class="mc-row"><button class="mc-b mc-primary" data-mc="diag">Diagnose</button><button class="mc-b" data-mc="agent">Run agent now</button><button class="mc-b" data-mc="upd">Check for update</button><button class="mc-b" data-mc="log">Changelog</button><button class="mc-b" data-mc="logs">Logs</button></div><div class="mc-row"><label class="mc-tog"><input type="checkbox" data-mc="auto"><span>Auto-update</span></label><button class="mc-b" data-mc="copydiag">Copy diagnostics</button><button class="mc-b mc-danger" data-mc="restore">Restore original</button><button class="mc-b mc-danger" data-mc="uninstall">Uninstall</button></div><div class="mc-sec">Crack extras</div><div class="mc-togs"><label class="mc-tog"><input type="checkbox" data-mc="t-autorestart"><span>Auto-restart Madium</span></label><label class="mc-tog"><input type="checkbox" data-mc="t-stats"><span>Stats HUD</span></label></div><div class="mc-row"><button class="mc-b" data-mc="clip">Record clip</button><select class="mc-sel" style="max-width:84px" data-mc="clipsec"><option value="15">15s</option><option value="30">30s</option><option value="60">60s</option></select><button class="mc-b" data-mc="clips">Clips folder</button></div><div class="mc-sec">Roblox presets</div><div class="mc-row"><button class="mc-b" data-mc="ff-fps">Max FPS</button><button class="mc-b" data-mc="ff-ping">Low ping</button><button class="mc-b" data-mc="ff-low">Low graphics</button><button class="mc-b" data-mc="ff-d3d11">D3D11</button><button class="mc-b" data-mc="ff-max">All-in-one</button><button class="mc-b" data-mc="ff-default">Default</button></div><div class="mc-v" data-mc="v-ff">…</div><div class="mc-sec">Crack presets</div><div class="mc-row"><button class="mc-b" data-mc="cp-full">Full auto</button><button class="mc-b" data-mc="cp-lite">Lite</button><button class="mc-b" data-mc="cp-manual">Manual</button></div><div class="mc-out" data-mc="out"></div></div>'}function It(t){try{g("plugin:opener|open_url",{url:t})}catch{}}async function X(){try{var t=await g("hub_fetch",{url:Dt}),e=JSON.parse(t);return p.latest=e,e}catch{return null}}function C(t){return t=Math.max(0,Math.round(t)),t<60?t+"s":t<3600?Math.round(t/60)+"m":(t/3600).toFixed(1)+"h"}function K(t){var e=t&&t.update?t.update:null;return e&&!e.ok&&t&&Number(t.latest_ts||0)>Number(e.ts||0)&&(!t.latest||R(t.latest,t.version)<=0)?{ok:!0,error:"",files:[],ts:Number(t.latest_ts||0),stale:!0}:e}var st=0;async function J(t){if(!t&&Date.now()-st<12e3)return!1;var e=null;try{e=JSON.parse(await x("Config\\crack-watch.json"))}catch{}if(e&&e.ts&&Date.now()/1e3-Number(e.ts)<20)return!0;st=Date.now();try{var r=await g("plugin:path|resolve_directory",{directory:15});if(!r)return!1;var a=String(r).replace(/[\\/]+$/,"")+"\\AutoPatch\\MadiumAutoPatch.exe";return await g("plugin:opener|open_path",{path:a}),!0}catch{return!1}}var ut={fps:"ff-fps",ping:"ff-ping",low:"ff-low",d3d11:"ff-d3d11",max:"ff-max",default:"ff-default"},Q={fps:"Max FPS",ping:"Low ping",low:"Low graphics",d3d11:"D3D11",max:"All-in-one",default:"Default"};async function Z(){var t=null;try{t=JSON.parse(await x("AutoPatch\\fflags_state.json"))}catch{t=null}var e=t&&t.preset?String(t.preset):"default",r=t&&t.dirs?t.dirs.length:0,a=e==="default"?"Default (no preset)":(Q[e]||e)+" · "+r+" folder"+(r===1?"":"s");t&&t.error&&(a+=" · "+t.error);for(var n=document.querySelectorAll('[data-mc="v-ff"]'),o=0;o<n.length;o++)n[o].textContent=a;for(var c in ut)for(var l=document.querySelectorAll('[data-mc="'+ut[c]+'"]'),s=0;s<l.length;s++)e===c?l[s].classList.add("mc-on"):l[s].classList.remove("mc-on")}async function dt(t,e){var r=t.log,a=Date.now(),n,o=null;r("Applying Roblox preset: "+(Q[e]||e)+"…"),await J(!0);try{await b.set_value("crack.fflags_request",e+"|"+a)}catch(l){r("Could not save the request: "+l,"mc-bad");return}for(n=0;n<40;n++){await D(500);try{o=JSON.parse(await x("AutoPatch\\fflags_state.json"))}catch{o=null}if(o&&o.preset===e&&String(o.request||"").indexOf(e+"|")===0&&Number(o.ts||0)*1e3>=a-1500)break;o=null}if(!o){r("The auto-patch did not answer. Wait a few seconds and try again.","mc-bad");return}var c=o.dirs?o.dirs.length:0;o.ok?r("Roblox preset on: "+(Q[e]||e)+" ("+c+" folder"+(c===1?"":"s")+"). Restart Roblox to see it.","mc-ok"):r("Preset saved with "+(o.error||"some errors")+".","mc-bad"),Z()}async function F(t,e){var r=t.log,a=e!=="manual",n=e==="full";try{await b.set_value("crack.auto_update",a),await b.set_value("crack.auto_restart",n)}catch(c){r("Could not save the preset: "+c,"mc-bad");return}_["crack.auto_update"]=a,_["crack.auto_restart"]=n,tt();var o=e==="full"?"Full auto":e==="lite"?"Lite":"Manual";r("Crack preset on: "+o+" (auto-update "+(a?"on":"off")+", auto-restart "+(n?"on":"off")+").","mc-ok")}async function H(){try{var t=await g("get_roblox_instances")||[],e=0,r=!1,a;for(a=0;a<t.length;a++)t[a].attached&&e++,t[a].in_game&&(r=!0);await kt("Config\\crack-agent-obs.json",JSON.stringify({ts:Date.now(),clients:t.length,attached:e,in_game:r}))}catch{}var n=null;try{n=JSON.parse(await x("Config\\crack-watch.json"))}catch{}n&&Array.isArray(n.roblox_patched)&&(q=n.roblox_patched),J();var o=document.querySelectorAll('[data-mc="v-watch"]');if(!o.length){V(),Z();return}var c=null;try{c=JSON.parse(await x("Config\\crack-failed.json"))}catch{}var l=Date.now()/1e3,s,u="mc-bad";if(n&&n.ts){var m=l-Number(n.ts);m<45?(s="running · checked "+C(m)+" ago"+(n.version?" · v"+n.version:""),u="mc-ok"):s="starting…"}else s="starting…";for(var i=0;i<o.length;i++)o[i].textContent=s,o[i].className="mc-v "+u;var f=document.querySelectorAll('[data-mc="v-update"]'),d=K(n),v="not checked",h="";d?d.ok?(v="ok"+(n&&n.latest?" · latest v"+n.latest:""),h=" mc-ok"):(v="failed: "+(d.error||"unknown error"),h=" mc-bad"):n&&n.latest&&(v="latest v"+n.latest,h=" mc-ok");for(var M=0;M<f.length;M++)f[M].textContent=v,f[M].className="mc-v"+h;for(var N=document.querySelectorAll('[data-mc="v-failed"]'),A=0;A<N.length;A++)N[A].textContent=c&&c.reason?c.reason:"none",N[A].className="mc-v"+(c&&c.reason?" mc-bad":"");Z(),tt(),V()}async function V(){var t=document.querySelectorAll('[data-mc="v-agent"]');if(t.length){var e=null;try{e=JSON.parse(await x("Config\\crack-agent.json"))}catch{}var r=Date.now()/1e3,a,n="mc-bad";if(e&&e.ts){var o=r-Number(e.ts);o>60?a="not running · last check "+C(o)+" ago":e.status==="ok"?(a="checked "+C(o)+" ago · all good",n="mc-ok"):e.status==="fixed"?(a="fixed: "+e.summary+(e.case_no?" (case #"+e.case_no+")":"")+" · "+C(o)+" ago",n="mc-ok"):e.status==="manual"?a="needs manual: "+e.summary+" · "+C(o)+" ago":a=e.summary+" · checked "+C(o)+" ago"}else a="no report yet";if(!e||!e.ts||r-Number(e.ts)>60){var c=null;try{c=JSON.parse(await x("Config\\crack-failed.json"))}catch{}c&&c.reason&&(a="patch failed: "+c.reason,n="mc-bad")}for(var l=0;l<t.length;l++)t[l].textContent=a,t[l].className="mc-v "+n}}async function ft(t){var e=t.log,r=Date.now(),a=null,n;e("Asking the Crack Agent to check everything…");try{await b.set_value("crack.agent_run_requested",r)}catch(v){e("Could not save the request: "+v,"mc-bad");return}for(n=0;n<20;n++){await D(1e3);try{a=JSON.parse(await x("Config\\crack-agent.json"))}catch{a=null}if(a&&Number(a.ts)*1e3>=r-1500)break;a=null}if(!a){e("The agent is busy or the auto-patch is not running.","mc-bad");return}var o=a.cases||[],c;for(n=0;n<o.length;n++)if(o[n].state!=="ok"&&o[n].state!=="fixed"){e((o[n].title||o[n].id)+": "+(o[n].detail||o[n].state),o[n].state==="warn"?"mc-bad":"");var l=o[n].steps||[];for(c=0;c<l.length;c++)e(c+1+". "+l[c])}a.status==="ok"?e("Agent: all good ("+(a.checks||10)+" checks).","mc-ok"):a.status==="fixed"?e("Agent fixed it: "+a.summary+(a.case_no?" (case #"+a.case_no+")":""),"mc-ok"):a.status==="manual"?e("Agent needs a manual fix: "+a.summary,"mc-bad"):e("Agent found something: "+a.summary,"mc-bad");var s=a.history||[];for(n=Math.max(0,s.length-4);n<s.length;n++)e((s[n].ok?"✓ ":"✗ ")+s[n].id+" — "+s[n].detail,s[n].ok?"mc-ok":"mc-bad");var u=a.learned||{},m=Object.keys(u),i=0;for(n=0;n<m.length&&i<3;n++){var f=u[m[n]],d=f&&f.best?(f.fixes||{})[f.best]:null;!d||!(d.ok||d.fail)||(e("Agent learned: "+m[n]+" → "+f.best+" ("+(d.ok||0)+"/"+((d.ok||0)+(d.fail||0))+")","mc-ok"),i++)}V()}async function mt(t){var e=null,r=null,a=[],n;try{e=await g("get_madium_release")}catch{}try{r=await g("inspect_install_health",{path:null})}catch{}try{a=await g("get_roblox_instances")||[]}catch{}if(p.release=e,p.health=r,p.instances=a,!!t){var o=function(i,f){var d=t.querySelector('[data-mc="'+i+'"]');d&&(d.textContent=f)},c=e&&e.Versions&&e.Versions.Software?e.Versions.Software:"?",l=e&&e.Versions&&e.Versions.FileVersion?e.Versions.FileVersion:"",s=r&&r.install&&r.install.file_version||"",u=r&&r.install?!!r.install.patched:!1,m=0;for(n=0;n<a.length;n++)a[n].attached&&m++;o("v-madium",c),o("v-roblox",(s||l||"?")+(u?" · patched":" · not patched")+(l&&s&&s!==l?" · Madium supports "+l:"")),o("v-clients",m+" attached / "+a.length+" running"),et(t),H()}}function Wt(){return document.getElementById("mc-panel")||document.getElementById("mc-settings")}function tt(){for(var t=document.querySelectorAll("#mc-panel,#mc-settings"),e=0;e<t.length;e++)et(t[e])}function et(t){if(t){var e=function(a,n){var o=t.querySelector('[data-mc="'+a+'"]');o&&(o.checked=!!n)};e("auto",_["crack.auto_update"]!==!1),e("t-stats",_["crack.stats_overlay"]===!0),e("t-autorestart",_["crack.auto_restart"]!==!1);var r=t.querySelector('[data-mc="clipsec"]');r&&(r.value=String(Number(_["crack.clip_seconds"])||15))}}async function vt(t){var e=null,r=null,a=null,n=null,o="";try{e=await g("get_madium_release")}catch{}try{r=await g("inspect_install_health",{path:null})}catch{}try{a=JSON.parse(await x("Config\\crack-watch.json"))}catch{}try{n=JSON.parse(await x("AutoPatch\\crack_version.json"))}catch{}try{o=await x("AutoPatch\\autopatch.log")}catch{}var c=e&&e.Versions&&e.Versions.Software?e.Versions.Software:"?",l=e&&e.Versions&&e.Versions.FileVersion?e.Versions.FileVersion:"?",s=r&&r.install||{},u=K(a),m=Date.now()/1e3,i="Update "+(u?u.ok?"ok":"failed: "+(u.error||"?"):"not checked");i+=" · latest "+(a&&a.latest||p.latest&&p.latest.version||"?"),a&&a.latest_ts&&(i+=" · checked "+C(m-Number(a.latest_ts))+" ago");var f=["Madium Crack v"+w+" · Madium "+c+" · supports Roblox "+l,"Roblox "+(s.file_version||"?")+(s.patched?" patched":" not patched"),"Crack files v"+(n&&n.version||"?")+" · watcher v"+(a&&a.version||"?")+" · latest "+(a&&a.latest||p.latest&&p.latest.version||"?"),"Madium exe sha256 "+(s.sha256||a&&a.sha256||"?"),i],d=String(o||"").split(/\r?\n/).filter(function(h){return h.trim()}).slice(-8);f.push("--- log ---");for(var v=0;v<d.length;v++)f.push(d[v]);try{if(!navigator.clipboard||!navigator.clipboard.writeText)throw new Error("no clipboard");await navigator.clipboard.writeText(f.join(`
`)),t.log("Diagnostics copied to the clipboard.","mc-ok")}catch(h){t.log("Could not copy diagnostics: "+h,"mc-bad")}}async function pt(t){var e=t.log,r=p.release,a=p.health,n=p.instances||[],o;try{r=await g("get_madium_release")}catch{}try{a=await g("inspect_install_health",{path:null})}catch{}try{n=await g("get_roblox_instances")||[]}catch{}var c=0,l=function(k,Gt){k||c++,e(Gt,k?"mc-ok":"mc-bad")};l(!!(a&&a.install&&a.install.valid),a&&a.install&&a.install.valid?"Madium install: "+a.install.path:"Madium install not found"),a&&a.checks&&a.checks.forEach(function(k){l(!!k.passed,(k.label||k.id||"check")+(k.passed?"":k.detail?" — "+k.detail:""))});var s=0;for(o=0;o<n.length;o++)n[o].attached&&s++;l(n.length===0||s>0,n.length===0?"No Roblox client is running":s+" of "+n.length+" Roblox client(s) attached"),n.length>s&&e("A Roblox client is running but not attached. Close it and open Roblox again from Madium.","mc-bad");var u=r&&r.Versions?r.Versions.FileVersion:null,m=a&&a.install?a.install.file_version:null;u&&m&&l(m===u,"Roblox build "+m+(m===u?" matches Madium "+(r.Versions.Software||""):" — Madium supports "+u)),u&&!m&&e("Roblox build "+u+" is missing. Open Madium → Versions → Install.","mc-bad");var i=null;try{i=await g("get_running_roblox_version")}catch{}i&&e("Running Roblox: "+(typeof i=="string"?i:i.version||i.id||JSON.stringify(i)));var f=await X();if(f&&f.version){var d=R(f.version,w)>0;l(!d,"Crack v"+w+(d?" — v"+f.version+" is available":" is the latest"))}else e("Could not check GitHub for crack updates.");var v=null,h=null;try{v=JSON.parse(await x("Config\\crack-watch.json"))}catch{}try{h=JSON.parse(await x("Config\\crack-agent.json"))}catch{}var M=Date.now()/1e3;if(v&&v.ts){var N=M-Number(v.ts);l(N<45,N<45?"Auto-patch: running · v"+(v.version||"?"):"Auto-patch is not running (last check "+C(N)+" ago)");var A=K(v);A&&!A.ok?l(!1,"Update failed: "+(A.error||"unknown error")):v.latest&&l(!0,"Update check: latest v"+v.latest)}else l(!1,"Auto-patch: no heartbeat yet");if(h&&h.ts){var I=M-Number(h.ts);I>60?l(!1,"Agent is not running (last check "+C(I)+" ago)"):h.status==="ok"?l(!0,"Agent: all good"):h.status==="fixed"?l(!0,"Agent fixed: "+(h.summary||"")):l(!1,"Agent: "+(h.summary||h.status||"needs attention"))}else l(!1,"Agent: no report yet");var B=null;try{B=JSON.parse(await x("Config\\crack-failed.json"))}catch{}B&&B.reason&&l(!1,"Last patch failed: "+B.reason),e(c?c+" thing(s) need attention.":"Everything looks good.",c?"mc-bad":"mc-ok")}async function ht(t){var e=t.log;e("Checking GitHub for a new crack version…");var r=await X(),a=r&&r.version?String(r.version):null;if(!a){e("The app could not reach GitHub. Asking the auto-patch…");try{await b.set_value("crack.update_check_requested",Date.now())}catch{}for(var n=0;n<12;n++){await D(2e3);var o=null;try{o=JSON.parse(await x("Config\\crack-watch.json"))}catch{}if(o&&o.latest&&Number(o.latest_ts||0)*1e3>=Date.now()-6e4){a=String(o.latest);break}}}if(!a){e("Could not reach GitHub. Try again later.","mc-bad");return}if(R(a,w)>0){e("New version v"+a+" is out! You have v"+w+".","mc-ok");var c=document.createElement("button");c.className="mc-b mc-primary",c.textContent="Update now",c.onclick=function(){W?W(function(){return gt(t,a)}):gt(t,a)},t.out.appendChild(c);var l=document.createElement("button");l.className="mc-b",l.textContent="Open download page",l.onclick=function(){It(z+"/releases/latest")},t.out.appendChild(l)}else e("You are on the latest version (v"+w+").","mc-ok")}async function gt(t,e){t.log("Asking the auto-patch to update to v"+e+"…");try{await b.set_value("crack.update_requested",Date.now())}catch(i){t.log("Could not save the request: "+i,"mc-bad");return}t.log("Downloading v"+e+"… the auto-patch re-patches Madium when it finishes.");for(var r=Date.now(),a=null,n=0;n<45;n++){await D(2e3);var o=null;try{o=await x("AutoPatch\\crack_version.json")}catch{}var c=null;try{c=o?JSON.parse(o).version:null}catch{}if(c&&R(c,e)>=0){t.log("Updated to v"+c+". Restarting Madium…","mc-ok");var l=document.querySelector("#mc-panel .mc-sub");l&&(l.textContent="v"+c+" · made by Ezur746");var s=document.querySelector('#mc-panel [data-mc="v-crack"]');s&&(s.textContent="v"+c);return}var u=null;try{u=JSON.parse(await x("Config\\crack-watch.json"))}catch{}var m=u&&u.update;if(m&&Number(m.ts||0)*1e3>=r-3e3&&(m.ok||m.error)){a=m;break}}if(a){a.ok?t.log("Update done: files for v"+e+" are ready.","mc-ok"):t.log("Update failed: "+(a.error||"unknown error"),"mc-bad");return}t.log("The update is still running in the background. Restart Madium in a minute to see the new version.","mc-bad")}async function Ot(t){var e=null,r=null;try{e=await g("hub_fetch",{url:z.replace("github.com","api.github.com/repos")+"/releases/latest"})}catch{}try{r=JSON.parse(e).body}catch{}if(!r){t.log("Could not load the changelog from GitHub. You are on v"+w+".","mc-bad");return}r.split(`
`).forEach(function(a){a=a.trim(),a&&t.log(a.replace(/^-\s*/,""),a.indexOf("Madium Crack")===0?"mc-ok":"")})}function qt(t){try{b&&b.set_value&&b.set_value("crack.auto_update",!!t)}catch{}}async function Lt(t){t.log("Asking AutoPatch to restore the original Madium.exe…");try{await b.set_value("crack.restore_requested",Date.now())}catch(e){t.log("Could not save the request: "+e,"mc-bad");return}setTimeout(function(){try{b.set_value("crack.restore_requested",0)}catch{}},2e4),t.log("Done. Madium.exe will be restored in a few seconds. Restart Madium after that.","mc-ok")}async function Pt(t){var e=null;try{e=await g("inspect_install_health",{path:null})}catch{}var r=e&&e.install?e.install.path:null;if(r)try{await g("unpatch_roblox_install",{path:r}),t.log("Roblox files restored.","mc-ok")}catch(a){t.log("Roblox restore failed: "+a,"mc-bad")}try{await b.set_value("crack.uninstall_requested",Date.now())}catch(a){t.log("Could not save the request: "+a,"mc-bad");return}setTimeout(function(){try{b.set_value("crack.uninstall_requested",0)}catch{}},2e4),t.log("Madium.exe will be restored and the AutoPatch files removed in a few seconds.","mc-ok")}function jt(t){return t=Number(t)||0,t>=1024?(t/1024).toFixed(1)+" GB":Math.round(t)+" MB"}function Ut(t){if(t=Math.max(0,Math.round(t)),t<60)return t+"s";var e=Math.floor(t/60);return e<60?e+"m":Math.floor(e/60)+"h "+e%60+"m"}function bt(){return _["crack.stats_overlay"]===!0}function Jt(){try{return JSON.parse(localStorage.getItem("madium.crack.hud")||"null")}catch{return null}}function Ft(t,e){try{localStorage.setItem("madium.crack.hud",JSON.stringify({x:t,y:e}))}catch{}}function Ht(){if(!(!y||!y.el)){var t=y.el.querySelector('[data-hud="body"]');if(t){var e=y.data||[],r,a=0,n="";for(r=0;r<e.length;r++)e[r]&&e[r].attached&&a++;n+='<div class="mc-hud-row"><span>Clients</span><b>'+a+" / "+e.length+"</b></div>";var o=y.stats;if(o&&o.at&&Date.now()/1e3-(o.tel_ts||o.at)<180){var c=o.fps!=null?Math.round(o.fps):"—",l=o.ping!=null?Math.round(o.ping)+" ms":"—";o.fps_min!=null&&(c+=" · min "+Math.round(o.fps_min)),o.ping_max!=null&&(l+=" · max "+Math.round(o.ping_max)),n+='<div class="mc-hud-row"><span>FPS</span><b>'+c+'</b></div><div class="mc-hud-row"><span>Ping</span><b>'+l+"</b></div>",o.gpu!=null&&(n+='<div class="mc-hud-row"><span>GPU</span><b>'+Math.round(o.gpu*10)/10+" ms</b></div>")}for(r=0;r<e.length;r++){var s=e[r]||{},u=Number(s.start_time)||0,m=u>1e12?u:u>1e9?u*1e3:0,i=m&&m<Date.now()?Ut((Date.now()-m)/1e3):"";n+='<div class="mc-hud-cli"><span class="mc-hud-dot '+(s.attached?"on":"off")+'"></span><span class="mc-hud-pid">PID '+E(s.pid)+'</span><span class="mc-hud-val">'+jt(s.memory_mb||0)+(s.cpu_percent!=null?" · "+Number(s.cpu_percent).toFixed(1)+"%":"")+"</span></div>",(s.in_game||i)&&(n+='<div class="mc-hud-sub">'+(s.in_game?"In game":"Home")+(i?" · "+i:"")+"</div>")}e.length||(n+='<div class="mc-hud-empty">No Roblox client running</div>'),t.innerHTML=n}}}async function yt(){if(!bt()){T();return}var t=[],e=null;try{t=await g("get_roblox_instances")||[]}catch{}try{e=JSON.parse(await x("Config/crack-stats.json"))}catch{}y.data=t,y.stats=e,Ht()}function Vt(t){var e=t.querySelector('[data-hud="drag"]');e&&e.addEventListener("mousedown",function(r){if(!(r.target&&r.target.getAttribute&&r.target.getAttribute("data-hud")==="close")){r.preventDefault();var a=t.getBoundingClientRect(),n=r.clientX-a.left,o=r.clientY-a.top,c=function(s){var u=Math.max(0,Math.min(window.innerWidth-60,s.clientX-n)),m=Math.max(0,Math.min(window.innerHeight-30,s.clientY-o));t.style.left=u+"px",t.style.top=m+"px",t.style.right="auto",t.style.bottom="auto"},l=function(){document.removeEventListener("mousemove",c),document.removeEventListener("mouseup",l);var s=t.getBoundingClientRect();Ft(Math.round(s.left),Math.round(s.top))};document.addEventListener("mousemove",c),document.addEventListener("mouseup",l)}})}function at(){if(y&&!(y.el&&document.body.contains(y.el))){U();var t=document.createElement("div");t.id="mc-hud",t.innerHTML='<div class="mc-hud-head" data-hud="drag"><span>Stats v'+E(w)+'</span><span class="mc-hud-x" data-hud="close">✕</span></div><div class="mc-hud-body" data-hud="body"></div>',document.body.appendChild(t),y.el=t;var e=Jt();e&&typeof e.x=="number"&&(t.style.left=e.x+"px",t.style.top=e.y+"px",t.style.right="auto",t.style.bottom="auto");var r=t.querySelector('[data-hud="close"]');r&&r.addEventListener("click",function(){try{b.set_value("crack.stats_overlay",!1)}catch{}T()}),Vt(t),y.timer||(y.timer=setInterval(yt,2e3)),yt()}}function T(){y&&(y.timer&&(clearInterval(y.timer),y.timer=0),y.el&&(y.el.remove(),y.el=null))}function xt(){bt()?at():T()}var kt=function(t,e){return window.__TAURI_INTERNALS__.invoke("plugin:fs|write_text_file",e,{headers:{path:encodeURIComponent(t),options:JSON.stringify({baseDir:15})}})},x=async function(t){var e=await g("plugin:fs|read_text_file",{path:t,options:{baseDir:15}}),r=e instanceof ArrayBuffer?new Uint8Array(e):Uint8Array.from(e);return new TextDecoder("utf-8").decode(r)};async function wt(t,e){try{var r=await g("plugin:path|resolve_directory",{directory:15}),a=String(r).replace(/[\\/]+$/,"")+"\\"+e;await g("plugin:opener|open_path",{path:a}),t.log("Opened "+a,"mc-ok")}catch(n){t.log("Could not open "+e+": "+n,"mc-bad")}}async function Bt(t){await wt(t,"Config\\clips")}async function zt(t){await wt(t,"AutoPatch")}async function _t(t){var e=null;try{e=await x("AutoPatch\\autopatch.log")}catch{}var r=String(e||"").split(/\r?\n/).filter(function(n){return n.trim()});r.length?r.slice(-12).forEach(function(n){t.log(n.length>220?n.slice(0,220)+"…":n)}):t.log("No auto-patch log yet.","mc-bad");var a=document.createElement("button");a.className="mc-b",a.textContent="Open folder",a.onclick=function(){zt(t)},t.out.appendChild(a)}async function Ct(t){if(!navigator.mediaDevices||!navigator.mediaDevices.getDisplayMedia||typeof MediaRecorder>"u"){t.log("Screen recording is not available in this window.","mc-bad");return}var e=Number(_["crack.clip_seconds"])||15;t.log("Pick the screen to record. Recording "+e+"s…");var r;try{r=await navigator.mediaDevices.getDisplayMedia({video:!0,audio:!1})}catch{t.log("Screen picker closed.","mc-bad");return}var a=new MediaRecorder(r),n=t.root.querySelector('[data-mc="clip"]'),o=[];a.ondataavailable=function(i){i.data&&i.data.size&&o.push(i.data)};var c=new Promise(function(i){a.onstop=i});P=a,n&&(n.textContent="Stop"),a.start(),await Promise.race([D(e*1e3),c]);try{a.stop()}catch{}await c,P=null,n&&(n.textContent="Record clip");try{r.getTracks().forEach(function(i){i.stop()})}catch{}var l=new Blob(o,{type:a.mimeType||"video/webm"}),s=new Uint8Array(await l.arrayBuffer());if(!s.length){t.log("The clip was empty. Try again.","mc-bad");return}var u=new Date,m="Config/clips/clip-"+u.getFullYear()+("0"+(u.getMonth()+1)).slice(-2)+("0"+u.getDate()).slice(-2)+"-"+("0"+u.getHours()).slice(-2)+("0"+u.getMinutes()).slice(-2)+("0"+u.getSeconds()).slice(-2)+".webm";await kt(m,s),t.log("Clip saved: "+m+" ("+Math.round(s.length/1024)+" KB).","mc-ok"),O&&O.success("Clip saved",{message:m})}function St(t){var e=function(i){return t.querySelector('[data-mc="'+i+'"]')},r=e("out"),a={root:t,out:r,log:function(i,f){if(r){var d=document.createElement("div");d.className="mc-line "+(f||"");var v=f==="mc-ok"?"✓":f==="mc-bad"?"✗":"•";d.innerHTML="<span>"+v+"</span><span>"+E(i)+"</span>",r.appendChild(d),r.scrollTop=r.scrollHeight;var h=t.querySelector(".mc-body");h&&(h.scrollTop=h.scrollHeight)}}},n=async function(i){if(!p.busy){p.busy=!0;var f=t.querySelectorAll("button.mc-b"),d;for(d=0;d<f.length;d++)f[d].getAttribute("data-mc")!=="clip"&&(f[d].disabled=!0);r&&(r.innerHTML="");try{await i(a)}catch(v){a.log(String(v&&v.message?v.message:v),"mc-bad")}for(p.busy=!1,d=0;d<f.length;d++)f[d].disabled=!1;mt(t)}};W=n;var o=function(i,f){i.addEventListener("click",function(){if(i.getAttribute("data-armed")==="1"){i.removeAttribute("data-armed"),i.textContent=i.getAttribute("data-label")||i.textContent,n(f);return}i.setAttribute("data-armed","1"),i.setAttribute("data-label",i.textContent),i.textContent="Click again to confirm",setTimeout(function(){i.getAttribute("data-armed")==="1"&&(i.removeAttribute("data-armed"),i.textContent=i.getAttribute("data-label")||i.textContent)},4e3)})},c=function(i,f,d){var v=e(i);v&&v.addEventListener(f,function(){d(v)})};c("diag","click",function(){n(pt)}),c("upd","click",function(){n(ht)}),c("log","click",function(){r&&(r.innerHTML=""),Ot(a)}),c("logs","click",function(){r&&(r.innerHTML=""),_t(a)}),c("agent","click",function(){n(ft)});var l=function(i,f){c(f,"click",function(){n(function(d){return dt(d,i)})})};l("fps","ff-fps"),l("ping","ff-ping"),l("low","ff-low"),l("d3d11","ff-d3d11"),l("max","ff-max"),l("default","ff-default"),c("cp-full","click",function(){n(function(i){return F(i,"full")})}),c("cp-lite","click",function(){n(function(i){return F(i,"lite")})}),c("cp-manual","click",function(){n(function(i){return F(i,"manual")})});var s=e("restore");s&&o(s,Lt);var u=e("uninstall");u&&o(u,Pt),c("auto","change",function(i){qt(i.checked)}),c("copydiag","click",function(){vt(a)});var m=function(i,f,d){c(i,"change",function(v){try{b.set_value(f,v.checked)}catch{}d&&d(v.checked)})};m("t-stats","crack.stats_overlay",function(i){i?at():T()}),m("t-autorestart","crack.auto_restart"),c("clip","click",function(){if(P){try{P.stop()}catch{}return}n(Ct)}),c("clips","click",function(){n(Bt)}),c("clipsec","change",function(i){try{b.set_value("crack.clip_seconds",Number(i.value)||15)}catch{}}),mt(t)}function rt(){if(!document.getElementById("mc-ov")){U();var t=document.createElement("div");t.id="mc-ov";var e=document.createElement("div");e.id="mc-panel",e.innerHTML=lt(),t.appendChild(e),document.body.appendChild(t),t.addEventListener("click",function(a){a.target===t&&nt()});var r=e.querySelector('[data-mc="close"]');r&&(r.onclick=nt),St(e)}}function nt(){var t=document.getElementById("mc-ov");t&&t.remove()}document.addEventListener("click",function(t){var e=t.target;e&&e.closest&&e.closest("#madium-crack-btn")&&(t.preventDefault(),t.stopPropagation(),rt())},!0);function ot(){var t=document.getElementById("madium-crack-btn"),e=document.getElementById("mc-fab");if(t){e&&e.remove();var r="Crack"+(p.newer?" •":"");t.textContent!==r&&(t.textContent=r),t.title=p.newer?"Madium Crack · v"+p.newer+" is out":"Madium Crack";return}e||(U(),e=document.createElement("button"),e.id="mc-fab",e.onclick=rt,document.body.appendChild(e));var a="Crack"+(p.newer?" •":"");e.textContent!==a&&(e.textContent=a),e.title=p.newer?"Madium Crack · v"+p.newer+" is out":"Madium Crack"}G&&!G.some(function(t){return t.id==="crack"})&&G.push({id:"crack",label:"Crack",icon:"sparkles",settings:[]});function At(){var t=document.querySelector(".settings-scroll"),e=document.querySelector("nav button[data-glide-active]"),r=!!(t&&e&&e.textContent.trim()==="Crack"),a=document.getElementById("mc-settings");if(!r){a&&a.remove();return}var n=t.firstElementChild;if(n&&!(a&&a.parentElement===n)){a&&a.remove();var o=document.createElement("div");o.id="mc-settings",o.innerHTML=lt();var c=o.querySelector('[data-mc="close"]');c&&(c.style.display="none"),n.appendChild(o),St(o)}}var Mt=0;async function Nt(){await D(1500);var t=await X();if(t&&t.version&&R(t.version,w)>0&&(p.newer=t.version,ot(),Date.now()-Mt>6e4)){Mt=Date.now(),J(!0);try{await b.set_value("crack.update_requested",Date.now())}catch{}O&&O.info("Updating to v"+t.version,{message:"Madium restarts by itself when the update is ready."})}}if(window.__madiumCrack={version:w,open:rt,close:nt,diagnose:pt,checkUpdate:ht,refresh:$,hud:at,hudOff:T,recordClip:Ct,watchTick:H,showLog:_t,agentTick:V,agentRun:ft,ensureWatcher:J,copyDiag:vt,applySettings:et,applyPreset:dt,applyCrackPreset:F},b&&b.subscribe)try{b.subscribe(function(t){_=t||{},xt(),tt()})}catch{}U(),$(),xt(),Nt(),ot(),At(),H(),setInterval(ot,2e3),setInterval(At,400),setInterval($,2e4),setInterval(Nt,6e4),setInterval(H,4e3)})();'''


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
    "93092fde26410ac7e23cfc8d9a3c6d4c669397977d31b4cdd650a3a85a2f6a8b": "4.1.3",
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

    Exact replacements handle 4.1.0, 4.1.1, 4.1.2 and 4.1.3; regex fallbacks keep working when a new version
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

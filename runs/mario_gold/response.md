# SUPER PIXEL BROS. — single-file arcade platformer

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SUPER PIXEL BROS. — single-file platformer</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bungee&family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@400;500;600;700&family=Press+Start+2P&display=swap" rel="stylesheet">
<style>
:root{
  --ink:#0a0912; --panel:#161327; --panel2:#1d1930; --line:#332c4d; --line2:#443a63;
  --cream:#f5ece0; --dim:#a49bc0; --amber:#ffc245; --red:#ff4d54; --teal:#3fd6c4; --blue:#6d97ff;
  --shadow:0 18px 40px rgba(0,0,0,.55);
}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{
  background:var(--ink); color:var(--cream);
  font-family:'IBM Plex Sans',system-ui,sans-serif;
  -webkit-font-smoothing:antialiased; overflow-x:hidden;
}
/* ---------- ambient ---------- */
.ambient{position:fixed;inset:0;z-index:0;pointer-events:none;overflow:hidden}
.ambient .grid{
  position:absolute;inset:-40%;
  background-image:linear-gradient(rgba(255,255,255,.045) 1px,transparent 1px),
                   linear-gradient(90deg,rgba(255,255,255,.045) 1px,transparent 1px);
  background-size:46px 46px;
  transform:perspective(600px) rotateX(58deg) translateY(0);
  animation:drift 22s linear infinite; opacity:.5;
}
@keyframes drift{to{background-position:0 46px,46px 0}}
.ambient .glow{position:absolute;border-radius:50%;filter:blur(90px);opacity:.35;animation:pulse 11s ease-in-out infinite}
.g1{width:520px;height:520px;background:#ff4d54;top:-160px;left:-120px}
.g2{width:460px;height:460px;background:#ffc245;top:35%;right:-140px;animation-delay:-3s}
.g3{width:560px;height:560px;background:#2f6bff;bottom:-220px;left:38%;animation-delay:-6s}
@keyframes pulse{0%,100%{opacity:.22;transform:scale(1)}50%{opacity:.4;transform:scale(1.12)}}
.ambient::after{content:"";position:absolute;inset:0;background:radial-gradient(120% 90% at 50% 0%,transparent 40%,#0a0912 100%)}

.wrap{position:relative;z-index:1;max-width:1360px;margin:0 auto;padding:26px 20px 70px}

/* ---------- marquee ---------- */
.marquee{position:relative;border:2px solid var(--line);border-radius:14px;background:
  linear-gradient(180deg,#221c38,#14111f 60%);box-shadow:var(--shadow),inset 0 1px 0 rgba(255,255,255,.08);overflow:hidden}
.bulbs{display:flex;gap:14px;padding:10px 18px 0;flex-wrap:wrap}
.bulb{width:7px;height:7px;border-radius:50%;background:#ffd76e;box-shadow:0 0 10px #ffb32e;animation:blink 1.6s steps(2) infinite}
.bulb:nth-child(2n){animation-delay:-.8s;background:#ff8a8a;box-shadow:0 0 10px #ff4d54}
@keyframes blink{50%{opacity:.25;box-shadow:none}}
.marquee-inner{padding:14px 26px 26px;display:grid;gap:14px}
.badge{display:inline-flex;align-items:center;gap:8px;font-family:'IBM Plex Mono',monospace;font-size:11px;letter-spacing:.22em;color:var(--amber);text-transform:uppercase}
.badge::before{content:"";width:26px;height:2px;background:var(--amber);display:inline-block}
h1.title{margin:0;font-family:'Bungee',cursive;font-size:clamp(38px,7.4vw,92px);line-height:.86;letter-spacing:.01em}
h1.title span{display:inline-block}
.t-super{color:var(--cream);text-shadow:5px 5px 0 var(--red)}
.t-pixel{color:var(--amber);text-shadow:5px 5px 0 #6b2a00}
.t-bros{color:var(--teal);text-shadow:5px 5px 0 #0d4a4a}
.tagline{margin:0;max-width:62ch;color:var(--dim);font-size:15.5px;line-height:1.65}
.tagline b{color:var(--cream);font-weight:600}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.chip{font-family:'IBM Plex Mono',monospace;font-size:10.5px;letter-spacing:.14em;text-transform:uppercase;
  padding:6px 10px;border:1px solid var(--line2);border-radius:999px;color:var(--dim);background:rgba(255,255,255,.03);transition:.25s}
.chip:hover{color:#0a0912;background:var(--amber);border-color:var(--amber);transform:translateY(-2px)}

/* ---------- deck ---------- */
.deck{display:grid;grid-template-columns:250px minmax(0,1fr) 250px;gap:18px;margin-top:22px;align-items:start}
.panel{border:1px solid var(--line);border-radius:12px;background:linear-gradient(180deg,var(--panel2),var(--panel));
  box-shadow:var(--shadow),inset 0 1px 0 rgba(255,255,255,.06);padding:16px;position:relative}
.panel::before,.panel::after{content:"";position:absolute;width:6px;height:6px;border-radius:50%;background:#0a0912;box-shadow:inset 0 1px 1px rgba(255,255,255,.25);top:9px}
.panel::before{left:9px}.panel::after{right:9px}
.p-title{font-family:'IBM Plex Mono',monospace;font-size:10.5px;letter-spacing:.24em;text-transform:uppercase;color:var(--amber);margin:6px 0 14px}
.p-sub{font-family:'IBM Plex Mono',monospace;font-size:10.5px;letter-spacing:.24em;text-transform:uppercase;color:var(--dim);margin:20px 0 10px}

.ctrl-row{display:flex;align-items:center;gap:10px;margin-bottom:9px;color:var(--dim);font-size:12.5px}
.ctrl-row .lbl{margin-left:auto;color:var(--cream);font-weight:600;font-size:12px;text-align:right}
.key{display:inline-flex;min-width:32px;height:30px;padding:0 7px;align-items:center;justify-content:center;border-radius:7px;
  background:linear-gradient(#2b2542,#191527);border:1px solid #3d3660;color:var(--cream);
  font-family:'IBM Plex Mono',monospace;font-size:10.5px;box-shadow:0 3px 0 #0b0916,inset 0 1px 0 rgba(255,255,255,.14);
  transition:transform .07s ease,box-shadow .12s ease,background .12s ease,color .12s ease}
.key.on{transform:translateY(3px);box-shadow:0 0 0 #000,0 0 20px rgba(255,194,69,.6);background:linear-gradient(#ffdc80,#f0a41f);color:#1a1204}

.readout{display:grid;grid-template-columns:1fr auto;gap:6px 10px;font-family:'IBM Plex Mono',monospace;font-size:12px}
.readout dt{color:var(--dim);letter-spacing:.1em;font-size:10.5px;text-transform:uppercase;align-self:center}
.readout dd{margin:0;text-align:right;font-weight:600;color:var(--cream);font-variant-numeric:tabular-nums}
.readout dd.hot{color:var(--amber)}
.meter{height:8px;border-radius:4px;background:#0e0c1a;border:1px solid var(--line);overflow:hidden;margin-top:14px}
.meter i{display:block;height:100%;background:linear-gradient(90deg,var(--red),var(--amber));width:0%;transition:width .2s}

/* ---------- cabinet ---------- */
.cabinet{border:2px solid var(--line);border-radius:16px;background:linear-gradient(180deg,#211b36,#100e1c);
  padding:16px;box-shadow:var(--shadow),inset 0 1px 0 rgba(255,255,255,.07)}
.bezel{position:relative;background:#04030a;border-radius:10px;overflow:hidden;box-shadow:inset 0 0 0 4px #0d0b16,inset 0 0 40px rgba(0,0,0,.9)}
canvas#screen{display:block;width:100%;height:auto;aspect-ratio:8/7;image-rendering:pixelated;image-rendering:crisp-edges;background:#000}
.crt{position:absolute;inset:0;pointer-events:none;background:repeating-linear-gradient(0deg,rgba(0,0,0,.22) 0 1px,transparent 1px 3px);mix-blend-mode:multiply;opacity:.7}
.glare{position:absolute;inset:0;pointer-events:none;background:radial-gradient(120% 70% at 22% 0%,rgba(255,255,255,.10),transparent 55%),radial-gradient(140% 110% at 50% 50%,transparent 55%,rgba(0,0,0,.55))}
.cab-strip{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:14px}
.btn{font-family:'IBM Plex Mono',monospace;font-size:11px;letter-spacing:.16em;text-transform:uppercase;font-weight:600;
  padding:11px 16px;border-radius:9px;border:1px solid #4a4069;color:var(--cream);background:linear-gradient(#2c2543,#1a1629);
  box-shadow:0 4px 0 #0a0814,inset 0 1px 0 rgba(255,255,255,.12);cursor:pointer;transition:.14s}
.btn:hover{transform:translateY(-2px);border-color:var(--amber);color:var(--amber);box-shadow:0 6px 0 #0a0814,0 0 24px rgba(255,194,69,.25)}
.btn:active{transform:translateY(2px);box-shadow:0 1px 0 #0a0814}
.btn.primary{background:linear-gradient(#ffcf5a,#f0940f);color:#1a1204;border-color:#ffdf96}
.btn.primary:hover{color:#1a1204}
.led{margin-left:auto;display:flex;align-items:center;gap:8px;font-family:'IBM Plex Mono',monospace;font-size:10px;letter-spacing:.2em;color:var(--dim)}
.led i{width:9px;height:9px;border-radius:50%;background:var(--teal);box-shadow:0 0 12px var(--teal);animation:blink 1.1s steps(2) infinite}

.touch{display:none;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:12px}
.tbtn{user-select:none;-webkit-user-select:none;touch-action:none;height:62px;border-radius:12px;border:1px solid #4a4069;
  background:linear-gradient(#2c2543,#171327);color:var(--cream);font-family:'IBM Plex Mono',monospace;font-size:12px;letter-spacing:.1em}
.tbtn:active{background:linear-gradient(#ffcf5a,#f0940f);color:#1a1204}
@media (hover:none){.touch{display:grid}}

/* ---------- lower ---------- */
.lower{margin-top:26px;display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:16px}
.card{border:1px solid var(--line);border-radius:12px;background:linear-gradient(180deg,var(--panel2),var(--panel));padding:18px;
  transition:transform .3s cubic-bezier(.2,.8,.2,1),border-color .3s,box-shadow .3s}
.card:hover{transform:translateY(-5px);border-color:var(--line2);box-shadow:0 22px 40px rgba(0,0,0,.5)}
.card h3{margin:12px 0 6px;font-family:'Bungee',cursive;font-size:16px;letter-spacing:.02em}
.card p{margin:0;color:var(--dim);font-size:13px;line-height:1.6}
.ico{width:46px;height:46px;border-radius:10px;display:grid;place-items:center;background:#0e0c1a;border:1px solid var(--line)}
.card:hover .ico{transform:scale(1.08)}
.ico svg{transition:transform .3s}
.note{margin-top:22px;border-left:3px solid var(--amber);padding:12px 16px;color:var(--dim);font-size:13px;background:rgba(255,194,69,.05);border-radius:0 10px 10px 0}
footer{margin-top:34px;display:flex;justify-content:space-between;gap:14px;flex-wrap:wrap;
  font-family:'IBM Plex Mono',monospace;font-size:10.5px;letter-spacing:.18em;text-transform:uppercase;color:#6b6288}
.reveal{opacity:0;transform:translateY(20px)}
.reveal.in{opacity:1;transform:none;transition:opacity .7s ease,transform .7s cubic-bezier(.2,.8,.2,1)}
@media(max-width:1080px){.deck{grid-template-columns:1fr}.panel{order:2}.cabinet{order:1}}
</style>
</head>
<body>
<div class="ambient"><div class="grid"></div><div class="glow g1"></div><div class="glow g2"></div><div class="glow g3"></div></div>

<div class="wrap">
  <header class="marquee">
    <div class="bulbs" id="bulbs"></div>
    <div class="marquee-inner">
      <div class="badge">Cabinet 01 · 8-bit · 60 fps</div>
      <h1 class="title"><span class="t-super">SUPER</span> <span class="t-pixel">PIXEL</span> <span class="t-bros">BROS.</span></h1>
      <p class="tagline">A complete run-and-gun platformer engine — <b>momentum physics, tile collision, bumpable blocks, stompy enemies, power-ups, parallax worlds and a chiptune soundtrack</b> — hand-written in one HTML file with zero libraries.</p>
      <div class="chips">
        <span class="chip">Momentum &amp; skid</span><span class="chip">Coyote jump</span><span class="chip">Brick smash</span>
        <span class="chip">Shell kicks</span><span class="chip">Fireballs</span><span class="chip">Moving platforms</span>
        <span class="chip">3 courses</span><span class="chip">Web Audio</span>
      </div>
    </div>
  </header>

  <main class="deck">
    <aside class="panel">
      <div class="p-title">Control Deck</div>
      <div class="ctrl-row"><span class="key" data-key="left">←</span><span class="key" data-key="right">→</span><span class="lbl">Move</span></div>
      <div class="ctrl-row"><span class="key" data-key="run">SHIFT</span><span class="lbl">Dash</span></div>
      <div class="ctrl-row"><span class="key" data-key="jump">SPACE</span><span class="lbl">Jump (hold)</span></div>
      <div class="ctrl-row"><span class="key" data-key="fire">X</span><span class="lbl">Throw fireball</span></div>
      <div class="ctrl-row"><span class="key" data-key="down">↓</span><span class="lbl">Crouch / drop</span></div>
      <div class="ctrl-row"><span class="key" data-key="start">ENTER</span><span class="lbl">Start / Next</span></div>
      <div class="ctrl-row"><span class="key" data-key="pause">P</span><span class="lbl">Pause</span></div>
      <div class="ctrl-row"><span class="key" data-key="mute">M</span><span class="lbl">Mute</span></div>
      <div class="p-sub">Live telemetry</div>
      <dl class="readout">
        <dt>Score</dt><dd id="rScore">000000</dd>
        <dt>Hi-Score</dt><dd id="rHi" class="hot">000000</dd>
        <dt>Coins</dt><dd id="rCoins">00</dd>
        <dt>Lives</dt><dd id="rLives">3</dd>
        <dt>Course</dt><dd id="rWorld">—</dd>
        <dt>Time left</dt><dd id="rTime">400</dd>
        <dt>Form</dt><dd id="rForm">SMALL</dd>
      </dl>
      <div class="meter"><i id="mTime"></i></div>
    </aside>

    <section class="cabinet">
      <div class="bezel">
        <canvas id="screen" width="256" height="224" tabindex="0"></canvas>
        <div class="crt"></div><div class="glare"></div>
      </div>
      <div class="cab-strip">
        <button class="btn primary" id="btnStart">Insert Coin</button>
        <button class="btn" id="btnMute">Sound: On</button>
        <button class="btn" id="btnRestart">Restart</button>
        <span class="led"><i></i>PWR</span>
      </div>
      <div class="touch">
        <button class="tbtn" data-k="left">◀</button>
        <button class="tbtn" data-k="jump">JUMP</button>
        <button class="tbtn" data-k="right">▶</button>
        <button class="tbtn" data-k="run">DASH</button>
        <button class="tbtn" data-k="fire">FIRE</button>
        <button class="tbtn" data-k="start">START</button>
      </div>
    </section>

    <aside class="panel">
      <div class="p-title">Field Manual</div>
      <div class="ctrl-row" style="align-items:flex-start;gap:12px">
        <div class="ico"><svg width="26" height="26" viewBox="0 0 16 16"><rect x="3" y="2" width="10" height="7" fill="#a3541f"/><rect x="2" y="5" width="12" height="4" fill="#c9702e"/><rect x="4" y="6" width="2" height="2" fill="#fff"/><rect x="10" y="6" width="2" height="2" fill="#fff"/><rect x="5" y="7" width="1" height="1" fill="#111"/><rect x="10" y="7" width="1" height="1" fill="#111"/><rect x="2" y="12" width="5" height="2" fill="#3a2a1a"/><rect x="9" y="12" width="5" height="2" fill="#3a2a1a"/></svg></div>
        <div style="flex:1"><div style="color:var(--cream);font-weight:600;font-size:13px">Goomba</div><div style="font-size:12px">Stomp it. It walks off ledges on purpose. 100 pts.</div></div>
      </div>
      <div class="ctrl-row" style="align-items:flex-start;gap:12px">
        <div class="ico"><svg width="26" height="26" viewBox="0 0 16 16"><rect x="9" y="1" width="5" height="5" fill="#59c13f"/><rect x="12" y="2" width="1" height="1" fill="#111"/><rect x="2" y="5" width="12" height="7" fill="#2f8f2f"/><rect x="3" y="6" width="10" height="5" fill="#e8d9a8"/><rect x="5" y="6" width="2" height="2" fill="#2f8f2f"/><rect x="9" y="8" width="2" height="2" fill="#2f8f2f"/><rect x="3" y="13" width="4" height="2" fill="#f0b088"/><rect x="9" y="13" width="4" height="2" fill="#f0b088"/></svg></div>
        <div style="flex:1"><div style="color:var(--cream);font-weight:600;font-size:13px">Koopa &amp; Shell</div><div style="font-size:12px">Stomp → shell. Touch a still shell to kick it into a chain-scoring bowling ball.</div></div>
      </div>
      <div class="ctrl-row" style="align-items:flex-start;gap:12px">
        <div class="ico"><svg width="26" height="26" viewBox="0 0 16 16"><rect x="6" y="8" width="4" height="7" fill="#2f9e46"/><rect x="3" y="2" width="10" height="6" fill="#e03a3a"/><rect x="3" y="5" width="10" height="2" fill="#fff"/><rect x="5" y="5" width="1" height="2" fill="#e03a3a"/><rect x="9" y="5" width="1" height="2" fill="#e03a3a"/></svg></div>
        <div style="flex:1"><div style="color:var(--cream);font-weight:600;font-size:13px">Piranha</div><div style="font-size:12px">Untouchable from above. Time your dash — or burn it. 200 pts.</div></div>
      </div>
      <div class="p-sub">Blocks</div>
      <div style="font-size:12.5px;color:var(--dim);line-height:1.75">
        <b style="color:var(--amber)">?</b> — coin, mushroom, flower, star or life.<br>
        <b style="color:var(--amber)">Brick</b> — smash it while big or fiery.<br>
        <b style="color:var(--amber)">Coin</b> — 100 coins = extra life.<br>
        <b style="color:var(--amber)">Pole</b> — higher flag contact = bigger bonus.
      </div>
    </aside>
  </main>

  <section class="lower">
    <div class="card reveal"><div class="ico"><svg width="26" height="26" viewBox="0 0 16 16"><path d="M2 13 L8 3 L14 13" fill="none" stroke="#ffc245" stroke-width="2"/></svg></div><h3>Momentum</h3><p>Acceleration, friction, skid-turn and a dash speed that carries. Jump velocity scales with horizontal speed, and holding the button halves gravity mid-rise.</p></div>
    <div class="card reveal"><div class="ico"><svg width="26" height="26" viewBox="0 0 16 16"><rect x="2" y="2" width="5" height="5" fill="#3fd6c4"/><rect x="9" y="9" width="5" height="5" fill="#3fd6c4"/><rect x="9" y="2" width="5" height="5" fill="#1c6f66"/><rect x="2" y="9" width="5" height="5" fill="#1c6f66"/></svg></div><h3>Tile solver</h3><p>Axis-separated AABB resolution against a 15-row grid. Head-bumps resolve to the nearest column, bump-animate, kill what stands on top, and spit out items.</p></div>
    <div class="card reveal"><div class="ico"><svg width="26" height="26" viewBox="0 0 16 16"><circle cx="8" cy="8" r="5" fill="#ff4d54"/><circle cx="8" cy="8" r="2" fill="#ffd76e"/></svg></div><h3>Chiptune</h3><p>Every blip and both music tracks are synthesised live with oscillators and noise buffers — no sample files, no assets, no requests.</p></div>
    <div class="card reveal"><div class="ico"><svg width="26" height="26" viewBox="0 0 16 16"><rect x="2" y="4" width="12" height="8" fill="none" stroke="#6d97ff" stroke-width="2"/><rect x="5" y="12" width="2" height="3" fill="#6d97ff"/><rect x="9" y="12" width="2" height="3" fill="#6d97ff"/></svg></div><h3>Three courses</h3><p>Overworld, underground and a dusk sky-garden with moving platforms. Each has its own palette, parallax layer and soundtrack.</p></div>
  </section>

  <div class="note">Fan-made engine exercise: original art, code and music. No external assets — open this file and play.</div>
  <footer><span>© Home Arcade · Cab-01</span><span>Built with canvas 2D + Web Audio</span></footer>
</div>

<script>
(()=>{
"use strict";
/* ============================================================
   0. BOOT / DOM
============================================================ */
const cv=document.getElementById('screen'), ctx=cv.getContext('2d');
ctx.imageSmoothingEnabled=false;
const VW=256, VH=224, TILE=16, ROWS=15, GROUND=13;
const bulbs=document.getElementById('bulbs');
for(let i=0;i<26;i++){const b=document.createElement('span');b.className='bulb';b.style.animationDelay=(-i*0.13)+'s';bulbs.appendChild(b);}
const $=id=>document.getElementById(id);
const R={score:$('rScore'),hi:$('rHi'),coins:$('rCoins'),lives:$('rLives'),world:$('rWorld'),time:$('rTime'),form:$('rForm'),mTime:$('mTime')};
document.fonts&&document.fonts.load('8px "Press Start 2P"').catch(()=>{});

/* ============================================================
   1. INPUT
============================================================ */
const keys={left:0,right:0,up:0,down:0,jump:0,run:0,fire:0};
let jumpPressed=false, startPressed=false, pausePressed=false, mutePressed=false;
const MAP={ArrowLeft:'left',KeyA:'left',ArrowRight:'right',KeyD:'right',ArrowDown:'down',KeyS:'down',
  ArrowUp:'up',KeyW:'up',Space:'jump',KeyZ:'jump',KeyJ:'jump',ShiftLeft:'run',ShiftRight:'run',
  KeyX:'fire',KeyK:'fire',KeyP:'pause',Enter:'start',KeyM:'mute'};
function setKey(code,val){
  const k=MAP[code]; if(!k) return false;
  if(k==='pause'){ if(val&&!pausePressed){pausePressed=true;togglePause();} if(!val)pausePressed=false; return true;}
  if(k==='mute'){ if(val&&!mutePressed){mutePressed=true;toggleMute();} if(!val)mutePressed=false; return true;}
  if(k==='start'){ if(val&&!startPressed){startPressed=true;onStart();} if(!val)startPressed=false; return true;}
  if(k==='jump'&&val&&!keys.jump) jumpPressed=true;
  keys[k]=val?1:0;
  document.querySelectorAll('.key[data-key="'+k+'"]').forEach(e=>e.classList.toggle('on',!!val));
  return true;
}
addEventListener('keydown',e=>{ if(setKey(e.code,true)) e.preventDefault(); },{passive:false});
addEventListener('keyup',e=>{ if(setKey(e.code,false)) e.preventDefault(); },{passive:false});
document.querySelectorAll('.touch .tbtn').forEach(b=>{
  const k=b.dataset.k;
  const on=e=>{e.preventDefault(); audio(); setKey(k==='start'?'Enter':(k==='mute'?'KeyM':k==='pause'?'KeyP':({left:'ArrowLeft',right:'ArrowRight',jump:'Space',run:'ShiftLeft',fire:'KeyX',down:'ArrowDown'})[k]),true);};
  const off=e=>{e.preventDefault(); setKey(k==='start'?'Enter':(k==='mute'?'KeyM':k==='pause'?'KeyP':({left:'ArrowLeft',right:'ArrowRight',jump:'Space',run:'ShiftLeft',fire:'KeyX',down:'ArrowDown'})[k]),false);};
  b.addEventListener('pointerdown',on); b.addEventListener('pointerup',off); b.addEventListener('pointerleave',off); b.addEventListener('pointercancel',off);
});
document.addEventListener('visibilitychange',()=>{ if(document.hidden&&game.state==='play') game.paused=true; });

/* ============================================================
   2. AUDIO (synth + sequencer)
============================================================ */
let AC=null,master=null,sfxG=null,musG=null,noiseBuf=null,muted=false;
function audio(){
  if(AC){ if(AC.state==='suspended')AC.resume(); return; }
  try{ AC=new (window.AudioContext||window.webkitAudioContext)(); }catch(e){ return; }
  master=AC.createGain(); master.gain.value=0.75; master.connect(AC.destination);
  sfxG=AC.createGain(); sfxG.gain.value=0.42; sfxG.connect(master);
  musG=AC.createGain(); musG.gain.value=0.13; musG.connect(master);
  noiseBuf=AC.createBuffer(1,Math.floor(AC.sampleRate*0.4),AC.sampleRate);
  const d=noiseBuf.getChannelData(0); for(let i=0;i<d.length;i++) d[i]=Math.random()*2-1;
}
function tone({f=440,f2=null,d=.12,type='square',v=.3,when=0,dest=null}){
  if(!AC||muted) return;
  const t0=AC.currentTime+when, o=AC.createOscillator(), g=AC.createGain();
  o.type=type; o.frequency.setValueAtTime(f,t0);
  if(f2) o.frequency.exponentialRampToValueAtTime(Math.max(24,f2),t0+d);
  g.gain.setValueAtTime(0.0001,t0); g.gain.linearRampToValueAtTime(v,t0+.01);
  g.gain.exponentialRampToValueAtTime(0.0001,t0+d);
  o.connect(g); g.connect(dest||sfxG); o.start(t0); o.stop(t0+d+.03);
}
function noise({d=.15,v=.3,when=0,f=1400,q=1}){
  if(!AC||muted||!noiseBuf) return;
  const t0=AC.currentTime+when, s=AC.createBufferSource(); s.buffer=noiseBuf;
  const bp=AC.createBiquadFilter(); bp.type='bandpass'; bp.frequency.value=f; bp.Q.value=q;
  const g=AC.createGain(); g.gain.setValueAtTime(v,t0); g.gain.exponentialRampToValueAtTime(0.0001,t0+d);
  s.connect(bp); bp.connect(g); g.connect(sfxG); s.start(t0); s.stop(t0+d+.02);
}
function seq(list,when,gap,type,v){ list.forEach((n,i)=>{ if(n) tone({f:440*Math.pow(2,(n-69)/12),d:gap*1.7,type,v,when:when+i*gap}); }); }
function sfx(name){
  if(!AC||muted) return;
  switch(name){
    case 'jump': tone({f:340,f2:760,d:.16,type:'square',v:.22}); break;
    case 'jumpBig': tone({f:260,f2:620,d:.2,type:'square',v:.24}); break;
    case 'coin': tone({f:988,d:.07,type:'square',v:.24}); tone({f:1319,d:.16,type:'square',v:.22,when:.07}); break;
    case 'stomp': noise({d:.1,v:.28,f:420,q:.7}); tone({f:200,f2:90,d:.1,type:'triangle',v:.22}); break;
    case 'bump': tone({f:180,f2:110,d:.09,type:'square',v:.2}); break;
    case 'block': tone({f:520,f2:300,d:.1,type:'square',v:.2}); noise({d:.06,v:.14,f:900}); break;
    case 'brick': noise({d:.22,v:.34,f:1100,q:.5}); tone({f:140,f2:60,d:.2,type:'sawtooth',v:.16}); break;
    case 'appear': seq([72,76,79,84],0,.06,'triangle',.2); break;
    case 'power': seq([60,64,67,72,76,79,84],0,.05,'square',.2); break;
    case 'powerDown': seq([76,72,67,64,60],0,.055,'square',.2); break;
    case '1up': seq([79,84,88,91],0,.08,'triangle',.22); break;
    case 'fire': noise({d:.12,v:.2,f:2200,q:.6}); tone({f:1200,f2:200,d:.14,type:'sawtooth',v:.14}); break;
    case 'kick': tone({f:900,f2:200,d:.12,type:'square',v:.2}); break;
    case 'die': seq([79,72,67,60,55,48],0,.11,'square',.24); noise({d:.3,v:.14,f:300}); break;
    case 'flag': seq([84,81,77,72,69,65,61],0,.06,'square',.2); break;
    case 'clear': seq([52,60,65,69,72,76,79,84],0,.1,'square',.22); seq([40,48,52,57,64,69,72,76],0,.1,'triangle',.2); break;
    case 'ui': tone({f:660,d:.05,type:'square',v:.16}); break;
    case 'pause': tone({f:440,f2:220,d:.12,type:'triangle',v:.18}); break;
  }
}
const TRACKS={
  overworld:{bpm:152,lt:'square',bt:'triangle',
    lead:[76,0,79,84,79,0,77,76, 79,0,84,0,83,0,0,0, 81,0,79,76,0,77,79,0, 76,0,0,72,74,76,0,0],
    bass:[48,0,55,48,48,0,55,48, 45,0,52,45,45,0,52,45, 41,0,48,41,41,0,48,41, 43,0,50,43,43,0,50,43]},
  underground:{bpm:132,lt:'square',bt:'square',
    lead:[0,0,0,0,0,0,0,0, 0,0,0,0,0,0,0,0, 0,0,0,0,0,0,0,0, 0,0,0,0,0,0,0,0],
    bass:[36,0,43,0,36,0,43,0, 34,0,41,0,34,0,41,0, 33,0,40,0,33,0,40,0, 35,0,42,0,35,0,42,0]},
  sky:{bpm:140,lt:'triangle',bt:'triangle',
    lead:[69,0,72,76,72,0,69,0, 67,0,71,74,71,0,67,0, 64,0,68,71,68,0,64,0, 65,0,69,72,0,0,0,0],
    bass:[33,0,40,45,33,0,40,45, 31,0,38,43,31,0,38,43, 28,0,35,40,28,0,35,40, 29,0,36,41,29,0,36,41]}
};
let mTrack=null,mStep=0,mNext=0;
function setTrack(n){ if(mTrack===n) return; mTrack=n; mStep=0; mNext=AC?AC.currentTime+.06:0; }
function musicTick(){
  if(!AC||muted||!mTrack||game.paused||game.state==='title'||game.state==='gameover') return;
  const tr=TRACKS[mTrack], sp=60/tr.bpm/2;
  if(mNext<AC.currentTime) mNext=AC.currentTime+.03;
  while(mNext<AC.currentTime+.18){
    const i=mStep%32, l=tr.lead[i], b=tr.bass[i];
    if(l) tone({f:440*Math.pow(2,(l-69)/12),d:sp*1.7,type:tr.lt,v:.16,when:mNext-AC.currentTime,dest:musG});
    if(b) tone({f:440*Math.pow(2,(b-69)/12),d:sp*1.8,type:tr.bt,v:.2,when:mNext-AC.currentTime,dest:musG});
    if(mStep%4===2) noise({d:.03,v:.05,f:6000,q:.8,when:mNext-AC.currentTime});
    mStep++; mNext+=sp;
  }
}

/* ============================================================
   3. THEMES
============================================================ */
const TH={
 overworld:{skyA:'#2f6ae8',skyB:'#9fd0ff',dirt:'#cd7238',dirtD:'#8a4520',dirtL:'#f0ab77',grass:'#43b04a',grassD:'#25813a',
   brick:'#cd6a30',brickD:'#7d3a15',brickL:'#f2a86c',stone:'#a9a9b5',stoneD:'#5d5d70',stoneL:'#e6e6ef',
   pipe:'#2ba24c',pipeD:'#15682f',pipeL:'#7fe593',wood:'#b5722f',woodD:'#6d3f16',woodL:'#e0a86b',
   used:'#8f8f9d',usedD:'#4b4b5c',coin:'#ffcf3f',coinD:'#c98a15',rock:'#8f8f9d',rockD:'#4b4b5c',
   hill:'#2f9e46',hillD:'#1c6d30',cloud:'#ffffff',cloudS:'#d9e6f5',pole:'#cfd6e6',dark:'#160f24'},
 underground:{skyA:'#04060f',skyB:'#0a1230',dirt:'#1f8fa0',dirtD:'#0c4552',dirtL:'#68dbe9',grass:'#3ac9c0',grassD:'#127c7a',
   brick:'#1f7f96',brickD:'#0a3d4c',brickL:'#5cd0e2',stone:'#7f8aa0',stoneD:'#3a4258',stoneL:'#c3ccdd',
   pipe:'#2ba24c',pipeD:'#15682f',pipeL:'#7fe593',wood:'#8f6f4a',woodD:'#4c3a24',woodL:'#c1a071',
   used:'#6f7a90',usedD:'#39415a',coin:'#ffcf3f',coinD:'#c98a15',rock:'#20707f',rockD:'#0a3241',
   hill:'#0d3a45',hillD:'#06222a',cloud:'#123',cloudS:'#0a1a2c',pole:'#cfd6e6',dark:'#02030a'},
 sky:{skyA:'#2a1a55',skyB:'#ff9a5c',dirt:'#6f5a94',dirtD:'#3b2f5c',dirtL:'#a894d3',grass:'#9a7ce6',grassD:'#5f47a0',
   brick:'#7a5aa8',brickD:'#3d2b60',brickL:'#bda2e6',stone:'#8e8ab0',stoneD:'#4a4670',stoneL:'#d6d2f0',
   pipe:'#37b98e',pipeD:'#1a6e57',pipeL:'#8ff0d2',wood:'#c07a3a',woodD:'#6f4318',woodL:'#eeb478',
   used:'#77719a',usedD:'#413c62',coin:'#ffe066',coinD:'#d09a1c',rock:'#5a4a80',rockD:'#2e2450',
   hill:'#3a2a66',hillD:'#241a45',cloud:'#ffb08a',cloudS:'#e08a63',pole:'#e6e0ff',dark:'#150e2e'}
};

/* ============================================================
   4. LEVELS
============================================================ */
const LEVELS=[
{ id:'1-1',theme:'overworld',w:186,time:400,
  ground:[[0,68],[71,152],[155,185]],
  f:[
   ['q',14,9,'coin'],
   ['b',18,9,1],['b',19,9,1],['q',20,9,'power'],['b',21,9,1],['b',22,9,1],
   ['b',18,5,1],['b',19,5,1],['b',20,5,1],['q',21,5,'life'],['b',22,5,1],
   ['c',25,8,4],
   ['pipe',30,2],['goomba',34],
   ['pipe',40,3,'piranha'],['goomba',44],['goomba',46],
   ['b',48,9,1],['b',49,9,1],['b',50,9,1],['q',51,9,'power'],['b',52,9,1],['b',53,9,1],
   ['pipe',58,4],['c',69,9,2],
   ['b',74,9,1],['b',75,9,1],['q',76,9,'coin'],['b',77,9,1],['koopa',82],
   ['plat',84,6,5],['c',84,5,5],
   ['q',92,9,'flower'],
   ['stair',96,4,1],['stair',100,4,-1],
   ['b',108,5,7],['c',108,4,7],['goomba',110],['goomba',111],
   ['koopa',118],['pipe',122,2],['pipe',130,4,'piranha'],
   ['q',136,9,'coin'],['q',137,9,'power'],['c',141,9,5],['goomba',147],['goomba',148],
   ['stair',156,4,1],['flag',166],['castle',172],['wall',182]
  ]},
{ id:'1-2',theme:'underground',w:150,time:380,
  ground:[[0,54],[58,94],[98,149]],
  f:[
   ['ceil',0,1],
   ['b',8,9,5],['q',10,9,'coin'],['c',8,8,5],
   ['pipe',18,2],['q',22,5,'flower'],['b',23,5,4],
   ['c',26,11,6],['b',26,4,9],['q',30,4,'coin'],
   ['goomba',36],['goomba',38],['goomba',40],
   ['b',44,9,4],['c',44,8,4],
   ['plat',53,9,6],['c',55,8,3],
   ['b',60,9,7],['b',62,5,3],['koopa',70],['c',72,11,7],
   ['rock',80,9,1],['rock',80,8,1],['rock',80,10,1],['rock',80,11,1],
   ['b',84,9,7],['q',87,9,'power'],
   ['plat',93,8,7],['c',95,7,3],
   ['goomba',100],['goomba',102],['koopa',106],
   ['c',108,5,7],['b',110,9,7],['q',113,9,'coin'],
   ['stair',120,5,1],['flag',132],['castle',138],['wall',146]
  ]},
{ id:'1-3',theme:'sky',w:170,time:420,
  ground:[[0,24],[46,64],[100,169]],
  f:[
   ['pipe',12,2],['goomba',18],['goomba',21],
   ['plat',26,10,3],['c',26,9,3],
   ['plat',31,8,3],['c',31,7,3],
   ['mplat',36,10,2,'y',6,11,0.75],
   ['plat',41,9,3],['c',41,8,3],
   ['koopa',50],['b',52,9,3],['q',53,9,'power'],['b',54,9,1],['c',52,8,3],
   ['pipe',58,3,'piranha'],
   ['mplat',66,10,3,'x',66,80,0.85],
   ['plat',74,6,3],['c',74,5,3],
   ['plat',84,8,3],['hopper',85,7],
   ['mplat',90,10,2,'y',5,11,0.95],
   ['goomba',104],['goomba',106],
   ['b',110,9,5],['q',112,9,'coin'],['c',110,8,5],
   ['koopa',118],['b',122,5,4],['q',123,5,'flower'],
   ['pipe',128,4,'piranha'],['goomba',134],['goomba',135],
   ['stair',138,5,1],['flag',148],['castle',154],['wall',164]
  ]}
];

/* ============================================================
   5. STATE
============================================================ */
const SOLID=new Set([1,2,3,4,5,7,8,9,10,11,13,14]);
const game={state:'title',paused:false,score:0,coins:0,lives:3,hi:+(localStorage.getItem('spx_hi')||0),
  levelIdx:0,time:400,timeAcc:0,frames:0,shake:0,tally:0,timer:0,demoT:0,deaths:0};
let level=null, ents=[], parts=[], bumps=[], cam={x:0,y:0}, flagY=0, clearT=0;
const player={x:48,y:160,w:11,h:14,vx:0,vy:0,dir:1,onGround:false,coyote:0,jbuf:0,power:0,star:0,inv:0,
  crouch:false,skid:false,anim:0,ride:null,dying:0,flagT:0,walkT:0,pose:'idle'};

function tileAt(tx,ty){ if(tx<0||tx>=level.w) return 2; if(ty<0||ty>=ROWS) return 0; return level.grid[ty][tx]; }
function solid(tx,ty){ return SOLID.has(tileAt(tx,ty)); }
function setTile(tx,ty,v){ if(tx>=0&&tx<level.w&&ty>=0&&ty<ROWS) level.grid[ty][tx]=v; }

function buildLevel(def){
  const g=[], items={};
  for(let y=0;y<ROWS;y++) g.push(new Array(def.w).fill(0));
  const set=(x,y,v)=>{ if(x>=0&&x<def.w&&y>=0&&y<ROWS) g[y][x]=v; };
  const es=[];
  for(const [a,b] of def.ground) for(let x=a;x<=b;x++){ set(x,13,1); set(x,14,1); }
  let flagX=-1, castleX=-1;
  for(const f of def.f){
    switch(f[0]){
      case 'b': for(let i=0;i<(f[3]||1);i++) set(f[1]+i,f[2],3); break;
      case 's': for(let i=0;i<(f[3]||1);i++) set(f[1]+i,f[2],2); break;
      case 'rock': for(let i=0;i<(f[3]||1);i++) set(f[1]+i,f[2],13); break;
      case 'ceil': for(let y=f[1];y<=f[2];y++) for(let x=0;x<def.w;x++) set(x,y,13); break;
      case 'q': set(f[1],f[2],4); items[f[2]*def.w+f[1]]=f[3]||'coin'; break;
      case 'c': for(let i=0;i<(f[3]||1);i++) set(f[1]+i,f[2],6); break;
      case 'plat': for(let i=0;i<(f[3]||1);i++) set(f[1]+i,f[2],11); break;
      case 'pipe':{ const h=f[2], yt=13-h; set(f[1],yt,7); set(f[1]+1,yt,8);
        for(let y=yt+1;y<13;y++){ set(f[1],y,9); set(f[1]+1,y,10); }
        if(f[3]==='piranha') es.push({t:'piranha',x:f[1]*16+2,y:yt*16,w:12,h:24,base:yt*16,ph:Math.random()*6,up:0});
        break; }
      case 'stair':{ const dir=f[3]; for(let i=0;i<f[2];i++){ const hh=dir>0?i+1:f[2]-i; for(let k=0;k<hh;k++) set(f[1]+i,12-k,14); } break; }
      case 'goomba': es.push(mkEnemy('goomba',f[1],f[2]===undefined?13:f[2])); break;
      case 'koopa': es.push(mkEnemy('koopa',f[1],f[2]===undefined?13:f[2])); break;
      case 'hopper': es.push(Object.assign(mkEnemy('koopa',f[1],f[2]===undefined?13:f[2]),{hop:true})); break;
      case 'mplat': es.push({t:'mplat',x:f[1]*16,y:f[2]*16,w:f[3]*16,h:8,axis:f[4],a:f[5]*16,b:f[6]*16,sp:f[7]||.7,dir:1,dx:0,dy:0}); break;
      case 'flag': flagX=f[1]; for(let y=3;y<13;y++) set(f[1],y,12); break;
      case 'castle': castleX=f[1]; break;
      case 'wall': for(let y=0;y<13;y++) for(let i=0;i<4;i++) set(f[1]+i,y,2); break;
    }
  }
  return {grid:g,items,w:def.w,theme:def.theme,id:def.id,time:def.time,flagX,castleX};
}
function mkEnemy(t,tx,ty){
  if(t==='goomba') return {t,x:tx*16+2,y:ty*16-13,w:12,h:13,vx:-.45,vy:0,dir:-1,anim:0,dead:0,flat:0,stomp:true};
  return {t,x:tx*16+2,y:ty*16-22,w:12,h:22,vx:-.4,vy:0,dir:-1,anim:0,dead:0,flat:0,stomp:true};
}

function loadLevel(i,keepScore=true){
  level=buildLevel(LEVELS[i]);
  ents=level? [] : [];
  for(const f of LEVELS[i].f){ /* enemies rebuilt via buildLevel */ }
  ents=lastEnts;
  respawnPlayer();
  game.time=level.time; game.timeAcc=0;
  cam.x=0; cam.y=0;
  setTrack(level.theme);
}
/* buildLevel returns level only; enemies captured separately */
let lastEnts=[];
function buildAll(i){ const def=LEVELS[i]; const g=buildLevel(def); lastEnts=collectEnts(def); return g; }
function collectEnts(def){
  const es=[];
  for(const f of def.f){
    if(f[0]==='goomba') es.push(mkEnemy('goomba',f[1],f[2]===undefined?13:f[2]));
    else if(f[0]==='koopa') es.push(mkEnemy('koopa',f[1],f[2]===undefined?13:f[2]));
    else if(f[0]==='hopper') es.push(Object.assign(mkEnemy('koopa',f[1],f[2]===undefined?13:f[2]),{hop:true}));
    else if(f[0]==='mplat') es.push({t:'mplat',x:f[1]*16,y:f[2]*16,w:f[3]*16,h:8,axis:f[4],a:f[5]*16,b:f[6]*16,sp:f[7]||.7,dir:1,dx:0,dy:0});
    else if(f[0]==='pipe'&&f[3]==='piranha') es.push({t:'piranha',x:f[1]*16+2,y:(13-f[2])*16,w:12,h:24,base:(13-f[2])*16,ph:Math.random()*6,up:0});
  }
  return es.map(e=>Object.assign({},e));
}
function startLevel(i){
  level=buildLevel(LEVELS[i]);
  lastEnts=collectEnts(LEVELS[i]);
  ents=lastEnts;
  parts=[]; bumps=[];
  game.time=level.time; game.timeAcc=0; game.tally=0; clearT=0; flagY=0;
  cam.x=0; cam.y=0;
  player.power=0; player.star=0; player.inv=0;
  sizePlayer(false);
  player.x=3*TILE; player.y=11*TILE; player.vx=0; player.vy=0; player.dir=1; player.dying=0; player.walkT=0;
  setTrack(level.theme);
}
function sizePlayer(grow){
  const oldH=player.h, oldY=player.y;
  player.h = player.power>0 ? (player.crouch?18:26) : 14;
  player.w = 11;
  player.y = oldY - (player.h-oldH);
  if(player.y<0) player.y=0;
}

/* ============================================================
   6. PHYSICS
============================================================ */
const GRAV=.55, MAXFALL=8, ACC=.115, RUN_ACC=.16, FRIC=.14, MAX_WALK=1.55, MAX_RUN=2.5, JUMP=6.35;
function collideX(e){
  e.hitWall=0;
  if(e.vx>0){
    const tx=Math.floor((e.x+e.w)/TILE), y0=Math.floor((e.y+1)/TILE), y1=Math.floor((e.y+e.h-1)/TILE);
    for(let ty=y0;ty<=y1;ty++) if(solid(tx,ty)){ e.x=tx*TILE-e.w-.01; e.vx=0; e.hitWall=1; return; }
  } else if(e.vx<0){
    const tx=Math.floor(e.x/TILE), y0=Math.floor((e.y+1)/TILE), y1=Math.floor((e.y+e.h-1)/TILE);
    for(let ty=y0;ty<=y1;ty++) if(solid(tx,ty)){ e.x=(tx+1)*TILE+.01; e.vx=0; e.hitWall=-1; return; }
  }
}
function collideY(e){
  e.onGround=false; e.bump=null;
  if(e.vy>0){
    const ty=Math.floor((e.y+e.h)/TILE), x0=Math.floor((e.x+1)/TILE), x1=Math.floor((e.x+e.w-2)/TILE);
    for(let tx=x0;tx<=x1;tx++) if(solid(tx,ty)){ e.y=ty*TILE-e.h-.01; e.vy=0; e.onGround=true; return; }
  } else if(e.vy<0){
    const ty=Math.floor(e.y/TILE), x0=Math.floor((e.x+1)/TILE), x1=Math.floor((e.x+e.w-2)/TILE);
    let best=null, bc=1e9;
    for(let tx=x0;tx<=x1;tx++) if(solid(tx,ty)){ const d=Math.abs((tx+.5)*TILE-(e.x+e.w/2)); if(d<bc){bc=d;best=tx;} }
    if(best!==null){ e.y=(ty+1)*TILE+.01; e.vy=0; e.bump={tx:best,ty}; }
  }
}
const aabb=(a,b)=>a.x<b.x+b.w&&a.x+a.w>b.x&&a.y<b.y+b.h&&a.y+a.h>b.y;

/* ============================================================
   7. GAMEPLAY ACTIONS
============================================================ */
function addScore(n){ game.score+=n; if(game.score>game.hi){ game.hi=game.score; localStorage.setItem('spx_hi',game.hi);} }
function addCoin(){ game.coins++; addScore(100); if(game.coins>=100){ game.coins-=100; game.lives++; sfx('1up'); } }
function popup(x,y,txt){ ents.push({t:'pop',x,y,txt,life:46}); }
function killOnTile(tx,ty){
  for(const e of ents){
    if(e.dead||e.t==='pop'||e.t==='mplat'||e.t==='piranha'||e.t==='item'||e.t==='fire'||e.t==='coinpop') continue;
    if(Math.abs((e.y+e.h)-ty*TILE)<3 && e.x+e.w>tx*TILE && e.x<(tx+1)*TILE){ flipKill(e,100); }
  }
}
function flipKill(e,pts){
  e.dead=1; e.vy=-4.2; e.vx=e.vx>0?.6:-.6; addScore(pts); popup(e.x,e.y,''+pts); sfx('kick');
}
function bumpTile(tx,ty){
  const t=tileAt(tx,ty);
  if(t===4){
    const item=(level.items[ty*level.w+tx]||'coin');
    setTile(tx,ty,5); bumps.push({tx,ty,t:14}); killOnTile(tx,ty);
    if(item==='coin'){ addCoin(); ents.push({t:'coinpop',x:tx*16+4,y:ty*16-16,vy:-4.4,life:34}); sfx('coin'); }
    else if(item==='life'){ spawnItem(tx,ty,'life'); sfx('appear'); }
    else if(item==='star'){ spawnItem(tx,ty,'star'); sfx('appear'); }
    else if(item==='flower'){ spawnItem(tx,ty,'flower'); sfx('appear'); }
    else { spawnItem(tx,ty,player.power>0?'flower':'mush'); sfx('appear'); }
  } else if(t===3){
    if(player.power>0){ setTile(tx,ty,0); bumps.push({tx,ty,t:8}); addScore(50); sfx('brick'); game.shake=4; killOnTile(tx,ty);
      for(let i=0;i<4;i++) parts.push({x:tx*16+8,y:ty*16+8,vx:(i%2?1:-1)*(1.2+Math.random()),vy:-3.4-(i>1?1.4:0),s:4,life:60,c:TH[level.theme].brickD});
    } else { bumps.push({tx,ty,t:12}); sfx('bump'); }
  } else sfx('bump');
}
function spawnItem(tx,ty,kind){
  ents.push({t:'item',kind,x:tx*16+.5,y:ty*16-15,w:14,h:15,vx:0,vy:0,rise:16,onG:false});
}
function hurt(){
  if(player.inv>0||player.star>0||game.state!=='play') return;
  if(player.power>0){ player.power=0; player.inv=110; sizePlayer(false); sfx('powerDown'); game.shake=5; }
  else die();
}
function die(){
  if(game.state!=='play') return;
  game.state='dying'; player.dying=0; player.vy=-6.2; player.vx=0; game.deaths++;
  sfx('die'); setTrack(null);
}
function onStart(){
  audio();
  if(game.state==='title'){ game.score=0; game.coins=0; game.lives=3; game.levelIdx=0; game.deaths=0; startLevel(0); game.state='ready'; game.timer=110; sfx('ui'); }
  else if(game.state==='gameover'){ game.state='title'; sfx('ui'); }
  else if(game.state==='levelclear'){
    game.levelIdx++;
    if(game.levelIdx>=LEVELS.length){ game.state='win'; setTrack(null); sfx('clear'); }
    else { startLevel(game.levelIdx); game.state='ready'; game.timer=110; sfx('ui'); }
  }
  else if(game.state==='win'){ game.state='title'; }
}
function togglePause(){ if(game.state==='play'||game.state==='ready'){ game.paused=!game.paused; sfx('pause'); } }
function toggleMute(){ muted=!muted; $('btnMute').textContent='Sound: '+(muted?'Off':'On'); if(!muted) audio(); }
$('btnStart').addEventListener('click',()=>{audio();$('btnStart').blur();onStart();});
$('btnMute').addEventListener('click',()=>{toggleMute();$('btnMute').blur();});
$('btnRestart').addEventListener('click',()=>{audio();$('btnRestart').blur();game.score=0;game.coins=0;game.lives=3;game.levelIdx=0;startLevel(0);game.state='ready';game.timer=110;});

/* ============================================================
   8. UPDATE
============================================================ */
function update(){
  game.frames++;
  if(game.paused) return;
  if(game.shake>0) game.shake*=.86;
  if(game.state==='title'){ updateTitle(); return; }
  if(game.state==='ready'){ game.timer--; if(game.timer<=0) game.state='play'; return; }
  if(game.state==='play'){ updatePlay(); return; }
  if(game.state==='dying'){ updateDying(); return; }
  if(game.state==='flag'||game.state==='walkoff'){ updateFlag(); return; }
  if(game.state==='clear'){ tally(); return; }
}
/* ---- title demo ---- */
function updateTitle(){
  game.demoT++;
  if(!level) { level=buildLevel(LEVELS[0]); lastEnts=collectEnts(LEVELS[0]); ents=lastEnts; }
  cam.x+=.55; if(cam.x>(level.w-16)*TILE) cam.x=0;
  for(const e of ents) if(e.t==='goomba'||e.t==='koopa'){ e.x+=e.vx; e.anim++; if(e.x<0||e.x>level.w*TILE) e.x=cam.x+VW+16; }
}
/* ---- main play ---- */
function updatePlay(){
  /* timer */
  game.timeAcc++;
  const hurry=game.time<=100;
  if(game.timeAcc>=(hurry?16:24)){ game.timeAcc=0; game.time--; if(game.time<=0){ game.time=0; die(); return; } }
  if(game.time===100) sfx('bump');

  updateMovers();
  updatePlayer();
  for(const e of ents){
    if(e.t==='goomba'||e.t==='koopa') updateWalker(e);
    else if(e.t==='piranha') updatePiranha(e);
    else if(e.t==='item') updateItem(e);
    else if(e.t==='fire') updateFire(e);
    else if(e.t==='coinpop'){ e.y+=e.vy; e.vy+=.35; e.life--; }
    else if(e.t==='pop'){ e.y-=.55; e.life--; }
  }
  for(const p of parts){ p.x+=p.vx; p.y+=p.vy; p.vy+=.4; p.life--; }
  for(const b of bumps) b.t--;
  ents=ents.filter(e=>!(e.dead&&(e.y>VH+cam.y+40||e.y<-200))&&!(e.life!==undefined&&e.life<=0)&&!(e.t==='goomba'&&e.flat!==undefined&&e.flat<=0&&e.dead===2));
  parts=parts.filter(p=>p.life>0);
  bumps=bumps.filter(b=>b.t>0);
  collisions();
  /* camera */
  const tgt=Math.max(0,Math.min(player.x+player.w/2-108, level.w*TILE-VW));
  cam.x=Math.max(cam.x,tgt);
  const ty=Math.max(0,Math.min(player.y+player.h/2-110, ROWS*TILE-VH));
  cam.y+=(ty-cam.y)*.12;
  if(player.x<cam.x+1){ player.x=cam.x+1; if(player.vx<0) player.vx=0; }
  if(player.y>ROWS*TILE+24) die();
  /* flag */
  if(level.flagX>=0 && player.x+player.w>=level.flagX*TILE+6){ startFlag(); }
  if(keys.fire) throwFire();
}
function updateMovers(){
  for(const e of ents){ if(e.t!=='mplat') continue;
    const px=e.x, py=e.y;
    if(e.axis==='x'){ e.x+=e.sp*e.dir; if(e.x<e.a){e.x=e.a;e.dir=1;} if(e.x>e.b){e.x=e.b;e.dir=-1;} }
    else { e.y+=e.sp*e.dir; if(e.y<e.a){e.y=e.a;e.dir=1;} if(e.y>e.b){e.y=e.b;e.dir=-1;} }
    e.dx=e.x-px; e.dy=e.y-py;
  }
}
function updatePlayer(){
  const p=player;
  if(p.inv>0)p.inv--; if(p.star>0)p.star--;
  if(p.jbuf>0)p.jbuf--; if(p.coyote>0)p.coyote--;
  if(jumpPressed){ p.jbuf=8; jumpPressed=false; }
  let ax=0; if(keys.left)ax-=1; if(keys.right)ax+=1;
  p.crouch = p.power>0 && keys.down && p.onGround && Math.abs(p.vx)<.3;
  const oldH=p.h; if(p.crouch&&p.h!==18) sizePlayer(false);
  if(!p.crouch&&p.h!==(p.power>0?26:14)) sizePlayer(false);

  const maxSp = keys.run?MAX_RUN:MAX_WALK;
  if(ax!==0 && !p.crouch){
    if(p.onGround && Math.sign(p.vx)!==0 && Math.sign(p.vx)!==Math.sign(ax)){ p.skid=true; p.vx+=ax*FRIC*2.4; }
    else { p.skid=false; p.vx+=ax*(keys.run?RUN_ACC:ACC); }
    p.dir=ax;
    if(p.vx>maxSp)p.vx=maxSp; if(p.vx<-maxSp)p.vx=-maxSp;
  } else {
    p.skid=false;
    if(p.onGround){ if(Math.abs(p.vx)<FRIC) p.vx=0; else p.vx-=Math.sign(p.vx)*FRIC; }
  }
  if(p.onGround) p.coyote=6;
  if(p.jbuf>0&&p.coyote>0){
    p.vy=-(JUMP+Math.abs(p.vx)*.42); p.onGround=false; p.coyote=0; p.jbuf=0; p.ride=null;
    sfx(p.power>0?'jumpBig':'jump');
  }
  const g=(keys.jump&&p.vy<0)?GRAV*.52:GRAV;
  p.vy+=g; if(p.vy>MAXFALL)p.vy=MAXFALL;
  if(p.ride){ p.x+=p.ride.dx; p.y+=p.ride.dy; }
  p.ride=null;
  p.x+=p.vx; collideX(p);
  p.y+=p.vy; collideY(p);
  if(p.bump) bumpTile(p.bump.tx,p.bump.ty);
  /* moving platforms */
  for(const e of ents){ if(e.t!=='mplat') continue;
    if(p.x+p.w>e.x+2&&p.x<e.x+e.w-2&&p.y+p.h>=e.y-1&&p.y+p.h<=e.y+e.h+8&&p.vy>=0){
      p.y=e.y-p.h; p.vy=0; p.onGround=true; p.ride=e;
    }
  }
  /* coins */
  const x0=Math.floor(p.x/TILE),x1=Math.floor((p.x+p.w-1)/TILE),y0=Math.floor(p.y/TILE),y1=Math.floor((p.y+p.h-1)/TILE);
  for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++) if(tileAt(x,y)===6){ setTile(x,y,0); addCoin(); sfx('coin'); }
  p.anim += Math.abs(p.vx)*.28;
  /* pose */
  if(!p.onGround) p.pose='jump';
  else if(p.crouch) p.pose='crouch';
  else if(p.skid) p.pose='skid';
  else if(Math.abs(p.vx)>.15) p.pose='walk'+(1+(Math.floor(p.anim)%3));
  else p.pose='idle';
}
function updateWalker(e){
  if(e.dead){ e.vy+=GRAV; e.x+=e.vx; e.y+=e.vy; return; }
  if(e.flat!==undefined&&e.flat>0){ e.flat--; return; }
  if(e.t==='shell'){
    e.vy=Math.min(e.vy+GRAV,MAXFALL); e.y+=e.vy; collideY(e);
    if(e.vx!==0){ e.x+=e.vx; collideX(e); if(e.hitWall){ e.vx=-e.vx; e.x+=e.vx; } }
    if(e.wake!==undefined&&e.vx===0){ e.wake--; if(e.wake<=0){ e.t='koopa'; e.h=22; e.y-=10; e.vx=-.4; e.dir=-1; } }
    if(e.vx!==0) for(const o of ents){ if(o===e||o.dead) continue; if(o.t==='goomba'||o.t==='koopa'||o.t==='shell'){
        if(aabb(e,o)){ o.chain=(o.chain||0)+1; flipKill(o,Math.min(8,o.chain)*100); if(o.chain===8){game.lives++;sfx('1up');} noise({d:.1,v:.25,f:800}); }
      }}
    return;
  }
  if(e.hop){ if(e.onGround){ e.vy=-3.1; } }
  e.vy=Math.min(e.vy+GRAV,MAXFALL); e.y+=e.vy; collideY(e);
  e.x+=e.vx; collideX(e);
  if(e.hitWall){ e.vx=-e.vx; e.dir*=-1; e.x+=e.vx; }
  if(e.onGround && e.t==='koopa'){
    const ahead=Math.floor((e.x+(e.vx>0?e.w+1:-1))/TILE), fy=Math.floor((e.y+e.h+2)/TILE);
    if(!solid(ahead,fy)){ e.vx=-e.vx; e.dir*=-1; }
  }
  e.anim++;
}
function updatePiranha(e){
  e.ph+=.028;
  const v=(Math.sin(e.ph)+1)/2;
  e.up=v;
  e.y=e.base+ (1-v)*22 - 22;
  e.h=24;
  const near=Math.abs((player.x+player.w/2)-(e.x+6))<26;
  if(near&&v>.35){ e.ph=Math.PI*1.05; }
}
function updateItem(e){
  if(e.rise>0){ e.rise-=.5; e.y-=.5; if(e.rise<=0){ e.rise=0; if(e.kind==='mush'||e.kind==='life') e.vx=.75; } return; }
  if(e.kind==='flower') return;
  e.vy=Math.min(e.vy+GRAV,MAXFALL); e.y+=e.vy; collideY(e);
  if(e.onGround&&e.kind==='star'&&e.vy===0) e.vy=-4.2;
  e.x+=e.vx; collideX(e); if(e.hitWall){ e.x+=e.vx; }
}
function throwFire(){
  if(game.state!=='play'||player.power<2) return;
  if(ents.filter(f=>f.t==='fire').length>=2) return;
  if(player.cool>0) return;
  player.cool=14;
  ents.push({t:'fire',x:player.x+(player.dir>0?player.w:-4),y:player.y+8,w:7,h:7,vx:player.dir*4.2,vy:1,life:180,sp:0});
  sfx('fire');
}
function updateFire(e){
  e.life--; e.sp++;
  e.vy=Math.min(e.vy+.32,6); e.y+=e.vy;
  const ty=Math.floor((e.y+e.h)/TILE);
  if(e.vy>0&&solid(Math.floor((e.x+e.w/2)/TILE),ty)){ e.y=ty*TILE-e.h; e.vy=-3.4; }
  e.x+=e.vx;
  if(solid(Math.floor((e.x+(e.vx>0?e.w:0))/TILE),Math.floor((e.y+e.h/2)/TILE))||e.hitWall){ boom(e); return; }
  if(e.y>ROWS*TILE||e.life<=0) boom(e);
}
function boom(e){ e.life=0; for(let i=0;i<6;i++) parts.push({x:e.x,y:e.y,vx:(Math.random()-.5)*2.4,vy:-Math.random()*2.4,life:18,s:2,c:Math.random()<.5?'#ffcf3f':'#ff6a3d'}); }

function collisions(){
  const p=player;
  if(p.inv>0&&p.star<=0){}
  for(const e of ents){
    if(e.dead||e.t==='pop'||e.t==='coinpop'||e.t==='mplat'||e.t==='fire') continue;
    if(e.t==='goomba'&&e.flat>0) continue;
    if(!aabb(p,e)) continue;
    if(e.t==='item'){
      if(e.kind==='mush'){ if(p.power===0){p.power=1;sizePlayer(true);} addScore(1000); sfx('power'); }
      else if(e.kind==='life'){ game.lives++; sfx('1up'); }
      else if(e.kind==='flower'){ if(p.power<2){p.power=2;sizePlayer(true);} addScore(1000); sfx('power'); }
      else if(e.kind==='star'){ p.star=620; sfx('power'); }
      e.life=0; continue;
    }
    if(e.t==='fire'){ continue; }
    if(p.star>0){ if(e.t==='piranha'){ e.life=0; addScore(200);} else flipKill(e,200); continue; }
    if(e.t==='piranha'){ hurt(); continue; }
    const stomping = p.vy>0 && (p.y+p.h-e.y) < (e.h*0.72)+4;
    if(e.t==='shell'){
      if(stomping){
        p.vy=keys.jump?-6.4:-4.6; p.y=e.y-p.h; sfx('stomp');
        if(e.vx!==0){ e.vx=0; e.wake=320; addScore(400); popup(e.x,e.y,'400'); }
        e.inv=0; continue;
      }
      if(e.vx===0){
        const fromLeft=p.x+p.w/2<e.x+e.w/2;
        e.vx=fromLeft?3.7:-3.7; e.dir=fromLeft?1:-1; e.wake=undefined;
        p.inv=Math.max(p.inv,6); sfx('kick'); game.shake=3;
        addScore(400); popup(e.x,e.y,'400');
      } else hurt();
      continue;
    }
    if(stomping){
      p.vy=keys.jump?-6.6:-4.7; p.y=e.y-p.h;
      if(e.t==='koopa'){ e.t='shell'; e.h=12; e.y+=10; e.vx=0; e.wake=330; addScore(400); popup(e.x,e.y,'400'); }
      else { e.dead=2; e.flat=22; addScore(100); popup(e.x,e.y,'100'); }
      sfx('stomp'); game.shake=2;
    } else hurt();
  }
  for(const e of ents){
    if(e.t!=='fire'||e.life<=0) continue;
    for(const o of ents){
      if(o===e||o.dead) continue;
      if(o.t==='goomba'||o.t==='koopa'||o.t==='shell'){ if(aabb(e,o)){ flipKill(o,200); e.life=0; break; } }
      else if(o.t==='piranha'&&aabb(e,o)){ o.life=0; addScore(200); popup(o.x,o.y,'200'); e.life=0; break; }
    }
  }
  ents=ents.filter(e=>!(e.life!==undefined&&e.life<=0)||e.t==='goomba'||e.t==='koopa'||e.t==='shell');
}
function updateDying(){
  const p=player; p.dying++;
  if(p.dying>16){ p.vy+=GRAV*.7; p.y+=p.vy; }
  if(p.dying>110){
    game.lives--;
    if(game.lives<=0){ game.state='gameover'; setTrack(null); }
    else { startLevel(game.levelIdx); game.state='ready'; game.timer=100; }
  }
}
function startFlag(){
  game.state='flag'; player.vx=0; player.vy=0; player.pose='idle';
  player.x=level.flagX*TILE+6-player.w+4;
  flagY=player.y;
  const poleTop=3*TILE, poleBot=13*TILE;
  const h=1-Math.max(0,Math.min(1,(player.y-poleTop)/(poleBot-poleTop)));
  const pts=[400,800,1200,2000,5000][Math.min(4,Math.floor(h*5))];
  addScore(pts); popup(player.x,player.y,''+pts);
  clearT=0; sfx('flag');
}
function updateFlag(){
  const p=player; clearT++;
  if(game.state==='flag'){
    flagY=Math.min(13*TILE-p.h,flagY+1.7); p.y=flagY;
    if(flagY>=13*TILE-p.h-1){ if(clearT>26){ game.state='walkoff'; p.walkT=0; p.dir=1; } }
  } else {
    p.walkT++; p.vx=1.3; p.vy=Math.min(p.vy+GRAV,MAXFALL); p.y+=p.vy; collideY(p); p.x+=p.vx; collideX(p); p.pose='walk'+(1+(Math.floor(p.walkT*.3)%3));
    if(level.castleX>=0 && p.x>level.castleX*TILE+24){ game.state='clear'; game.tally=game.time; game.time=0; clearT=0; sfx('clear'); setTrack(null); }
    else if(p.walkT>200){ game.state='clear'; game.tally=game.time; game.time=0; clearT=0; sfx('clear'); }
  }
}
function tally(){
  clearT++;
  if(game.tally>0){ const d=Math.min(game.tally,3); game.tally-=d; game.score+=d*50; if(game.score>game.hi){game.hi=game.score;localStorage.setItem('spx_hi',game.hi);} if(game.tally%4===0) sfx('coin'); }
}

/* ============================================================
   9. RENDER
============================================================ */
function txt(s,x,y,size=8,color='#fff',align='left',shadow=true){
  ctx.font=size+'px "Press Start 2P", monospace'; ctx.textBaseline='top'; ctx.textAlign=align;
  if(shadow){ ctx.fillStyle='rgba(0,0,0,.65)'; ctx.fillText(s,x+1,y+1); }
  ctx.fillStyle=color; ctx.fillText(s,x,y);
}
function R(x,y,w,h,c){ ctx.fillStyle=c; ctx.fillRect(Math.round(x),Math.round(y),Math.round(w),Math.round(h)); }
function rnd(i){ const s=Math.sin(i*127.1)*43758.5453; return s-Math.floor(s); }

function drawBG(){
  const th=TH[level.theme];
  const g=ctx.createLinearGradient(0,0,0,VH); g.addColorStop(0,th.skyA); g.addColorStop(1,th.skyB);
  ctx.fillStyle=g; ctx.fillRect(0,0,VW,VH);
  const t=game.frames, cx=cam.x;
  if(level.theme==='overworld'){
    ctx.fillStyle='#fff3b0'; ctx.beginPath(); ctx.arc(214-cx*.02,34,15,0,7); ctx.fill();
    for(let i=-1;i<4;i++){ const x=i*150-((cx*.35)%150); drawHill(x,176,26,th); }
    for(let i=-1;i<5;i++){ const x=i*110-((cx*.55)%110); drawBush(x,176,th); }
    for(let i=-1;i<4;i++){ const x=i*130-((cx*.18+t*.05)%130); drawCloud(x,26+((i*37)%40),th); }
  } else if(level.theme==='underground'){
    ctx.fillStyle='#02040c'; ctx.fillRect(0,0,VW,VH);
    for(let i=0;i<40;i++){ const x=(i*53-cx*.25)%(VW+60)-30, y=(i*29)%VH; ctx.fillStyle='rgba(60,140,160,.06)'; ctx.fillRect(x,y,16,16); }
  } else {
    for(let i=0;i<70;i++){ const x=(i*97-cx*.08)%VW, y=(i*53)%120; const tw=.4+.6*Math.abs(Math.sin(t*.03+i));
      ctx.fillStyle='rgba(255,255,255,'+(.25*tw)+')'; ctx.fillRect((x+VW)%VW,y,1,1); }
    ctx.fillStyle='#ffeccd'; ctx.beginPath(); ctx.arc(58-cx*.01,42,17,0,7); ctx.fill();
    ctx.fillStyle='rgba(255,180,120,.25)'; ctx.beginPath(); ctx.arc(58-cx*.01,42,26,0,7); ctx.fill();
    for(let i=-1;i<4;i++){ const x=i*120-((cx*.3)%120); ctx.fillStyle=th.hillD;
      ctx.beginPath(); ctx.moveTo(x,176); ctx.lineTo(x+22,110); ctx.lineTo(x+34,124); ctx.lineTo(x+46,96); ctx.lineTo(x+62,176); ctx.closePath(); ctx.fill(); }
  }
}
function drawHill(x,y,h,th){ ctx.fillStyle=th.hill; ctx.beginPath(); ctx.arc(x+40,y+8,40,Math.PI,0); ctx.fill(); ctx.fillRect(x,y+7,80,10);
  ctx.fillStyle=th.hillD; ctx.fillRect(x+30,y-16,4,4); ctx.fillRect(x+46,y-8,4,4); }
function drawBush(x,y,th){ ctx.fillStyle=th.hill; ctx.fillRect(x+6,y-8,20,9); ctx.fillRect(x,y-4,32,5); ctx.fillStyle=th.hillD; ctx.fillRect(x+12,y-6,3,3); }
function drawCloud(x,y,th){ ctx.fillStyle=th.cloud; ctx.fillRect(x+6,y,26,8); ctx.fillRect(x,y+4,40,8); ctx.fillRect(x+12,y-6,14,8); ctx.fillStyle=th.cloudS; ctx.fillRect(x+2,y+10,34,3); }

function drawTiles(){
  const th=TH[level.theme];
  const x0=Math.floor(cam.x/TILE), x1=x0+Math.ceil(VW/TILE)+1;
  const y0=Math.floor(cam.y/TILE), y1=y0+Math.ceil(VH/TILE)+1;
  for(let y=Math.max(0,y0);y<=Math.min(ROWS-1,y1);y++){
    for(let x=Math.max(0,x0);x<=x1;x++){
      const id=level.grid[y][x]; if(!id) continue;
      let px=x*TILE, py=y*TILE;
      for(const b of bumps) if(b.tx===x&&b.ty===y){ py-=Math.round(Math.sin((14-b.t)/14*Math.PI)*4); }
      drawTile(px,py,id,th,x,y);
    }
  }
}
function drawTile(x,y,id,th,tx,ty){
  switch(id){
    case 1:{
      R(x,y,16,16,th.dirt);
      R(x,y,16,1,th.dirtD); R(x,y,1,16,th.dirtD);
      if(!SOLID.has(tileAt(tx,ty-1))){ R(x,y,16,4,th.grass); R(x,y+4,16,1,th.grassD);
        R(x+2,y-1,2,1,th.grass); R(x+9,y-1,3,1,th.grass); }
      const s=(tx*7+ty*13)%5;
      R(x+3+s,y+7,3,2,th.dirtL); R(x+11-s,y+11,3,2,th.dirtD);
      break; }
    case 2: R(x,y,16,16,th.stone); R(x,y,16,2,th.stoneL); R(x,y+14,16,2,th.stoneD); R(x,y,2,16,th.stoneL); R(x+14,y,2,16,th.stoneD);
      R(x+4,y+6,3,3,th.stoneD); R(x+10,y+9,3,3,th.stoneD); break;
    case 3:{
      R(x,y,16,16,th.brick); R(x,y,16,1,th.brickL); R(x,y+15,16,1,th.brickD);
      for(let r=0;r<4;r++){ const off=(r%2)*8; R(x-off,y+4+r*4,17,1,th.brickD); }
      R(x+7,y+1,1,3,th.brickD); R(x+15,y+5,1,3,th.brickD); R(x+7,y+9,1,3,th.brickD); R(x+15,y+13,1,3,th.brickD);
      break; }
    case 4:{
      const f=Math.floor(game.frames/9)%4, cols=['#ffe07a','#ffcf3f','#f0a81f','#c98a15'];
      R(x,y,16,16,cols[f]); R(x,y,16,2,'#fff2b8'); R(x,y+14,16,2,'#8f5f0a'); R(x,y,2,16,'#fff2b8'); R(x+14,y,2,16,'#8f5f0a');
      R(x+2,y+2,12,12,cols[Math.min(3,f+1)]);
      txt('?',x+4,y+4,8,'#6b3f00','left',false);
      R(x+2,y+2,2,2,'#fff8d0'); R(x+12,y+12,2,2,'#8f5f0a');
      break; }
    case 5: R(x,y,16,16,th.used); R(x,y,16,2,'#c9c9d6'); R(x,y+14,16,2,th.usedD); R(x+3,y+3,2,2,th.usedD); R(x+11,y+3,2,2,th.usedD); R(x+3,y+11,2,2,th.usedD); R(x+11,y+11,2,2,th.usedD); break;
    case 6:{
      const w=[6,4,2,4][Math.floor(game.frames/7)%4];
      R(x+8-w/2,y+2,w,12,th.coin); R(x+8-w/2,y+2,1,12,th.coinD); R(x+8+w/2-1,y+2,1,12,'#fff6c0');
      R(x+5,y+3,6,1,th.coinD); R(x+5,y+12,6,1,th.coinD); break; }
    case 7: case 8:{
      const L=id===7||id===10;
      R(x,y,16,16,th.pipe);
      if(id===7||id===8){ R(x,y,16,6,th.pipe); R(x,y,16,2,th.pipeL); R(x,y+6,16,1,th.pipeD); }
      R(x+(L?2:12),y,2,16,th.pipeL); R(x+(L?0:15),y,1,16,th.pipeD);
      if(id===7){ R(x,y,2,6,th.pipeD); R(x+14,y,2,6,th.pipeL); }
      if(id===8){ R(x,y,2,6,th.pipeL); R(x+14,y,2,6,th.pipeD); }
      break; }
    case 9: case 10:{
      const L=id===9; R(x,y,16,16,th.pipe);
      R(x+(L?2:12),y,2,16,th.pipeL); R(x+(L?0:15),y,1,16,th.pipeD); break; }
    case 11: R(x,y,16,16,th.wood); R(x,y,16,2,th.woodL); R(x,y+13,16,3,th.woodD); R(x+4,y+4,8,2,th.woodD); R(x+14,y,2,16,th.woodD); break;
    case 12: R(x+7,y,2,16,th.pole); R(x+6,y,1,16,'#8a94ad'); break;
    case 13: R(x,y,16,16,th.rock); R(x,y,16,2,th.rockD); R(x+2,y+6,4,3,th.rockD); R(x+9,y+11,5,3,th.rockD); R(x,y,1,16,th.rockD); break;
    case 14: R(x,y,16,16,th.stone); R(x,y,16,2,th.stoneL); R(x,y+14,16,2,th.stoneD); R(x+3,y+5,4,4,th.stoneD); R(x+11,y+9,2,3,th.stoneD); break;
  }
}
function drawCastle(){
  if(!level||level.castleX<0) return;
  const th=TH[level.theme], x=level.castleX*TILE, y=13*TILE;
  const c1='#c8543c', c2='#8f3524', c3='#f0a08c';
  R(x,y-64,80,64,c1); R(x,y-64,80,3,c3);
  for(let i=0;i<5;i++){ R(x+i*16,y-72,10,8,c1); R(x+i*16,y-72,10,2,c3); }
  R(x+24,y-96,32,34,c1); R(x+24,y-96,32,3,c3);
  for(let i=0;i<3;i++){ R(x+24+i*12,y-104,8,8,c1); }
  R(x+32,y-16,16,16,'#1a1020'); R(x+32,y-24,16,8,'#1a1020');
  R(x+8,y-48,10,10,'#1a1020'); R(x+62,y-48,10,10,'#1a1020');
  R(x+36,y-140,2,40,th.pole);
  const fw=Math.sin(game.frames*.08)*2;
  R(x+38,y-140,14,9,'#ff4d54'); R(x+38,y-131,10+fw,3,'#ff4d54');
}
/* --- characters --- */
function drawPlayer(){
  const p=player, big=p.power>0;
  if(p.inv>0&&Math.floor(game.frames/3)%2&&p.star<=0&&game.state==='play') return;
  let cap='#e03a3a', skin='#f4b98a', hair='#5a2d0c', shirt='#e03a3a', overall='#2f5fd0', shoe='#6b3a12', btn='#ffd76e';
  if(p.power===2){ cap='#f5f5f5'; shirt='#f5f5f5'; overall='#e03a3a'; shoe='#8a4a1a'; }
  if(p.star>0){ const k=Math.floor(game.frames/3)%4;
    cap=['#fff','#ffd76e','#ff6a6a','#7ce38b'][k]; shirt=cap; overall=['#2f5fd0','#fff','#ffd76e','#ff6a6a'][k]; }
  const X=Math.round(p.x), Y=Math.round(p.y);
  ctx.save();
  if(p.dir<0){ ctx.translate(X*2+p.w,0); ctx.scale(-1,1); }
  const r=(dx,dy,w,h,c)=>R(X+dx,Y+dy,w,h,c);
  if(game.state==='dying'){ cap='#f5f5f5'; shirt='#2f5fd0'; overall='#2f5fd0'; }
  if(!big){
    r(2,0,6,2,cap); r(1,2,9,2,cap); r(8,1,3,1,cap);
    r(2,4,6,3,skin); r(1,4,1,3,hair); r(7,5,1,2,skin);
    r(6,4,1,2,'#20140c'); r(2,6,6,1,hair);
    r(1,7,9,4,shirt); r(2,8,7,3,overall); r(3,7,1,1,btn); r(7,7,1,1,btn);
    r(0,7,1,3,shirt); r(10,8,1,3,skin);
    if(p.pose==='jump'){ r(1,11,4,2,overall); r(6,11,4,2,overall); r(0,12,4,2,shoe); r(7,11,4,1,shoe); }
    else if(p.pose==='skid'){ r(1,11,4,2,overall); r(6,11,4,2,overall); r(0,12,5,2,shoe); r(6,13,5,1,shoe); }
    else if(p.pose==='crouch'){ r(1,10,4,3,overall); r(6,10,4,3,overall); r(0,12,4,2,shoe); r(7,12,4,2,shoe); }
    else if(p.pose&&p.pose.indexOf('walk')===0){
      const f=p.pose.slice(-1);
      if(f==='1'){ r(2,11,3,3,overall); r(6,11,3,3,overall); r(1,13,4,1,shoe); r(6,13,4,1,shoe); }
      else if(f==='2'){ r(1,11,4,3,overall); r(7,11,3,3,overall); r(0,13,5,1,shoe); r(7,13,4,1,shoe); }
      else { r(2,11,4,2,overall); r(6,11,4,2,overall); r(2,13,4,1,shoe); r(6,13,4,1,shoe); }
    } else { r(2,11,3,3,overall); r(6,11,3,3,overall); r(1,13,4,1,shoe); r(6,13,4,1,shoe); }
  } else {
    r(2,0,7,3,cap); r(1,3,9,2,cap); r(9,2,2,2,cap);
    r(2,5,7,5,skin); r(1,5,1,4,hair); r(8,6,1,3,skin);
    r(6,6,1,2,'#20140c'); r(2,9,7,1,hair); r(8,8,2,2,hair);
    r(1,10,9,7,shirt); r(2,12,7,6,overall); r(3,10,1,2,btn); r(7,10,1,2,btn);
    r(0,11,1,5,shirt); r(10,11,1,5,shirt); r(0,16,2,2,skin); r(10,16,2,2,skin);
    if(p.pose==='jump'){ r(1,18,4,4,overall); r(6,18,4,3,overall); r(0,21,5,3,shoe); r(7,20,4,2,shoe); }
    else if(p.pose==='crouch'){ r(1,17,4,5,overall); r(6,17,4,5,overall); r(0,21,5,3,shoe); r(6,21,5,3,shoe); }
    else if(p.pose&&p.pose.indexOf('walk')===0){
      const f=p.pose.slice(-1);
      if(f==='1'){ r(2,18,3,5,overall); r(6,18,3,5,overall); r(1,24,4,2,shoe); r(6,24,4,2,shoe); }
      else if(f==='2'){ r(1,18,4,5,overall); r(7,18,3,4,overall); r(0,24,5,2,shoe); r(7,23,4,2,shoe); }
      else { r(2,18,4,4,overall); r(6,18,4,4,overall); r(2,23,4,2,shoe); r(6,23,4,2,shoe); }
    } else { r(2,18,3,5,overall); r(6,18,3,5,overall); r(1,24,4,2,shoe); r(6,24,4,2,shoe); }
  }
  ctx.restore();
}
function drawEnemy(e){
  const X=Math.round(e.x), Y=Math.round(e.y);
  if(e.t==='goomba'){
    if(e.dead===2){ // squashed
      R(X,Y+9,12,4,'#a3541f'); R(X+1,Y+11,10,2,'#c9702e'); return;
    }
    const flip=e.dead===1;
    ctx.save(); if(flip){ ctx.translate(X*2+12,0); ctx.scale(-1,1); }
    const r=(dx,dy,w,h,c)=>R(X+dx,Y+dy,w,h,c);
    r(2,0,8,3,'#a3541f'); r(1,2,10,5,'#c9702e'); r(0,4,12,3,'#c9702e');
    r(2,4,3,3,'#fff'); r(7,4,3,3,'#fff');
    const eo=(Math.floor(e.anim/12)%2)?0:1;
    r(3+eo,5,1,2,'#111'); r(9-eo,5,1,2,'#111');
    r(3,8,6,1,'#3a2a1a');
    const f=(Math.floor(e.anim/10)%2)?1:-1;
    r(1,11,4,2,'#3a2a1a'); r(7,11,4,2,'#3a2a1a');
    if(f>0){ r(0,11,2,2,'#3a2a1a'); } else { r(10,11,2,2,'#3a2a1a'); }
    ctx.restore(); return;
  }
  if(e.t==='koopa'){
    ctx.save(); if(e.dir<0){ ctx.translate(X*2+12,0); ctx.scale(-1,1); }
    const r=(dx,dy,w,h,c)=>R(X+dx,Y+dy,w,h,c);
    r(8,0,4,5,'#59c13f'); r(11,1,1,2,'#111'); r(10,3,3,1,'#e8d9a8');
    r(1,5,11,10,'#2f8f2f'); r(2,6,9,8,'#e8d9a8'); r(4,6,2,2,'#2f8f2f'); r(8,9,2,2,'#2f8f2f'); r(2,5,11,1,'#7ce38b');
    const f=(Math.floor(e.anim/12)%2)?1:-1;
    r(2,15,4,5,'#f0b088'); r(8,15,4,5,'#f0b088');
    if(f>0) r(1,19,5,1,'#c98a5a'); else r(8,19,5,1,'#c98a5a');
    ctx.restore(); return;
  }
  if(e.t==='shell'){
    const r=(dx,dy,w,h,c)=>R(X+dx,Y+dy,w,h,c);
    r(0,0,12,12,'#2f8f2f'); r(1,1,10,9,'#e8d9a8'); r(3,1,2,2,'#2f8f2f'); r(7,5,2,2,'#2f8f2f'); r(0,0,12,1,'#7ce38b');
    if(e.vx!==0){ const s=Math.floor(game.frames/3)%2; r(s?0:11,4,1,4,'#fff'); }
    return;
  }
  if(e.t==='piranha'){
    const vis=Math.max(0,e.up);
    const top=e.base+22-22;
    const y=Math.round(e.base+22-24*vis- (0));
    const r=(dx,dy,w,h,c)=>R(X+dx,Math.round(e.base+22)-dy,w,h,c);
    const H=Math.round(24*vis);
    r(4,H,4,-0,''); // noop guard
    // stem
    R(X+5,Math.round(e.base+22-H),3,H,'#2f9e46');
    R(X+4,Math.round(e.base+22-H),1,H,'#7ce38b');
    if(vis>0.15){
      const hy=Math.round(e.base+22-H);
      R(X,hy-10,12,10,'#e03a3a'); R(X+1,hy-11,10,3,'#ff6a6a');
      R(X,hy-3,12,2,'#fff'); R(X+3,hy-3,1,2,'#e03a3a'); R(X+7,hy-3,1,2,'#e03a3a');
      R(X+2,hy-8,2,2,'#fff');
    }
    return;
  }
  if(e.t==='item'){
    const X2=Math.round(e.x), Y2=Math.round(e.y);
    if(e.kind==='mush'||e.kind==='life'){
      const cap=e.kind==='life'?'#3fd6c4':'#e03a3a';
      R(X2+1,Y2,12,8,cap); R(X2,Y2+3,14,5,cap);
      R(X2+2,Y2+2,3,3,'#fff'); R(X2+9,Y2+2,3,3,'#fff');
      R(X2+3,Y2+8,8,7,'#f0dcb8'); R(X2+4,Y2+10,2,2,'#3a2a1a'); R(X2+9,Y2+10,2,2,'#3a2a1a');
    } else if(e.kind==='flower'){
      R(X2+2,Y2,10,10,'#ff8a3d'); R(X2+4,Y2+2,6,6,'#ffe066'); R(X2+6,Y2+4,2,2,'#e03a3a');
      R(X2+5,Y2+10,4,5,'#2f9e46'); R(X2+2,Y2+12,3,2,'#2f9e46');
    } else if(e.kind==='star'){
      const c=['#ffe066','#fff','#ffd76e'][Math.floor(game.frames/6)%3];
      R(X2+5,Y2,4,14,c); R(X2,Y2+4,14,5,c); R(X2+2,Y2+2,10,9,c);
      R(X2+5,Y2+5,2,2,'#20140c'); R(X2+8,Y2+5,2,2,'#20140c');
    }
    return;
  }
  if(e.t==='fire'){
    const s=(Math.floor(e.sp/3)%2)?1:0;
    R(X+s,Y,7-s,7,'#ff6a3d'); R(X+1+s,Y+1,5-s,5,'#ffd76e'); R(X+2,Y+2,3,3,'#fff');
    return;
  }
  if(e.t==='coinpop'){
    const w=[6,4,2,4][Math.floor(game.frames/5)%4];
    R(Math.round(e.x)+8-w/2,Math.round(e.y),w,12,'#ffcf3f'); return;
  }
  if(e.t==='pop'){ txt(e.txt,e.x+6,e.y,6,'#fff','center'); return; }
  if(e.t==='mplat'){
    const th=TH[level.theme], X2=Math.round(e.x), Y2=Math.round(e.y);
    R(X2,Y2,e.w,e.h,th.wood); R(X2,Y2,e.w,2,th.woodL); R(X2,Y2+e.h-2,e.w,2,th.woodD);
    for(let i=0;i<e.w;i+=8) R(X2+i,Y2+3,1,3,th.woodD);
    return;
  }
}
function drawFlagOnPole(){
  if(!level||level.flagX<0) return;
  const th=TH[level.theme], px=level.flagX*TILE+7;
  const top=3*TILE;
  const fy = (game.state==='flag'||game.state==='walkoff'||game.state==='clear') ? Math.min(13*TILE-14,flagY) : top+2+Math.sin(game.frames*.05)*1;
  R(px-4,fy,9,7,'#ff4d54'); R(px-4,fy+7,6,2,'#c02a32');
  R(px-1,top-4,4,4,'#ffe066');
}
function drawHUD(){
  ctx.fillStyle='rgba(0,0,0,.34)'; ctx.fillRect(0,0,VW,15);
  txt('SCORE',8,4,7,'#fff'); txt(String(game.score).padStart(6,'0'),8,11,7,'#fff');
  const w=[6,4,2,4][Math.floor(game.frames/7)%4];
  R(96,5,8,8,'#ffcf3f'); R(99-w/2,5,w,8,'#c98a15');
  txt('x'+String(game.coins).padStart(2,'0'),107,5,7,'#fff');
  txt('WORLD',158,5,7,'#fff'); txt(level?level.id:'1-1',158,12,7,'#fff');
  const hurry=game.time<=100;
  txt('TIME',206,5,7,hurry&&Math.floor(game.frames/8)%2?'#ff4d54':'#fff');
  txt(String(Math.max(0,game.state==='clear'?game.tally:game.time)).padStart(3,'0'),206,12,7,hurry&&Math.floor(game.frames/8)%2?'#ff4d54':'#fff');
  // lives
  ctx.fillStyle='rgba(0,0,0,.34)'; ctx.fillRect(0,VH-13,54,13);
  R(5,VH-10,8,8,'#e03a3a'); R(4,VH-6,10,3,'#e03a3a'); R(6,VH-5,6,3,'#f4b98a');
  txt('x'+game.lives,17,VH-9,7,'#fff');
  if(player.star>0){ txt('STAR!',40,VH-9,7,['#ffe066','#fff','#ff6a6a'][Math.floor(game.frames/4)%3]); }
}
function plate(x,y,w,h){ ctx.fillStyle='rgba(6,4,14,.88)'; ctx.fillRect(x,y,w,h);
  ctx.fillStyle='rgba(255,255,255,.14)'; ctx.fillRect(x,y,w,1); ctx.fillRect(x,y,1,h);
  ctx.fillStyle='rgba(0,0,0,.6)'; ctx.fillRect(x,y+h-1,w,1); ctx.fillRect(x+w-1,y,1,h); }
function render(){
  ctx.setTransform(1,0,0,1,0,0);
  ctx.fillStyle='#000'; ctx.fillRect(0,0,VW,VH);
  if(!level) return;
  drawBG();
  const sx=game.shake>.4?Math.round((Math.random()-.5)*game.shake):0;
  const sy=game.shake>.4?Math.round((Math.random()-.5)*game.shake):0;
  ctx.save();
  ctx.translate(-Math.round(cam.x)+sx,-Math.round(cam.y)+sy);
  drawTiles(); drawCastle(); drawFlagOnPole();
  for(const p of parts){ R(p.x,p.y,p.s,p.s,p.c); }
  for(const e of ents) if(e.t!=='pop') drawEnemy(e);
  if(game.state!=='ready') drawPlayer();
  for(const e of ents) if(e.t==='pop') drawEnemy(e);
  ctx.restore();
  drawHUD();
  /* overlays */
  if(game.state==='title') drawTitle();
  else if(game.state==='ready') drawReady();
  else if(game.state==='gameover') drawGameOver();
  else if(game.state==='clear') drawClear();
  else if(game.state==='win') drawWin();
  if(game.paused&&game.state!=='title'){ plate(72,88,112,40); txt('PAUSED',90,102,10,'#ffc245'); }
}
function drawTitle(){
  ctx.fillStyle='rgba(0,0,0,.42)'; ctx.fillRect(0,0,VW,VH);
  const bob=Math.sin(game.frames*.05)*2;
  plate(18,26+bob,220,74);
  R(22,30+bob,212,66,'#c0272f'); R(22,30+bob,212,3,'#ff6a6a'); R(22,93+bob,212,3,'#6b0f16');
  txt('SUPER',40,40+bob,18,'#ffe066'); txt('PIXEL',40,58+bob,18,'#fff');
  txt('BROS.',126,58+bob,18,'#7ce38b');
  txt('CAB-01  EDITION',30,80+bob,7,'#ffd7d7');
  if(Math.floor(game.frames/26)%2) txt('PRESS  ENTER  /  SPACE',44,116,8,'#fff');
  txt('HI-SCORE  '+String(game.hi).padStart(6,'0'),60,132,7,'#ffc245');
  txt('3 COURSES  ·  STOMP  ·  GROW  ·  BURN',26,146,6,'#cfd6e6');
  txt('A HAND-WRITTEN PLATFORMER ENGINE',26,206,6,'#9fb0d0');
}
function drawReady(){
  ctx.fillStyle='rgba(0,0,0,.72)'; ctx.fillRect(0,0,VW,VH);
  txt('WORLD '+level.id,72,88,10,'#fff');
  txt('x',120,112,10,'#fff');
  R(136,112,10,10,'#e03a3a'); R(134,117,14,4,'#e03a3a'); R(137,115,8,4,'#f4b98a');
  txt(String(game.lives),156,112,10,'#fff');
  txt('TIME '+level.time,86,136,8,'#ffc245');
}
function drawGameOver(){
  ctx.fillStyle='rgba(0,0,0,.78)'; ctx.fillRect(0,0,VW,VH);
  txt('GAME OVER',60,84,12,'#ff4d54');
  txt('SCORE '+String(game.score).padStart(6,'0'),66,112,8,'#fff');
  txt('FALLS '+game.deaths,86,126,8,'#a49bc0');
  if(Math.floor(game.frames/22)%2) txt('PRESS ENTER',70,150,8,'#ffc245');
}
function drawClear(){
  ctx.fillStyle='rgba(0,0,0,.62)'; ctx.fillRect(0,0,VW,VH);
  plate(30,60,196,96);
  txt('COURSE CLEAR!',54,72,11,'#7ce38b');
  txt('TIME BONUS',52,96,8,'#fff'); txt('x'+String(game.tally).padStart(3,'0')+' = '+String((level.time-game.tally)*50).padStart(5,'0'),52,110,8,'#ffc245');
  txt('TOTAL',52,126,8,'#fff'); txt(String(game.score).padStart(6,'0'),120,126,8,'#fff');
  if(game.tally<=0&&Math.floor(game.frames/22)%2) txt('PRESS ENTER',70,140,8,'#ffe066');
}
function drawWin(){
  ctx.fillStyle='rgba(0,0,0,.8)'; ctx.fillRect(0,0,VW,VH);
  for(let i=0;i<26;i++){ const x=(i*97+game.frames*2)%VW, y=(i*61+Math.sin(i+game.frames*.02)*20)%VH;
    ctx.fillStyle=['#ffe066','#7ce38b','#ff6a6a','#fff'][i%4]; ctx.fillRect(x,y,2,2); }
  txt('THANK YOU',52,72,12,'#ffe066');
  txt('FOR PLAYING',52,92,10,'#fff');
  txt('FINAL SCORE '+String(game.score).padStart(6,'0'),44,120,8,'#7ce38b');
  txt('HI-SCORE    '+String(game.hi).padStart(6,'0'),44,134,8,'#ffc245');
  if(Math.floor(game.frames/22)%2) txt('PRESS ENTER',70,164,8,'#fff');
}

/* ============================================================
   10. LOOP + DOM SYNC
============================================================ */
level=buildLevel(LEVELS[0]); lastEnts=collectEnts(LEVELS[0]); ents=lastEnts;
player.power=0; sizePlayer(false); player.x=48; player.y=176;
let last=0, acc=0;
function frame(t){
  requestAnimationFrame(frame);
  if(!last) last=t;
  let dt=Math.min(66,t-last); last=t; acc+=dt;
  let guard=0;
  while(acc>=16.6667&&guard++<5){ update(); acc-=16.6667; }
  musicTick();
  render();
  if(game.frames%5===0) syncDOM();
}
function syncDOM(){
  R.score.textContent=String(game.score).padStart(6,'0');
  R.hi.textContent=String(game.hi).padStart(6,'0');
  R.coins.textContent=String(game.coins).padStart(2,'0');
  R.lives.textContent=game.lives;
  R.world.textContent=game.state==='title'?'—':(level?level.id:'—');
  R.time.textContent=Math.max(0,game.time);
  R.form.textContent=player.star>0?'STAR':(player.power===2?'FIRE':player.power===1?'SUPER':'SMALL');
  R.mTime.style.width=Math.max(0,Math.min(100,game.time/4))+'%';
}
requestAnimationFrame(frame);
const io=new IntersectionObserver(es=>es.forEach(e=>{ if(e.isIntersecting){ e.target.classList.add('in'); io.unobserve(e.target); } }),{threshold:.15});
document.querySelectorAll('.reveal').forEach(e=>io.observe(e));
cv.addEventListener('pointerdown',()=>{audio();cv.focus();});
})();
</script>
</body>
</html>
```

## What's in the box

**Physics** — separate-axis AABB tile collision, acceleration/friction curves, dash speed, skid-turn, coyote time (6f) + jump buffering (8f), variable jump height (hold to halve gravity mid-rise), jump velocity boosted by horizontal momentum, terminal velocity.

**Blocks** — `?`-blocks with coin / mushroom / fire flower / star / 1-UP payloads and a bump animation, bricks that shatter into spinning shards when you're big or fiery (small Mario just bonks them), used blocks, coins, pipes, wooden platforms, stairs, rock, and an end wall.

**Enemies** — Goombas (stomp → flatten), Koopas (stomp → shell → kick → chain-scoring bowling ball that wakes up if left alone), ledge-aware turning, Piranha plants that retract when you approach and can only be burned, hopping Koopas in the sky course, plus fireballs with a 2-shot cap and bounce physics.

**Systems** — 3 courses (overworld / underground / dusk sky-garden) each with its own palette, parallax layer and synthesised music track; star invincibility with palette cycling; screen shake; flagpole slide with height bonus and time→score tally; lives, game over, victory screen, persistent hi-score; the on-screen keycaps light up as you actually press them.
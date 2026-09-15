━━━━━
llama-swap loading model: qwen38-flash-next

Converting electricity into existential dread ...........
Hold on, the GPU is questioning its existence ........
Running `nvidia-smi` and sighing heavily ...........
Convincing the embedding layer that context is overrated .
Done! (26.79s)
━━━━━
 
The user wants a complete, playable Super Mario clone in a single file. I should build an HTML file with canvas, physics, platforms, blocks, enemies, coins, power-ups, scrolling camera, sound (Web Audio), etc.

For this, I want something crafted and polished — a real game feel. A retro arcade aesthetic fits: pixel-art rendering, CRT-ish framing, a distinctive display font (like "Press Start 2P" from Google Fonts) paired with a readable body font for the UI text. The opening should feel like the game itself: a title screen that looks like an arcade cabinet marquee.

Let me build a solid game engine:

- Canvas 2D, pixel art drawn with rects (no sprites needed, procedural).
- Tile-based level (map as strings).
- Player: running (walk/run with shift or auto-run), jumping with variable height, coyote time, jump buffer.
- Physics: gravity, terminal velocity, acceleration, friction.
- Tiles: ground, brick, question block (coin/mushroom), used block, pipes, stairs, invisible blocks, flagpole, castle.
- Enemies: Goomba (walker), Koopa (walks, shell stomp → sliding shell kills), maybe a flying Paratroopa. Piranha plant in pipes.
- Power-ups: Mushroom (grow), Fire Flower (fireballs), maybe 1-Up.
- Coins, HUD: score, coins, world, time, lives.
- Camera: follows player, no scroll back (classic).
- Sound: Web Audio synthesized chiptune-ish SFX + simple music loop.
- Title screen, level start, death, level complete with flagpole, score tally.
- Multiple levels? Maybe 2 levels to keep it manageable but complete. Let's do 2-3 levels defined as strings.
- Controls: arrows/WASD, Space jump, Shift run, F fire.

Rendering: draw tiles procedurally with palettes. Make it look nice — sky gradient, hills, clouds, bushes parallax.

Let me be careful about size but thorough. I'll write clean code.

Design: The page around the canvas — an arcade cabinet frame with marquee title in a chunky display font, side panels with controls legend, HUD inside canvas. Use Google Fonts: display "Press Start 2P" for the game-y bits... that's a bit default-ish for a game. Maybe pair a distinctive display face like "Bungee" or "Silkscreen" with a readable body face. Let's use:
- Display: "Bungee" (chunky, distinctive) — hmm, or "Rubik Mono One". Let's go with "Bungee" for the marquee and "Silkscreen" for in-canvas pixel text? Canvas font loading needs document.fonts.ready. Simpler: draw canvas HUD with a monospace fallback but try 'Press Start 2P'. Actually I can load "Press Start 2P" and use it in canvas — it's the authentic look. But pairing: display face = "Bungee" (marquee), body = "Chivo Mono"? Let me choose:

- Display: 'Bungee' — marquee title, big numbers.
- Pixel: 'Press Start 2P' — canvas HUD.
- Body: 'Space Grotesk' or 'IBM Plex Sans' — instructions text.

Three fonts is fine. Use Google Fonts link.

Palette: classic SMB is bright blue sky, but I want something crafted with real contrast. Let's do a warm sunset-free palette... Actually a night/dusk arcade cabinet with warm amber accents and a bright game screen is appealing. The page background: deep ink navy/charcoal with a subtle scanline + grid texture, ambient glow. Cabinet: dark panel with warm cream and red accents. Game screen itself: classic bright sky blue for level 1, maybe a different palette for underground level (dark blue-black) and night level.

Let me plan the tile map format. Characters:

```
' ' empty
'X' ground block (dirt/grass top)
'B' brick block
'?' question block (coin)
'M' question block (mushroom)  — actually randomize
'F' question block (fire flower)
'C' coin
'|' pipe body left, ']' pipe body right, 'T' pipe top-left, ']' ... let's simplify: use 'p' pipe top-left, 'q' pipe top-right, 'a' pipe body-left, 'b' pipe body-right. Or make pipes 2-wide with a helper.
'<' solid left edge of block? 
'=' platform / half solid?
'S' stair block (solid stone)
'G' goomba spawn
'K' koopa spawn
'P' piranha plant (non-solid, damages)
'f' flagpole base, '|' flagpole, 'F' flag top
'H' castle
'-' bridge/coin platform
'U' underground/empty marker
```

I'll design levels as arrays of strings, all same length. Let me do 3 levels: overworld (long), underground, and a shorter sky/night finale. That's a lot of ASCII art. Maybe 2 levels: 1-1 overworld and 1-2 underground, plus a final "castle" level? Let's do 3 compact levels to feel complete but keep map authoring manageable. Level width ~ 200 tiles for level 1.

Actually authoring 200-char rows by hand is error-prone. I'll write rows carefully with consistent length using a helper that pads rows to max length. That way I don't need exact lengths — pad with spaces. 

Let me write level 1 (inspired by classic 1-1 but original):

I'll build with a string array where index 0 is top row. Height 15 rows (0..14), ground at rows 13,14.

Let me define tile size 16 (logical pixels), canvas 256x240 (16:15) scaled up 3x → 768x720. Hmm, 256x240 scaled 3 = 768x720, tall. Maybe canvas 400x225? For pixel art crispness, use internal resolution like 320x240 scaled by 3 = 960x720. That's big but fine; I'll make it responsive with CSS max-width and image-rendering: pixelated.

Let's use internal 384x216 (16:9, 24x13.5 tiles)... tile 16 → 24 tiles wide, 13.5 tall. Better: internal 320x176 (20x11 tiles) classic-ish 20:9. Hmm.

Let me pick: TILE=16, VIEW_W = 256 (16 tiles), VIEW_H = 224 (14 tiles). Scale 3 → 768x672. Level height 15 rows (240px) with camera clamped. Actually classic NES is 256x240 with 15 rows visible. Let's do internal 256x240, scale 3 → 768x720. On a laptop that's tall. Scale 2.5? Non-integer scaling breaks pixel crispness slightly but with image-rendering pixelated and CSS width 100% it's fine-ish. I'll allow CSS to scale it responsively with `width:100%; aspect-ratio: 16/15` and pixelated rendering. Good enough.

Actually let me use 256x224 (14 rows) and level height 14 rows. Ground rows 12,13. Camera Y fixed mostly (no vertical scroll except for tall areas — I'll implement camera Y follow with clamp).

Simplify: level height = 15 rows (240px), view height 224 (14 rows), camera Y follows player with clamp between 0 and (h*16 - 224). Good.

Physics constants (in pixels, per frame at 60fps):
- gravity 0.34 (small), max fall 7
- run accel 0.09, max walk 1.6, max run 2.6, friction 0.12 (decel 0.15)
- jump velocity -6.4 base, held jump gives extra... Classic approach: jump initial vy = -4.5 - 6*|vx|/maxrun roughly; and apply reduced gravity while holding jump and vy<0. I'll do: JUMP_V = -6.2; if holding jump and vy < 0 → gravity * 0.5. Plus running jump boost: vy -= |vx| * 0.35.

Coyote time 6 frames, jump buffer 8 frames.

Collision: standard tile-based AABB resolution, move X then Y. Player size: small 12x15 (hitbox), big 12x29? Let's do small w=11,h=14; big w=11,h=26. Draw pixel art procedurally.

Enemies: Goomba (12x12), Koopa (12x20 standing; shell 12x12 moving), Piranha plant (12x24, moves up/down in pipe, damages on touch, invulnerable to everything but fire/star... classic: can't be stomped. I'll make it non-stompable, damages on contact, retracts when player near).

Fireballs: bounce, kill enemies, limited to 2 on screen, cooldown.

Stomping: bounce off enemy, chain multiplier. Shell: stomp koopa → shell; kick shell by touching side; shell kills goombas (chain score).

Death: fall in pit, touch enemy (small → die; big → shrink), time out.

Flagpole: touch → level complete, slide down, walk to castle, score for height, next level.

Bonus: after last level → "THANK YOU" / victory screen.

Sound: Web Audio API. Simple oscillator-based SFX: jump, coin, stomp, bump, powerup, fireball, die, flag, 1up. Music: a simple loop with square waves — maybe optional toggle. I'll implement a tiny sequencer for a cheerful bassline/arpeggio (original melody, not copyrighted). Keep it tasteful: an original little chiptune loop. Provide mute toggle.

I need to be careful not to reproduce the actual Mario music (copyright). I'll compose an original simple loop. Good.

UI: 
- Cabinet frame with marquee "SUPER PIXEL BROS" or similar (avoid trademark-y naming? A clone is fine but let's name it something original like "SUPER PLUM BROS" — hmm. I'll call it "SUPER BLOCK BROS" ... Let's name it "SUPER MARIO-like"? Better: title "SUPER PIXEL BROS." with subtitle "a fan-made platformer engine". Fine.
- HUD inside canvas: MARIO score, coins x, WORLD, TIME, LIVES.
- Overlays: title screen (press start), pause, game over, level clear, victory.
- Side panel: controls with keycap chips, enemy bestiary, tips.
- Ambient background: dark with subtle animated grid/scanlines and glow.

Micro-interactions: buttons hover, keycap chips light up when the corresponding key is pressed (nice touch!). That's a great "alive" detail: the on-screen keycaps highlight on actual key press. Yes, do that.

Also a small "insert coin" start button with hover glow.

Let me now write the code.

Structure:

```html
<!doctype html>
<html lang="en">
<head>
 meta, title, fonts, styles
</head>
<body>
  <div class="stage">
    <header marquee>
    <div class="cabinet">
      <div class="screen-wrap">
        <canvas id="game" width="256" height="224"></canvas>
        <div class="scanlines"></div>
        <div class="overlay" id="overlay"> ... title screen HTML? 
      </div>
    </div>
    <aside panel>
  </div>
  <script> ... </script>
</body>
```

I'll draw the title screen inside canvas for authenticity (with animated Mario-ish character, clouds, ground) — that's more "alive". And use HTML overlay only for pause/gameover? Simpler: draw everything in canvas including title, and keep HTML for the cabinet chrome. Yes — canvas title screen with animated demo, blinking "PRESS SPACE".

Let me write the JS.

### Constants
```js
const TILE=16, VW=256, VH=224;
```

### Level data
Rows as strings. Let me author.

Legend:
- ' ' air
- '#' ground (dirt w/ grass top depending on above)
- 'X' solid stone block
- 'B' brick
- '?' question w/ coin
- '!' question w/ powerup (mushroom or flower depending on player)
- 'o' coin
- 'P' pipe top-left, 'p' pipe top-right? Better: use 'n','m' for pipe top left/right and 'h','j' for body. Hmm readability. Let's use:
  - '[' pipe top-left, ']' pipe top-right, '{' pipe body-left, '}' pipe body-right.
- 'S' stair/solid block (same as X but different texture) — I'll just use 'X'.
- 'g' goomba, 'k' koopa, 'v' paratroopa? maybe skip; add 'f' flying koopa later. Keep goomba, koopa, piranha 'p'.
- 'p' piranha plant (placed on pipe top; not solid)
- '|' flagpole, 'F' flag, '=' bridge (wood platform), 'C' castle (decorative, drawn from marker)
- 'u' underground entrance tile? skip.
- '*' coin block (invisible bonus block) skip.

I'll write helper to place pipes programmatically? Simpler to hand-write with the bracket chars.

Level 1 (overworld), width ~190. Let me author rows top(0) to bottom(13). Ground at 12,13.

I'll write it as a template with careful column counting. To reduce error risk, I'll build the level partly programmatically: start with a base of spaces, ground rows filled with '#' except gaps at specified ranges, then add features at specified x positions. That's much more reliable than ASCII art and still readable.

Plan: define levels via a builder DSL:

```js
function makeLevel(def){ ... }
```
def = { name, width, ground: [[start,end],...] segments present, gaps: [[s,e],...], features: [...] }

Hmm, maybe a hybrid: use ASCII rows but generate with a function that pads. Honestly ASCII is more readable and I can count in chunks of 10. Let me do ASCII but be careful, and add a runtime pad + validation. I'll write rows in segments joined by '+' concatenation so I can count? That gets messy.

Decision: programmatic builder. It's robust and lets me make 3 levels quickly.

```js
const LEVELS = [
 {
  name:'1-1', theme:'overworld', w:212,
  ground:[ [0,68],[71,152],[155,211] ],  // gaps: 69-70, 153-154
  ...
 }
]
```

Features list with types:
- {t:'brick', x, y, len}
- {t:'q', x, y, item:'coin'|'power'|'star'|'1up'}
- {t:'coins', x, y, len}
- {t:'pipe', x, h, enemy?:'piranha'}
- {t:'stairs', x, h, dir:1|-1}
- {t:'goomba', x, y}
- {t:'koopa', x, y, fly:false}
- {t:'flag', x}
- {t:'castle', x}
- {t:'gap', ...}
- {t:'platform', x, y, len, mat:'stone'|'wood'}
- {t:'block', x, y} single solid
- {t:'springboard'} skip
- {t:'coinblock'} etc.

Ground rows: rows 12,13 filled with '#' for given ranges.

Then the tile grid is built. Enemies spawn list separate (entities, not tiles).

This is clean. Let me author 3 levels.

**Level 1-1 (overworld, w=210)**
- ground: [0,68],[71,152],[155,210]  (gaps at 69-70, 153-154)
- features:
  - q at x=16 y=9 (coin)
  - bricks x=20..23 (4) y=9; q at 22? classic: brick, q, brick, q, brick then 4 bricks above. Let's do:
    - bricks [20,24] y=9 with q at 21 (power) and 23 (coin)
    - upper bricks at y=5: [20,24] with q at 22 (1up? star?) Let's put q(coin) at 22 top.
  - coins row at y=8 x=27..30
  - pipes: x=28 h=2, x=38 h=3 (piranha), x=46 h=4, x=57 h=4 (piranha)
  - goombas at 34, 41, 43(pair), 51, 52
  - after gap: bricks y=9 [74,78], q(coin) at 76; koopa at 80
  - floating platforms y=6 [82,86] with coins
  - q(power=flower) at 90 y=9
  - stairs up at x=95 h=4, stairs down at 101 h=4
  - brick row y=5 [108,113] with coins above
  - koopa at 115, goombas 118,119
  - pipe x=120 h=2
  - big brick pyramid / castle area
  - coin block with 1up at 128
  - final staircase up at x=140 h=8 leading to flag at 150? but gap at 153. Let's put flag at 158 with ground [155,210].
  - castle at 168
  - gap 153-154 before flag area — hmm classic has staircase then gap then flag. Fine.
  - Endless-ish: after castle, wall.

Let me place flag at x=157, castle at 165, and ground to 210 with a solid wall at the end.

**Level 1-2 (underground, w=150)**
Theme: dark blue tiles, ceiling row of blocks at top, pipes, coins in rows, secret warp? Keep simple: ceiling, brick rows, coins, enemies (goombas), a few pipes, exit pipe at end as goal? For simplicity, goal = flag even underground (or a "door"). I'll use flag for all levels to keep code simple, but draw it as a "goal pole" with a different palette underground. Actually underground with a flagpole is weird; I'll place the flag at the end anyway (it's a clone, fine). Or make goal a "castle door" — I'll just use flagpole for all; simpler and readable.

**Level 1-3 (night sky / castle-ish, w=140)** — "SKY" theme with floating platforms and moving... moving platforms add complexity but are a nice touch. Let me add one moving platform type in level 3 (or level 1). Moving platform: horizontal or vertical, solid, carries player. That's a decent chunk of code but worth it. I'll include it in level 3.

Let me keep 3 levels: overworld, underground, sky(castle at end). Good.

### Tiles
Tile ids:
0 empty, 1 ground(dirt), 2 stone block(solid), 3 brick, 4 question(active), 5 used block, 6 pipe top, 7 pipe body, 8 coin(tile), 9 stairs(solid), 10 ceiling/hard block(underground), 11 wood platform(solid), 12 invisible bonus? skip. 13 flagpole, 14 flag? Flag as entity.

Solid check: ids 1,2,3,4,5,6,7,9,10,11 solid. Coin tile non-solid (collect on overlap).

Question block bump: when hit from below → becomes used(5), spawn item, spawn bump animation (offset tile visually), kill enemies on top (classic).

Brick: hit from below by big Mario → break; small Mario → bump.

### Rendering tiles
Draw functions per tile with pixel detail: 
- ground: base color with darker speckles + grass top if tile above is empty.
- brick: brick pattern with mortar lines and highlight.
- question: animated pulsing '?' with light gradient, frame.
- used: riveted metal block.
- pipe: green with highlight stripe and rim.
- coin: spinning coin (frame based).
- stone: gray block with bevel.
- wood platform: plank.

Theme palettes: overworld (blue sky, brown ground, green pipes), underground (dark navy bg, teal bricks, gray), sky (purple/orange dusk? maybe sunset gradient with orange platforms). Distinct palettes make it feel alive.

Background: parallax hills, clouds, bushes for overworld; rock walls for underground; stars + moon for sky level.

### Player states
- small / big / fire
- invincible after damage (blink)
- star power? Add star as a power-up granting temporary invincibility with rainbow flicker — nice. Include in level 1 upper q block. Yes.
- crouch when big in pipes (press down to shrink visually) — implement: big player can't fit 1-tile gap; crouching reduces hitbox height when pressing down on ground. Keep simple: crouch reduces height to 18 and can't move fast.

Death: shrink animation for big→small (freeze 30 frames), die → animation (player pops up and falls, no collision), then respawn.

### Camera
camX = clamp(player.x + w/2 - VW/2 ... ) with slight look-ahead; never less than previous (classic no-backtrack): camX = max(camX, target). Actually allow going back a bit? Classic: can't go left of camera. I'll clamp player.x >= camX. camX = clamp(px - 100, 0, maxCam) and camX = max(camX, prev) — but that prevents going back entirely. Fine, classic.

For vertical: camY follows with clamp; smooth.

### Entities
Array with type, x,y,w,h,vx,vy, dir, state, timer.

Types: goomba, koopa, shell, piranha, mushroom, flower, star, fireball, coin(pop from block), scorePopup, debris (brick pieces), particles.

Enemy-tile collision: same tile collision, turn around on wall. Goomba walks; koopa walks; shell moves fast (4 px/f), kills enemies on contact (turn to score popup + particles), bounces off walls.

Shell stomp: stomp a koopa → becomes shell, idle. Player touching shell side → kick (vx = ±4), and player briefly invulnerable to it (set shell.ignored timer). If shell idle > 5s, it wakes back into koopa (classic). Skip wake-up? Include, easy.

Stomping chain: when shell kills multiple, score multiplier 100,200,...

### Fireballs
Spawn at player front, vx = dir*4.5, gravity, bounce vy=-3.2 on floor, die on wall or after 4 bounces or offscreen. Kill enemies (200 pts).

### Coin tile + coin from block
Coin tile: overlap → collect, +1 coin, +100 score, sound.

### Time
400 units, decrement every ~24 frames (0.4s). At 100 → hurry music/speedup (just tint HUD). At 0 → death.

### Flag
Pole tiles: pole column at x, height from y=3..11; base tile at bottom. On player overlap with pole x range → start level clear: player slides down (state 'flag'), then walks right to castle, then fireworks + next level. Simplify: on touch, set state 'flag'; player x locked to pole x, y increases until ground; then auto-run right for ~1.5s; then level complete overlay with tally; press space → next level.

Score for height: based on how high up the pole when touched: 100..5000.

### Game states
'title', 'ready' (level intro card, ~2s), 'play', 'dying', 'clear', 'levelclear', 'gameover', 'win', 'paused'.

### Input
keys map; prevent default for arrows/space. Also touch controls? Add on-screen buttons for mobile maybe. Keep it: add simple touch dpad if touch detected. Might be extra; I'll add minimal touch buttons since "playable" — yes, add them, shown on small screens.

### Audio
AudioContext created on first input. Functions: sfx(name). Music: schedule loop with setInterval-based step sequencer using oscillators. Two tracks: overworld theme (original), underground (simple bass), sky. Keep one music engine with pattern data per theme. Provide mute button.

Music implementation: use a lookahead scheduler with ctx.currentTime. Steps at 16th notes? Let's do 8th notes at 150 BPM. Pattern arrays of note names. Bass + lead. Original melody: I'll write a simple pentatonic-ish cheerful tune. Keep 16 steps x 2 bars.

Let me write:
```
const MUSIC = {
 overworld:{ bpm:148, lead:[...], bass:[...] },
 underground:{...},
 sky:{...}
}
```
Notes as MIDI numbers or null. Use helper n2f(m)=440*2^((m-69)/12).

Lead overworld (C major, cheerful): 
bar1: E5 - G5 - C6 - G5 | A5 - G5 - - E5 (16 steps of 8ths)
Let me just craft arrays of 32 eighth notes:
lead: [76,0,79,84,79,0,77,76, 79,0,84,0,83,0,0,0, 81,0,79,76,0,77,79,0, 76,0,0,0,72,74,76,0]
bass: [48,0,55,0,48,0,55,0, 45,0,52,0,45,0,52,0, 41,0,48,0,41,0,48,0, 43,0,50,0,43,0,50,0]
That's a plausible I-V, VI-V, ... progression. Fine, sounds pleasant enough.

Underground: low arpeggios: [36,0,39,0,43,0,39,0,...] sparse.
Sky: minor-ish: [57,0,60,0,64,0,60,0, 56,0,59,0,62,0,59,0,...]

Volume low (0.06). Square wave with duty via 'square'. Add slight decay envelope.

### HUD
Top bar drawn in canvas: "SCORE 000000", coin icon + count, "WORLD 1-1", "TIME 400", "LIVES x3". Use Press Start 2P at 8px. Need font loaded before drawing; use document.fonts.ready then set flag; fallback monospace.

### Page chrome
- Marquee header with big display title, blinking bulb dots.
- Left/right panels: controls (keycaps that light up), bestiary cards with mini canvas icons? Could draw with CSS shapes. Simpler: emoji-free CSS pixel icons via box-shadow art? That's heavy. Use small inline SVGs for enemy icons — I can hand-draw simple SVG goomba/koopa. Maybe simpler: colored squares with labels. Let's do small SVG icons (circle body, feet) — quick.
- Stats: high score in localStorage, coins collected, deaths.
- Footer note.

Micro-interactions: keycap highlight on key press, buttons with hover lift, panel hover glow, scroll reveal for lower sections, animated ambient background (CSS gradient + moving grid), CRT scanline overlay + vignette, subtle screen shake on damage (canvas transform).

Let me now write the actual code carefully.

```js
// ---------- CORE ----------
const canvas = document.getElementById('screen');
const ctx = canvas.getContext('2d');
ctx.imageSmoothingEnabled = false;

const TILE=16, VW=256, VH=224;
const LEVEL_H = 15; // rows
```

Wait: VH=224 → 14 rows. Level rows = 15 → camera can move 16px vertically. For sky level I might want more vertical range; keep 15 rows for all, ground at rows 12-13, row 14 is below-ground void (pits). Actually pits: ground segments absent → columns where rows 12,13 are empty → player falls through row 14 into void → dies at y > levelHeightPx.

Let me set rows = 15 (0..14), ground rows 13,14, so pits go to row 15+ → death at y > 15*16=240. View height 224 shows rows... camera y clamp [0, 240-224=16]. Fine.

Hmm, with ground at rows 13,14, the standing player at y = 13*16 - h. Player small h=14 → y=194. Visible.

Let me define GROUND_TOP = 13 (row index of top ground row).

For underground, ceiling at rows 0,1 and ground rows 13,14.

OK.

Tile map: `grid[y][x]` numbers. Build:

```js
function buildLevel(def){
  const rows=15, w=def.w;
  const g = Array.from({length:rows},()=>new Array(w).fill(0));
  // ground
  for(const [a,b] of def.ground) for(let x=a;x<=b && x<w;x++){ g[13][x]=1; g[14][x]=1; }
  ...
}
```

Feature handlers:

```
case 'brickRow': for x in [x,x+len-1] g[y][x]=3
case 'block': g[y][x]=2
case 'q': g[y][x]=4; store item in `items[y* w + x]` map
case 'hiddenq' skip
case 'coins': g[y][x]=8
case 'pipe': for h: top at row 13-h ... pipe occupies rows (13-h) .. 12, i.e. height h above ground. top rows: yt=13-h; g[yt][x]=6 (top-left), g[yt][x+1]=7? 
```
Need distinct tiles for pipe top-left, top-right, body-left, body-right. Use ids: 6 pipe-top-left, 7 pipe-top-right, 8 pipe-body-left, 9 pipe-body-right, and coin = 10? Let me re-map ids cleanly:

```
0 EMPTY
1 GROUND
2 STONE (solid, bevel)
3 BRICK
4 QBLOCK
5 USED
6 COIN (tile)
7 PIPE_TL
8 PIPE_TR
9 PIPE_BL
10 PIPE_BR
11 PLATFORM (wood, solid)
12 POLE
13 CASTLE (decorative, non-solid? make it solid-ish decorative drawn separately)
14 ROCK (underground wall/ceiling)
15 STAIR (solid stone stair texture)
16 BRICK_INDESTRUCTIBLE? use 2.
```

Solid: 1,2,3,4,5,7,8,9,10,11,14,15.

Castle: draw as entity/decor at x with width 5 tiles, non-solid except maybe a wall. I'll draw castle as decor and make level end wall solid at last columns.

Flag: pole tiles at column fx rows 3..12 with POLE id (non-solid), base block (STONE) at row 13? Ground is there. Flag entity drawn at pole top. Trigger: player.x + w > poleX*16 + 4.

Now let's write the level defs.

**Level 1** (w=214), theme overworld:

ground: [[0,68],[71,152],[155,213]]

features:
1. q(coin) at x=14,y=9
2. bricks: row y=9 x=18..22 with q(power) at 20 → so bricks at 18,19,21,22; q at 20.
3. bricks row y=5 x=18..22 with q(coin) at 20? Let's put q(star) at 20 top row for a rare star. Hmm star early is fun. Put 'star' in top q at y=5 x=20? Actually let's place star later in level 2. Top q = 1up.
4. coins y=8 x=25..28
5. pipe x=30 h=2
6. goomba x=34
7. pipe x=40 h=3 with piranha
8. goomba pair x=44,46
9. bricks y=9 x=48..53, q(power) at 51
10. pipe x=58 h=4
11. gap 69-70 (2 wide)
12. coins y=6 x=64..67 (above ground before gap? put coins over the gap at y=9 so you grab mid-jump) → coins x=69..70 y=9.
13. After gap: bricks y=9 x=74..79 with q(coin) at 76; koopa x=82
14. platform (wood) y=6 x=84..88, coins y=5 x=84..88
15. q(flower) x=92 y=9
16. stairs up at x=96 h=4 (dir 1), stairs down x=102 h=4 (dir -1)
17. goombas x=100? on stairs area, put at 110,111
18. bricks y=5 x=108..114, coins y=4 x=108..114
19. koopa x=118
20. pipe x=122 h=2, piranha pipe x=130 h=4
21. q(1up) hidden? put q(coin) x=136 y=9, q(power) x=137 y=9
22. coins y=9 x=141..145
23. goombas x=147,148
24. gap 153-154
25. stairs up x=156 h=8 (dir 1) → leads high
26. flag x=168
27. castle x=174
28. end wall: solid stone at x=212..213 rows 0..14? Just clamp player at level end.

Hmm the staircase at 156 h=8 then flat ground to flag at 168 — need a descent? Classic 1-1: staircase up then a gap then flag at same ground level... Actually classic: after the gap you get a staircase up to a high platform then a drop to flag area. I'll do stairs up h=4 at 156 (blocks rows), then ground continues, flag at 166.

Let me simplify: stairs up h=4 at x=156..159 (cols 156,157,158,159 heights 1,2,3,4), then a gap of 2 at 160-161? no. Keep: stairs up 156-159, then flat, flag at 165, castle 171-175, then wall.

**Level 2** underground (w=140):
- ceiling: rows 0,1 all ROCK; also rows... underground classic has ceiling at row 0 and the play area below.
- ground rows 13,14 full [0,139] except pits at [55,57], [95,97].
- Lots of brick rows and coins.
- Pipes at start (exit pipe decor).
- Enemies: goombas, koopas.
- Coin vaults: rows of coins.
- End: flag at x=132.

Features:
1. bricks y=9 x=8..12, coins y=8? 
2. ROCK columns forming corridors.
3. q(flower) x=20 y=5
4. coins y=11 x=24..30 (low coins near ground)
5. bricks y=4 x=26..34 with q(coin) at 30
6. goombas x=36,38,40
7. pit 55-57 with bricks y=9 above
8. coins y=6 x=50..54
9. brick structure: y=9 x=60..66, y=5 x=62..64
10. koopa x=70
11. coins y=11 x=72..78
12. ROCK pillar at x=80 rows 9..12
13. bricks y=9 x=84..90 with q(power) at 87
14. pit 95-97
15. platform y=8 x=93..99 (bridge over pit) — use PLATFORM
16. goombas 100,102, koopa 106
17. coins y=5 x=108..114
18. bricks y=9 x=110..116, q(coin) 113
19. stairs up x=120 h=5, then flag at 130.

**Level 3** sky/castle (w=150), theme 'sky' (dusk):
- ground segments with big gaps; platforms and moving platforms.
- ground: [[0,20],[40,60],[90,149]]
- platforms (STONE/wood) floating across gaps.
- moving platforms over gaps.
- enemies: paratroopa-like koopas on platforms, goombas.
- coins along platform paths.
- flag at end near castle.

Moving platform entity: {t:'mplate', x,y,w:32,h:8, axis:'x'|'y', min,max, speed, dir}. Solid: player lands on it; horizontal carry. Implement: treat as solid AABB; when player's feet overlap and player falling → snap on top, set player.platform = this, and add platform dx to player x each frame.

Collision with moving platform: I'll do entity-based platform check after tile collision: for each mplate, if player overlaps and player.vy>=0 and player.prevBottom <= plat.y+4 → land: player.y = plat.y - h; player.vy=0; player.onGround=true; player.ride = plat.

Simpler and robust enough.

Let me now write the code in full. I'll be systematic.

```js
/* ============ INPUT ============ */
const keys = {};
const KEYMAP = {ArrowLeft:'left',KeyA:'left',ArrowRight:'right',KeyD:'right',ArrowDown:'down',KeyS:'down',ArrowUp:'up',KeyW:'up',Space:'jump',KeyZ:'jump',KeyJ:'jump',ShiftLeft:'run',ShiftRight:'run',KeyX:'fire',KeyK:'fire',KeyP:'pause',Enter:'start',KeyM:'mute'};
```

Use e.code.

Keycap highlight: elements with data-key="left" etc. On keydown/up toggle class.

Now the main loop with fixed timestep:

```js
let last=0, acc=0;
function frame(t){ requestAnimationFrame(frame); const dt=Math.min(50,t-last); last=t; acc+=dt; while(acc>=16.6667){ update(); acc-=16.6667; } render(); }
```

Update handles state machine.

Let me write player object:

```js
const player = {x,y,w:11,h:14,vx:0,vy:0,dir:1,onGround:false,coyote:0,jbuf:0,big:false,fire:false,star:0,inv:0,crouch:false,anim:0,dead:false, state:'idle', riding:null, skid:false}
```

Power states: power = 0 small, 1 big, 2 fire.

Sizes: power 0 → h=14; power>0 → h=26 (but crouch → 18). Width 11 for all. When growing, y -= 12 (shift up) and check for ceiling... just do it.

Physics constants:
```
const GRAV=0.36, MAXFALL=7.5, ACC=0.115, RUN_ACC=0.15, FRIC=0.13, MAX_WALK=1.55, MAX_RUN=2.55, JUMP=6.3;
```
Jump: vy = -(JUMP + Math.abs(player.vx)*0.45) → up to ~7.4. With reduced gravity while holding (GRAV*0.42 while vy<0 && jumpHeld). Let's compute jump height: v=6.3, g_eff=0.15 while ascending... that gives huge height (v²/2g = 39.7/0.3 = 132px = 8 tiles). Too much. Classic Mario jump height ~ 4-5 tiles for running. Let's tune: use GRAV=0.55 constant but apply "hold" reduction: while holding jump and vy<0, grav = 0.30. Then height with v0=6.3: first part until release... Let's just simulate: if held entire ascent: h = v0²/(2*0.30) = 39.7/0.6 = 66px ≈ 4.1 tiles. Good. Tap jump (release quickly): shorter. With run boost v0=6.3+2.55*0.45=7.45 → 92px ≈ 5.8 tiles. Good.

Gravity 0.55 default, max fall 8.

Check: can player clear a 3-tile-high pipe (48px)? Yes with running jump (66-92px). Good.

Horizontal: MAX_RUN 2.55 px/frame = 153px/s. Screen 256 wide → ~1.7s per screen. Classic Mario is ~ 2.0-2.5 screens/s... Actually classic max speed ~ 3.0 px/frame at 60fps? NES runs at 60.098Hz, Mario max speed ~ 2.5 px/frame? Let's use MAX_RUN 2.4 and it feels fine. I'll go 2.5.

Tile collision function:

```js
function moveX(e, dx){
  e.x += dx;
  if(dx>0){ const r = Math.floor((e.x+e.w-1)/TILE)... }
}
```
I'll write a generic collide:

```js
function collideX(e){
  const y0=Math.floor(e.y/TILE), y1=Math.floor((e.y+e.h-1)/TILE);
  if(e.vx>0){ const cx=Math.floor((e.x+e.w-1)/TILE); for(let y=y0;y<=y1;y++) if(solid(cx,y)){ e.x=cx*TILE-e.w-0.01; e.hitWall=1; return;} }
  else if(e.vx<0){ const cx=Math.floor(e.x/TILE); for(let y=y0;y<=y1;y++) if(solid(cx,y)){ e.x=(cx+1)*TILE+0.01; e.hitWall=-1; return;} }
}
```
Careful with float positions. Use e.x as float; after collision set exact.

collideY similar, sets onGround / ceiling, and for player handles bumping blocks from below.

Order: apply vy, y+=vy, collideY; apply vx, x+=vx, collideX.

For bumping blocks from below: in collideY when moving up and hitting tile, determine which column: the one with the player's center-most overlap, bump that tile.

Bump logic:
```
function bumpTile(tx,ty){
  const t=tileAt(tx,ty);
  if(t===4){ // question
     const item = level.items[ty*level.w+tx] || 'coin';
     setTile(tx,ty,5); addBump(tx,ty);
     if(item==='coin'){ collectCoin(); spawnCoinPop(tx,ty);} 
     else spawnItem(tx,ty,item);
     sfx('block');
  } else if(t===3){
     if(player.power>0){ destroyBrick(tx,ty); sfx('brick'); }
     else { addBump(tx,ty); sfx('bump'); }
  } else if(t===11||...) addBump? platforms don't bump.
}
```
Bump animation: store in a list {tx,ty,t:12} and offset drawing; also push enemies standing on it up/kill.

Also when bumping, if an enemy stands on that tile, kill it (score).

Item spawn: mushroom grows out of block over ~30 frames, then walks right at 0.6 with gravity, bounces? It just walks and falls. Flower: rises then static on top. Star: rises then bounces (vy=-4 on ground contact).

Mushroom/flower/star entity: {t:'item', kind, x,y,w:15,h:15 or 26 when grown, vx, vy, rise:16}

Player pickup: power up.

Now enemies:

Goomba: w=13,h=13 (hitbox 12x12). vx = -0.45. Turn on wall. Squashed when stomped (state 'flat', 20 frames).
Koopa: w=13,h=21 hitbox; walks 0.4; stomp → shell state; shell: h=12, vx=0 until kicked → 3.6.
Piranha: at pipe, oscillates y between hidden and up (16..24 px), period ~2.5s, doesn't move horizontally, damages on contact, cannot be killed by stomp (player bounces off but no damage? classic: damages). I'll make it damage on any contact. Fireball kills it (score 200).

Enemy update: gravity, tile collide, turn at edge? Goombas don't turn at edges (they fall). Koopas turn at edges (classic koopas turn at edges? They do turn around at ledges). Yes, Koopa Troopas turn at edges. Implement: if onGround and no ground ahead → turn.

Player-enemy collision:
```
if(overlap) {
  if(player.star) killEnemy(e,'star')
  else if(player.vy>0 && player.y+player.h - e.y < e.h*0.6 && e.stompable) stomp
  else damage
}
```
Standard: if player's bottom is above enemy mid and falling → stomp.

Shell kick: shell entity (state 'shell' moving or idle). If idle and player touches from side → kick. If moving and touches player side → damage. Stomping a moving shell stops it.

Fireball: kill enemy → score 200, flip sprite (rotate and fall off).

Score popups: {t:'score', x,y,val,life}.

Particles: brick shards.

### Drawing the player
Protagonist: red cap/shirt, blue overalls. Draw with rects. Small (11x14) and big (11x26). Let me define a pixel-drawing helper `px(x,y,w,h,color)` in local coords.

I'll write drawMario(p) with frames: idle, walk (3 frames), jump, skid, crouch, dead, flag.

To keep code manageable, I'll draw a stylized figure:
- Cap: red rect + brim
- Face: skin
- Hair/sideburn
- Shirt/overalls: blue with straps
- Shoes: brown

For big: 26 tall.

Let me define a mini pixel-art system: string arrays where each char = color key, drawn at 1px per char. That's much cleaner and gives real pixel art!

```js
const MARIO_SMALL_IDLE = [
 '..RRRR..',
 '.RRRRRR.',
 '.RRRRRR.',  // etc
]
```
Width 11 → strings of 11 chars. Height 14. Colors: R red, S skin, H hair(brown/dark), B blue overalls, W white, K black, O shoe(brown), Y yellow buttons.

Let me design small Mario 11x14 (classic small is 12x16). I'll do 11x14:

Row indices 0..13. Let me draw a recognizable figure:

```
0  '...RRRR...'  (need 11 chars)
```
Let me use width 11 exactly.

```
r0:  '..RRRRR..'   -> 9? 
```
I must count to 11. Let me write with explicit 11-char strings:

```
'...RRRRR...'  = 3+5+3 = 11 ✓
```
Hmm 3+5+3=11 yes.

Design (small, 11 wide, 14 tall):
```
0:  '...RRRRR...'   cap top
1:  '..RRRRRRRR.'   cap  (2+8+1=11)
2:  '..HHHSSSS..'   hair + face  (2+3+4+2=11)
3:  '.HHHSSSSS..'   (1+3+5+2=11)
4:  '.HHHHSKKSS.'   hmm getting messy
```
Let me simplify to a cleaner 8x12-ish sprite scaled? Alternative: draw with rects (not per-pixel art) — a chunky vector-ish character that reads well at 11x14. Honestly at 11x14 px, a simple 3-color blocky figure reads fine.

I'll do a moderate pixel-art approach with a helper that draws rows of color spans. Let me just carefully craft 11x14 art. I'll define palette chars:
- '.' transparent
- 'R' red (cap/shirt)
- 'S' skin
- 'H' dark brown (hair/mustache/shoes)
- 'B' blue (overalls)
- 'W' white (eyes/eye)
- 'K' black (outline/eye)
- 'Y' gold (buttons)

Small idle (11x14):
```
row0 : '...RRRR...'  -> count: 3 dots + 4 R + 3 dots = 10 ✗ need 11
```
Use '...RRRR....' = 3+4+4=11 ✓
```
row0 : '...RRRR....'
row1 : '..RRRRRR...'  2+6+3=11 ✓
row2 : '..RRRRRRR..'  2+7+2=11 ✓  (cap brim extends right)
row3 : '..HHSSSW...'  hmm
```
Let me think about facing right. Classic small Mario facing right:
- Cap with brim to the right.
- Hair at back-left, face in middle, nose/mustache to right.

rows:
```
0: '...RRRRR...'  → 3+5+3=11 ✓
1: '..RRRRRRR..'  → 2+7+2=11 ✓
2: '.HHHSSSS...'  → 1+3+4+3=11 ✓  (hair left, skin)
3: '.HHHSSSSS..'  → wait nose. 
```
Let me do:
```
2: '.HHHSSSS...'
3: 'HHHSSSSKS..'  → 3+4+1+... count: HHH(3)+SSSS(4)+K(1)+S(2)+..(2) = 12 ✗
```
I'll be less ambitious: 11x14 with 4 rows of head, 6 of body, 2 of feet, roughly.

Final small sprite (I'll accept slight abstraction):
```
'...RRRRR...'
'..RRRRRRRR.'
'..HHHSSSS..'
'.HHHSSSSS..'   1+3+5+2 = 11 ✓
'.HHHSSSSS..'   ✓
'.HHSKSSSS..'   hmm 1+2+1+1+4+... 
```
This is getting long. Let me instead define the character with a compact "shape list" per state using rect primitives, which is easier to get right and still looks good:

drawMario(p):
```
const s = big?2:1 scale factor? 
```
Better idea: define ONE pixel-art sprite at 12x16 (big) and draw small Mario as the same sprite squished? No.

Alternative approach: draw the character procedurally with rects, parameterized by pose:

```js
function drawGuy(x,y,w,h,pose,cols){
  // cap
  px(x+1,y, w-2,3, cols.cap);
  // brim
  px(x+(dir>0?w-3:0), y+2, 3,1, cols.cap);
  // face
  px(x+2,y+3,w-4,4, cols.skin);
  // hair back
  px(x+(dir>0?1:w-3),y+3,2,3, cols.hair);
  // eye
  px(x+(dir>0?w-4:3), y+4, 1,2, cols.ink);
  // mustache
  px(x+2,y+6,w-4,1, cols.hair);
  // body
  px(x+1,y+7,w-2, big?12:5, cols.shirt);
  // overalls
  px(x+2,y+9,w-4, big?8:3, cols.overall);
  // arms
  ...
  // legs
}
```
This gives a readable chunky character. With walk animation, legs alternate. Good enough and much easier to control. I'll go with procedural rects. It'll look like a stylized plumber — fine for a clone.

Actually, let me do proper pixel art but with a compact encoding: rows as strings, and I'll carefully count using a fixed width and verify mentally by construction: I'll write each row as concatenation of segments whose lengths I state. Too error-prone under time. Procedural rects it is — with care for detail (shading, cap, overalls, boots, arm swing) it'll look good.

Enemies similarly procedural: Goomba = brown mushroom shape (dome + body + feet + eyes), Koopa = green shell with rim + head + feet. Shell = dome only. Piranha = green stem + red lips + white teeth. Coin = ellipse with shine. All procedural.

### Level clear / castle
Castle: draw procedurally: brick-red block with battlements, door, window, flag on top.

### Overlays in canvas
- Title: sky gradient, ground, hills, clouds drifting, big title text drawn with a chunky font (Press Start 2P at large size, with drop shadow), a demo goomba walking, blinking "PRESS SPACE / ENTER". Also show "INSERT COIN" style. Plus a small "1 PLAYER" line.
- Ready: black-ish panel "WORLD 1-1  TIME 400  ×3 lives" — classic.
- Pause: dim + "PAUSED".
- Game over: "GAME OVER — PRESS ENTER".
- Clear: "COURSE CLEAR!" + score tally.
- Win: "THANK YOU FOR PLAYING" + total score + high score.

Canvas text with the pixel font: `ctx.font='8px "Press Start 2P", monospace'`.

### Screen shake
On damage/brick break: shake=6; camera offset random.

### localStorage high score.

Now, HTML/CSS chrome. Let me design:

Layout: 
- Top: marquee bar (dark plate) with title in Bungee, a red/amber accent, small "ARCADE CABINET MODEL 01" label, and a blinking LED.
- Main: grid with left panel (controls + keycaps), center screen (canvas in bezel), right panel (stats: score, high score, coins, deaths; bestiary; audio toggle).
- Below: sections — "HOW IT WORKS" / "SYSTEM READING" with a few cards describing physics, enemies, blocks — with scroll reveal.
- Footer.

Colors: 
- bg: #0d0b14 deep ink with radial glows (amber #ffb703, red #e63946, teal #2a9d8f) — but I don't want a big blobby gradient look; a subtle vignette + grid + scanlines reads better here.
- Use a "control panel" aesthetic: dark charcoal panels, warm cream text (#f2e9dc), amber accents, red accents, chunky borders, inset shadows, screws in corners.
- Typography: Bungee (display) + Space Grotesk? Space Grotesk feels a bit overused; let's use 'Chivo' or 'IBM Plex Sans'. I'll pick body: 'IBM Plex Sans' — readable, technical. Mono accents: 'IBM Plex Mono' for stats. Plus 'Press Start 2P' for canvas + tiny labels. That's 4 families... maybe drop Press Start 2P from HTML and only use in canvas. Fine: Bungee (display), IBM Plex Sans (body), IBM Plex Mono (data), Press Start 2P (canvas only). Acceptable.

Hmm, 4 font families is a lot of load. Use Bungee + IBM Plex Sans + IBM Plex Mono + Press Start 2P. It's fine (Google Fonts single request).

Let me write CSS with:
- CSS custom props
- ambient animated background: two layers — a slow-moving grid (background-position animation) and soft radial glows with slow pulse; plus noise via SVG? Keep light.
- keycap component with 3D shadow, `.on` state (glow amber, translateY).
- bezel with inner shadow + scanline overlay + subtle screen curvature via border-radius and vignette.
- responsive: at <1100px stack panels; touch controls appear at <760px or on touch.

Touch controls: a d-pad + A/B buttons below screen, mapping to same key state via pointer events.

Let me now write everything. I'll aim for correctness and completeness.

Detailed code writing:

```js
/* ---------- AUDIO ---------- */
let actx=null, muted=false, musicOn=true, musicTimer=null;
function initAudio(){ if(actx) return; actx=new (window.AudioContext||window.webkitAudioContext)(); masterGain=actx.createGain(); masterGain.gain.value=0.25; masterGain.connect(actx.destination); musicGain=... }
function tone(freq, dur, type='square', vol=0.2, slideTo=null, when=0){ ... }
function sfx(name){ switch... }
```

SFX list: jump (square up-slide), jumpBig, coin (two-note B5→E6), stomp, bump, blockBump, brickBreak (noise), powerUp (arpeggio up), powerDown, fireball (noise+down slide), die (descending), 1up, flag (descending arpeggio), clear (fanfare), pause, menu, shell kick.

Noise: create buffer of random samples.

Music scheduler:
```js
let step=0, nextTime=0;
function startMusic(track){ ... }
function schedule(){ while(nextTime < actx.currentTime + 0.2){ playStep(track, step, nextTime); step++; nextTime += stepDur; } }
setInterval(schedule, 40) // or use rAF
```
I'll drive scheduling from the render loop when audio ready.

Keep music volume low (0.05-0.08) and provide toggle.

Now let me write the level builder and defs concretely.

```js
const THEMES = {
 overworld:{ sky:['#5c94fc','#8ab6ff'], ... },
 underground:{...},
 sky:{...}
};
```
Actually I'll define palettes per theme with keys used by tile draw functions:
```
{ name, skyTop, skyBot, groundTop:'#e07c3c'?? }
```
Classic overworld ground is orange-brown with dark speckles. Let's do:
overworld: ground base '#c8541e'? Classic: '#e39d4f' tan with '#000' outline. I'll use warm tan '#d97b3f', dark '#7a3a16', grass top '#43b048'? Classic SMB1 has no grass. But a clone can have grass — looks nicer. Let's add a green top for overworld.

Palettes:
- overworld: skyTop '#3a7ae8', skyBot '#8fc6ff', dirt '#c9713b', dirtDark '#8a4520', dirtLight '#e8a06a', grass '#3fa93f', grassDark '#2b7a33', brick '#c9642e'/'#8f3f16', stone '#9a9a9a', pipe '#2fa84f'/'#1c7034'/'#7ce38b', platform '#b06a34'.
- underground: sky '#0b1024' bg, dirt teal '#1f7a8c'/'#0f4a58'/'#3fb8c8', bricks cyan, stone gray-blue.
- sky (dusk): skyTop '#2b1b4e' → '#f0714f' horizon, ground purple-gray, platforms amber.

Nice variety.

Tile draw functions take (px,py,tileId,theme,animFrame).

Let me write drawTile:

```js
function drawTile(x,y,id,th){
  switch(id){
   case 1: // ground
     ctx.fillStyle=th.dirt; ctx.fillRect(x,y,16,16);
     // speckles
     ctx.fillStyle=th.dirtD; 
     // pattern based on (x*7+y*13)%...
     if(tileAbove empty) grass top
     ...
   case 3: brick: fill th.brick; mortar lines; highlight
   case 4: q: animated gold block with '?' 
   case 5: used: gray with rivets
   case 6: coin tile
   case 7..10: pipe pieces
   case 11: platform
   case 12: pole (thin vertical line)
   case 14: rock
   case 15: stair
  }
}
```

For performance: only draw visible tiles. 256x224 → 17x15 tiles ≈ 255 tiles/frame, fine.

Coin tile animation: width oscillates.

Question block '?' — draw with small rects forming a question mark, or use ctx.fillText with pixel font. Using fillText with 'Press Start 2P' at 10px is easy and looks great. But font may not be loaded initially; fallback fine. I'll draw '?' via fillText for q blocks. Also HUD text.

Let me handle font loading: `document.fonts.load('8px "Press Start 2P"').then(()=>fontsReady=true)`.

Now, camera & rendering pipeline:

```js
function render(){
  ctx.save();
  ctx.setTransform(1,0,0,1,0,0);
  drawBackground();
  const sx = shake? Math.round((Math.random()-0.5)*shake):0;
  ctx.translate(-Math.round(cam.x)+sx, -Math.round(cam.y)+sy);
  drawTiles(); drawEntities(); drawPlayer();
  ctx.restore();
  drawHUD(); drawOverlays();
}
```

Background drawing with parallax: hills at 0.4x, clouds at 0.2x, bushes at 0.6x. For underground: solid dark + wall pattern. For sky: gradient + stars + moon + distant towers.

Let me write drawBackground(theme):
- overworld: gradient sky; sun; 3 hill shapes (drawn as arcs/rects) at parallax 0.3; bushes at 0.55; clouds at 0.15 drifting with time.
- underground: fill '#08101f'; draw faint brick pattern on the border? Just fill dark; add subtle vertical stripes.
- sky: gradient dusk; stars (fixed positions with twinkle); big moon; distant castle silhouettes parallax.

Good.

Now let me write the whole file. I'll be careful and complete.

Key code sections:
1. HTML head/styles
2. Body markup
3. JS: constants, input, audio, level defs, builder, entities, physics, update, render, states, UI wiring.

Let me write the level defs concretely with the feature DSL.

```js
const LEVELS=[
 {
  id:'1-1', theme:'overworld', w:214, time:400,
  ground:[[0,68],[71,152],[155,213]],
  f:[
    ['q',14,9,'coin'],
    ['b',18,9,1],['b',19,9,1],['q',20,9,'power'],['b',21,9,1],['b',22,9,1],
    ['b',18,5,1],['b',19,5,1],['b',20,5,1],['q',21,5,'life'],['b',22,5,1],
    ['c',25,8,4],
    ['pipe',30,2],
    ['goomba',34],
    ['pipe',40,3,'piranha'],
    ['goomba',44],['goomba',46],
    ['b',48,9,1],['b',49,9,1],['b',50,9,1],['q',51,9,'power'],['b',52,9,1],['b',53,9,1],
    ['pipe',58,4],
    ['c',69,9,2],
    ['b',74,9,1],['b',75,9,1],['q',76,9,'coin'],['b',77,9,1],
    ['koopa',82],
    ['plat',84,6,5],['c',84,5,5],
    ['q',92,9,'flower'],
    ['stair',96,4,1],['stair',102,4,-1],
    ['b',108,5,7],['c',108,4,7],
    ['goomba',110],['goomba',111],
    ['koopa',118],
    ['pipe',122,2],
    ['pipe',130,4,'piranha'],
    ['q',136,9,'coin'],['q',137,9,'power'],
    ['c',141,9,5],
    ['goomba',147],['goomba',148],
    ['stair',156,4,1],
    ['flag',166],
    ['castle',172],
  ]
 },
 ...
]
```

Wait: 'b',108,5,7 means bricks at y=5 from x=108 len 7. But I also need support blocks? Floating brick row is fine.

Note: stair at 96 h=4 dir 1 → columns 96..99 heights 1..4 (blocks from row 12 up to 12-h+1). And dir -1 descending at 102..105 heights 4..1. Need to ensure the top of stairs doesn't conflict with bricks.

Also 'stair',156,4,1 → 156..159.

Flag at 166: pole rows 3..12, base at row 12? Ground at 13. Pole from y=3 to y=12 (10 tiles). Trigger when player x+w >= poleX*16+6.

Castle at 172 (width 5, height 5 drawn above ground).

Level end: clamp player x to level width.

Also need enemies on top of stairs? fine.

**Level 2** underground w=150:
```
ground:[[0,54],[58,94],[98,149]]  // pits 55-57, 95-97
ceiling: rows 0,1 all rock (add feature ['ceil',0,150])
f:[
 ['rock',0,0,149]  // ceiling rows 0 and 1
 ['b',8,9,5],['q',10,9,'coin'],
 ['c',8,8,5],
 ['pipe',18,2],
 ['q',22,5,'flower'],['b',23,5,4],
 ['c',26,11,6],
 ['b',26,4,9],['q',30,4,'coin'],
 ['goomba',36],['goomba',38],['goomba',40],
 ['b',44,9,4],['c',44,8,4],
 ['plat',54,9,5],   // bridge over pit 55-57? plat at y=9 from x=54 len 5 covers 54..58
 ['c',55,8,3],
 ['b',60,9,7],['b',62,5,3],  // structure
 ['koopa',70],
 ['c',72,11,7],
 ['rock',80,9,1],['rock',80,8,1],['rock',80,10,1],['rock',80,11,1], // pillar
 ['b',84,9,7],['q',87,9,'power'],
 ['plat',94,8,6],
 ['c',95,7,3],
 ['goomba',100],['goomba',102],['koopa',106],
 ['c',108,5,7],
 ['b',110,9,7],['q',113,9,'coin'],
 ['stair',120,5,1],
 ['flag',132],['castle',138],
]
```
Underground with castle is odd but fine. Maybe skip castle in 2 and 3? I'll draw castle only if defined.

For underground, ceiling rows 0-1 across whole level; also side walls.

**Level 3** sky w=160, theme 'sky':
```
ground:[[0,24],[46,64],[100,159]]
f:[
 ['pipe',14,2],
 ['goomba',20],
 ['plat',26,10,3],   // floating platforms across gap 25-45
 ['plat',32,8,3],
 ['c',26,9,3],['c',32,7,3],
 ['mplat',38,10,'y',34,6],  // moving platform vertical
 ['plat',46,10,4]? 
 ...
]
```
Let me design level 3 more carefully as a sky level with platform chains:

- Ground [0,24] start area with a couple goombas and a pipe.
- Gap 25..45: platforms at y=10: [26,28], [31,33]; moving platform vertical at x=37 between y=6..11; platform [41,44] y=9 with coins.
- Ground [46,64]: koopas, bricks, q blocks.
- Gap 65..99: big gap crossed by moving horizontal platform (x 66..80 range) at y=10; plus static platform [74,76] y=6 with coins; another platform [84,88] y=8.
- Ground [100,159]: enemies, brick fortress, stairs, flag at 140, castle 146.

Moving platform defs: ['mplat', x, y, w, axis, range, speed].

Let me define: {t:'mplat', x, y, w:32, h:8, axis:'x'|'y', a: start bound, b: end bound, sp:0.6}.

Implementation: pos oscillates between a and b using dir.

Player riding: store player.ride reference; at start of update, if riding, apply platform delta.

Simpler: compute platform dx/dy each frame; if player.ride===plat, player.x+=dx, player.y+=dy then re-resolve.

I'll implement: update mplates first, storing dx,dy. Then for player: if(ride) {x+=dx; y+=dy}. Then normal physics; then check landing on mplates.

OK.

Now let me write the code. Also need "hurry" state when time<100: increase music tempo? Just HUD blink + faster sfx. I'll add a hurry flag that changes music tempo slightly and blinks the timer.

Let me write out the final file now, carefully.

Also: pause on window blur.

Let me write the HUD:
```
MARIO  000000    coins x 00    WORLD 1-1    TIME 400
```
Plus lives with a small head icon at bottom-left? Classic shows lives on the level intro card. I'll show "×3" with a small mario head icon in HUD top-right area... Layout: 
Row1: "MARIO 000000" (x=8), coin icon + "×00" (x=112), "WORLD 1-1" (x=150), "TIME 400" (x=200).
Lives: draw at bottom-left corner above ground? Put lives in HUD too: "×3" with head at x=8 row2? Classic has 4 items. I'll do:
- x=10: "SCORE 000000"
- x=100: coin + x00
- x=150: "WORLD 1-1"
- x=200: "TIME 399"
- Lives drawn as small head icons at bottom-left of screen with "×3" — put at y=VH-14 with translucent plate. Good.

Now write everything.

One more: the "ready" card shows "WORLD 1-1 / ×  3".

Death handling: player dies → state 'dying' with animation (vy=-6, no collision, falls off) for ~90 frames → respawn at start (or checkpoint? none) → lives-- → if 0 gameover else 'ready'.

Big→small: if power>0 and hit: power=0, inv=90, play powerDown, no death.

Star: 600 frames invincible, kill enemies on touch, rainbow palette flicker.

Let me write the code for real now. I'll produce the final answer as one HTML file.

Regarding CSS: I'll write a decent amount but keep it organized.

Let me draft the HTML structure:

```html
<div class="ambient"><div class="grid"></div><div class="glow g1"></div><div class="glow g2"></div><div class="glow g3"></div></div>

<header class="marquee">
  <div class="bulbs"></div>
  <div class="marquee-inner">
    <div class="badge">CAB-01</div>
    <h1 class="title"><span class="t-super">SUPER</span> <span class="t-pixel">PIXEL</span> <span class="t-bros">BROS.</span></h1>
    <p class="tagline">A hand-built 2D platformer engine — 60 fps, zero dependencies, one file.</p>
    <div class="marquee-meta">... chips: PHYSICS / TILES / ENEMIES / POWER-UPS / SOUNDTRACK</div>
  </div>
</header>

<main class="deck">
  <aside class="panel controls">...</aside>
  <section class="cabinet">
     <div class="bezel">
        <canvas id="screen" width="256" height="224"></canvas>
        <div class="crt"></div>
        <div class="glare"></div>
     </div>
     <div class="cab-strip">
        <button id="btnStart">START</button> <button id="btnMute">SOUND ON</button> <button id="btnRestart">RESTART</button>
        <span class="led"></span>
     </div>
     <div class="touchpad">...</div>
  </section>
  <aside class="panel stats">...</aside>
</main>

<section class="lower">
  cards: bestiary, block guide, tech notes
</section>
<footer>...</footer>
```

The keycaps in the controls panel get data-key attributes and light up.

Stats panel: SCORE, HI-SCORE, COINS, LIVES, WORLD, TIME — updated live from game state (nice "alive" element).

Bestiary cards with mini SVG icons and hover lift.

Let me write the JS to update the DOM stats each ~100ms.

Also scroll reveal via IntersectionObserver.

Now, writing the code. Let me be thorough but efficient.

Canvas size: 256x224. CSS: width 100%, aspect-ratio 8/7, image-rendering pixelated.

Let me write the tile drawing with theme objects.

```js
const TH={
 overworld:{
  skyA:'#2c6cf0', skyB:'#8ec8ff',
  dirt:'#d0763a', dirtD:'#8f4520', dirtL:'#efa874', grass:'#3fae4a', grassD:'#207a2f',
  brick:'#cf6a30', brickD:'#7c3a15', brickL:'#f0a468',
  stone:'#a8a8a8', stoneD:'#5f5f5f', stoneL:'#e2e2e2',
  pipe:'#2ba24c', pipeD:'#166b31', pipeL:'#79e08c',
  wood:'#b5722f', woodD:'#6d3f16',
  hill:'#2f9e46', hillD:'#1d6f31', bush:'#37b34a',
  cloud:'#ffffff', cloudS:'#dfeaf6',
  used:'#8d8d8d', usedD:'#4a4a4a',
  coin:'#ffcf3f', coinD:'#c98a15',
  dark:'#1a1024'
 },
 underground:{ skyA:'#050a18', skyB:'#0a1430', dirt:'#1f8fa0', dirtD:'#0d4a58', dirtL:'#63d6e6', grass:'#39c9c0', grassD:'#127a78', brick:'#1f7f96', brickD:'#0b3d4c', brickL:'#5fd0e2', stone:'#7f8aa0', ... pipe:'#2ba24c'...},
 sky:{ skyA:'#241a4d', skyB:'#ff8f5a', dirt:'#6b5a8f', dirtD:'#3a2f57', dirtL:'#a394c9', grass:'#8f6fd8', ... }
}
```

I'll fill in reasonable values.

Let me now write the final code. I'll write it in one go, mentally checking syntax.

Important details to not forget:
- `ctx.imageSmoothingEnabled=false`
- Prevent scrolling with arrow keys/space: e.preventDefault() for game keys.
- Focus: canvas container tabindex? Use window listeners.
- Start: any key on title starts.

Let me write.

```js
/* ================= AUDIO ================= */
let AC=null, master=null, musicG=null, sfxG=null, noiseBuf=null;
function audioInit(){
  if(AC) return;
  AC = new (window.AudioContext||window.webkitAudioContext)();
  master=AC.createGain(); master.gain.value=0.7; master.connect(AC.destination);
  sfxG=AC.createGain(); sfxG.gain.value=0.5; sfxG.connect(master);
  musicG=AC.createGain(); musicG.gain.value=0.16; musicG.connect(master);
  noiseBuf=AC.createBuffer(1, AC.sampleRate*0.3, AC.sampleRate);
  const d=noiseBuf.getChannelData(0); for(let i=0;i<d.length;i++) d[i]=Math.random()*2-1;
}
function beep({f=440,f2=null,d=0.12,type='square',v=0.3,when=0,dest=sfxG}){
  if(!AC||muted) return;
  const t0=AC.currentTime+when;
  const o=AC.createOscillator(); o.type=type; o.frequency.setValueAtTime(f,t0);
  if(f2) o.frequency.exponentialRampToValueAtTime(Math.max(20,f2), t0+d);
  const g=AC.createGain(); g.gain.setValueAtTime(0,t0); g.gain.linearRampToValueAtTime(v,t0+0.008); g.gain.exponentialRampToValueAtTime(0.0001,t0+d);
  o.connect(g); g.connect(dest); o.start(t0); o.stop(t0+d+0.02);
}
function noise({d=0.15,v=0.3,when=0,f=1200,q=1}){...}
```

sfx switch with names.

Music: patterns per theme.

```js
const TRACKS={
 overworld:{bpm:150, lead:[...32...], bass:[...32...], leadType:'square', bassType:'triangle'},
 underground:{bpm:132, ...},
 sky:{bpm:140,...}
};
let mTrack=null, mStep=0, mNext=0;
function setTrack(name){ if(mTrack===name) return; mTrack=name; mStep=0; mNext=AC?AC.currentTime+0.05:0; }
function musicTick(){
  if(!AC||muted||!mTrack||paused) return;
  const tr=TRACKS[mTrack]; const spb=60/tr.bpm/2; // eighth
  while(mNext < AC.currentTime+0.15){
    const i=mStep%32;
    const l=tr.lead[i], b=tr.bass[i];
    if(l) noteAt(l, mNext, spb*0.9, tr.leadType||'square', 0.18);
    if(b) noteAt(b, mNext, spb*0.95, tr.bassType||'triangle', 0.22);
    if(tr.drum && tr.drum[i]) drumAt(tr.drum[i], mNext);
    mStep++; mNext+=spb;
  }
}
function noteAt(m,t,dur,type,v){ const f=440*Math.pow(2,(m-69)/12); ... }
```

Drums: noise hat / kick sine. Keep simple: skip drums or add hat via noise.

I'll add a simple hat/kick pattern for energy.

Now the game code. Let me write it fully.

I need to be careful with the `solid()` function bounds: out of range x → solid (walls at level edges), y<0 → not solid (except ceiling?), y>=rows → not solid (pit).

```js
function tileAt(tx,ty){ if(tx<0||tx>=level.w) return 1; if(ty<0||ty>=ROWS) return 0; return level.grid[ty][tx]; }
function solid(tx,ty){ const t=tileAt(tx,ty); return SOLID.has(t); }
```
SOLID = new Set([1,2,3,4,5,7,8,9,10,11,14,15]).

Wait id 11 is platform (wood) — solid. And 12 pole non-solid, 6 coin non-solid.

Hmm I assigned 11 = PLATFORM and also used 11 in SOLID list. Let me finalize ids:

```
0 EMPTY
1 GROUND
2 STONE
3 BRICK
4 QBLOCK
5 USED
6 COIN
7 PIPE_TL
8 PIPE_TR
9 PIPE_BL
10 PIPE_BR
11 PLATFORM
12 POLE
13 ROCK
14 STAIR
```
SOLID: 1,2,3,4,5,7,8,9,10,11,13,14.

Bumpable: 3 (brick), 4 (q). Others bump-animate? no.

Now write drawTile for each.

For the pipe: TL tile has the wide lip; TR likewise. Body tiles align under. Draw:
- PIPE_TL: fill pipe color x..x+16; lip: fillRect(x, y, 16, 6) with left highlight column at x+1..x+2, dark at right edge; and below lip, body continues.
Actually pipe top tile: draw the rim (a 16x6 bar spanning the pipe width, slightly overhanging — overhang is complex across tiles; I'll just make the rim within the tile). Then the rest of the tile is body.
- PIPE_TR: mirror.
- PIPE_BL: body with highlight at x+2, dark at x+13.
- PIPE_BR: mirror.

Good enough.

Let me write the code for the flag entity: drawn as a flag triangle on the pole at height that animates down at clear.

Now, writing final code. Let me produce it.

For the level clear sequence:
```
state 'flag': player.state='flag'; slide: y += 1.6 until bottom reaches ground row; then wait 20 frames; then 'walk': player auto-walks right at 1.2 for 90 frames or until reaching castle x; then 'clear' → show overlay, tally bonus (time*50), state 'levelclear'.
```
Tally: animate time→score conversion quickly (add 1 time unit → 50 score per frame until 0).

Then press space → next level or win.

I'll implement tally as a sub-state with timer.

Let me simplify: on flag touch: compute poleScore by height, add time bonus instantly with a fanfare, show "COURSE CLEAR!" overlay with stats, then Enter → next level.

Fine — but the animated tally is cooler. I'll do: state 'clear' with tally counter draining time into score at 50/frame. Show overlay text. When time hits 0, wait for input.

Let me code it.

Now writing for real. I'll produce the complete file.

Also need `resetLevel(index)`, `startGame()`, `nextLevel()`, `killPlayer()`, `respawn()`.

Let me write the entity update functions.

Enemy definitions:

```js
function spawnEnemy(type,x,y){
  if(type==='goomba') return {t:'goomba',x:x*16+1,y:16*13-13,w:12,h:13,vx:-0.45,vy:0,dir:-1,dead:0,anim:0};
  if(type==='koopa') return {t:'koopa',x:x*16+1,y:16*13-22,w:12,h:22,vx:-0.4,vy:0,dir:-1,dead:0,anim:0};
  if(type==='piranha') return {t:'piranha',x:x*16+2,y:...,w:12,h:24,phase:0,up:0};
  if(type==='fly') // paratroopa: koopa with wings that bounces? Let's add 'hop' koopa that hops (vy=-3 on ground) — adds variety in level 3.
}
```
Add 'hopper' (koopa that hops) for level 3. And 'spiny'? skip.

Enemy tile collision:
```js
function enemyPhysics(e){
  e.vy=Math.min(e.vy+GRAV,MAXFALL);
  e.y+=e.vy; let onG=false;
  // Y collide
  ...
  e.x+=e.vx; if wall → e.vx=-e.vx, dir*=-1
}
```
For turn at ledge: if onG and !solid ahead foot → flip.

Shell: same but h=12, and if vx===0 idle.

Enemy vs shell: when shell overlaps another enemy → kill with chain score.

Score chain: `chain` counter reset when player touches ground? Classic resets on enemy death by different means. I'll keep a `chainCount` reset when player lands... simpler: shell keeps `chain` property; each kill increments and awards 100*chain (capped 8 → 1-up at 8).

Kill enemy: flip (vy=-4, vx stays, dead=true, sprite flipped, no collision, removed offscreen).

Squash goomba: state flat, timer 24.

Now player-enemy interaction:

```js
for(const e of ents){
  if(e.dead||e.noHit) continue;
  if(!aabb(player,e)) continue;
  if(player.star){ killEnemy(e,'star'); continue; }
  if(e.t==='piranha'){ hurt(); continue; }
  if(e.t==='shell'){
     if(player.vy>0 && player.y+player.h - e.y < 10){ e.vy=3.2; if(e.vx!==0){ e.vx=0; e.stopped=true; bounce(); } else { kick } }
     ...
  }
}
```
Let me define shell behavior:
- shell entity state: 'idle' (vx=0) or 'moving' (vx=±3.6).
- Player stomps moving shell → stops it (idle), bounce player.
- Player stomps idle shell → stays idle, bounce.
- Player touches idle shell from side → kick: vx = ±3.6 based on player side, shell.moving=true, and set shell.hurtTimer=8 so it doesn't immediately hurt player.
- Player touches moving shell from side → hurt.

Implement with e.kind='shell', e.moving.

Koopa stomp → convert to shell: replace entity type to 'shell', h=12, y adjust, vx=0, moving=false, wake timer.

OK, and fireball kills.

Let me write hurt():
```js
function hurt(){ if(player.inv>0||player.star>0||game.state!=='play') return; if(player.power>0){ player.power=0; player.inv=100; sfx('hurt'); resizePlayer(); shake=5; } else die(); }
```
resizePlayer: when shrinking, keep y (feet fixed): y += 12. When growing: y -= 12 (check ceiling: if solid above, don't grow / or push). I'll check: if growing and solid above head → stay small but give points? Simpler: grow anyway.

die(): state 'dying', player.dying timer, vy=-6, vx=0, no collision. After 100 frames → lives--, if lives<=0 → 'gameover' else respawn.

Now the render of player states: idle, walk cycle (anim from frame count), jump, skid (facing flip while moving opposite), crouch, dead, flag, pipe.

Let me write drawPlayer:

```js
function drawPlayer(){
  const p=player; const big=p.power>0;
  const w=p.w, h=p.h;
  const X=Math.round(p.x), Y=Math.round(p.y);
  const flip=p.dir<0;
  ctx.save();
  if(flip){ ctx.translate(X+w,0); ctx.scale(-1,1); ctx.translate(-X,0);} // mirror around center
  ...draw facing right...
  ctx.restore();
}
```
Then a helper `R(x,y,w,h,c)` drawing at absolute coords in the unflipped space.

Colors: cap/shirt red (or white when fire), skin #f0b088, hair #5a2d0c, overalls blue (fire: white), shoes #6b3a12, buttons gold.

Fire palette: shirt white, overalls red.

Star: cycle palette by frame.

Let me define the body drawing:

```js
function drawGuy(X,Y,w,h,pose,C){
  // pose: 'idle','walk1','walk2','walk3','jump','skid','crouch','dead','swim'
  const big = h>20;
  const capH = 4;
  // head block
  const hy = Y + (big?7:3);
  // cap
  R(X+1, Y, w-1, 4, C.cap);
  R(X+(big?0:0), Y+2, w, 2, C.cap); // brim
  ...
}
```
Hmm, small (11x14) leaves: cap 4, face 4, body 4, legs 2. Big (11x26): cap 5, face 6, torso 8, legs 7.

Let me write two separate draw functions for clarity: drawSmall and drawBig, each with pose adjustments. That's more code but clearer. I'll write one function with proportional layout using fractions of h. Let's do:

```
const u = h/14 (unit) for small =1; big h=26 → u=1.857
```
Non-integer pixel positions blur the pixel look. Better: define layouts explicitly.

I'll write:

```js
function drawMario(X,Y,big,pose,C,dir){
  if(!big){
    // 11x14
    // cap
    R(2,0,6,2,C.cap); R(1,2,8,1,C.cap); R(8,2,3,1,C.cap); // brim to right
    // face
    R(2,3,5,4,C.skin); R(1,3,1,3,C.hair); R(7,4,1,2,C.skin);
    R(6,4,1,1,C.ink); // eye
    R(2,6,5,1,C.hair); // mustache
    // body
    R(1,7,9,4,C.shirt); R(2,8,7,3,C.overall); R(3,7,1,1,C.btn); R(7,7,1,1,C.btn);
    // arms
    R(0,7,1,3,C.shirt); R(10,7,1,3,C.shirt);
    // legs
    if(pose==='jump'){ R(1,11,3,3,C.overall); R(7,11,3,2,C.overall); R(0,13,4,1,C.shoe); R(7,12,4,1,C.shoe);}
    else if(pose.startsWith('walk')){ ... }
    else { R(2,11,3,3,C.overall); R(6,11,3,3,C.overall); R(1,13,4,1,C.shoe); R(6,13,4,1,C.shoe); }
  } else { ... 11x26 ... }
}
```
Where R(dx,dy,w,h,c) = ctx.fillRect(X+dx, Y+dy, w, h, c). Good — offsets relative.

Big (11x26): cap rows 0-4, face 5-10, torso 11-19, legs 20-25.

I'll write it out.

Enemies drawing similarly with relative rects.

Goomba (12x13): dome rows 0-6 brown, face rows 3-6 with eyes white/black, body rows 7-10 dark, feet rows 11-12 (two feet, animate swap).

Koopa (12x22): head (green, rows 2-8 on the right side facing dir), shell (rows 6-16, green/olive with hex pattern), feet rows 17-22.

Shell (12x12): dome with rim.

Piranha (12x24): stem green rows 8-24, head rows 0-10 red with white teeth.

Item mushroom (16x16): red cap with white spots + tan stem; flower: white/orange petals + center; star: yellow star with eyes; 1up: green cap.

Fireball: orange/yellow circle 6x6 with flicker.

Coin pop: spinning coin rising.

OK. Let me finally write the whole thing. I'll now compose the answer.

For DOM stat updates, I'll have `updateHUD()` called each render (throttled by frame%6).

Touch controls: buttons with pointerdown/up setting keys state.

Let me write the CSS now (concise but rich):

```css
:root{
 --ink:#0b0a12; --panel:#171523; --panel2:#1f1c2e; --line:#312c46;
 --cream:#f4ece0; --dim:#9c93b5; --amber:#ffc245; --red:#ff4d4d; --teal:#3fd6c4; --blue:#5b8cff;
}
body{background:var(--ink); color:var(--cream); font-family:'IBM Plex Sans',system-ui,sans-serif;}
```

Ambient: fixed div with radial gradients + animated grid lines (repeating-linear-gradient with background-position animation).

Marquee: big Bungee title with layered text-shadow (offset red/teal) — a "print misregistration" effect. Strong contrast: 'SUPER' in cream, 'PIXEL' in amber, 'BROS.' outlined.

Panels: dark with 1px border, inset highlight, corner screws (::before dots).

Keycaps: 
```css
.key{display:inline-flex;min-width:34px;height:34px;align-items:center;justify-content:center;border-radius:6px;background:linear-gradient(#2a2540,#191527);border:1px solid #3b3555;box-shadow:0 3px 0 #0d0b16, inset 0 1px 0 #4a4268; font-family:'IBM Plex Mono';font-size:11px;transition:transform .08s, box-shadow .12s, background .12s}
.key.on{transform:translateY(3px); background:linear-gradient(#ffd76e,#f0a41f); color:#20180a; box-shadow:0 0 0 #000, 0 0 18px rgba(255,194,69,.55)}
```

Canvas bezel: black plate, rounded, inner shadow, scanlines overlay (repeating-linear-gradient rgba black), radial vignette, subtle glare gradient.

Buttons: chunky with bottom shadow, hover lift.

Bestiary cards: grid of 4, each with SVG icon, name, description; hover: translateY(-4px), border color amber, icon scale.

Scroll reveal: .reveal{opacity:0;transform:translateY(18px)} .reveal.in{opacity:1;transform:none;transition:.6s cubic-bezier(.2,.8,.2,1)}.

Responsive: grid-template-columns: 260px minmax(0,1fr) 260px; below 1100 → single column with screen first.

OK writing final answer now. Let me carefully produce the code.

One more consideration: the game must actually work. Let me trace key logic.

Player update:

```js
function updatePlayer(){
  const p=player;
  // timers
  if(p.inv>0)p.inv--;
  if(p.star>0)p.star--;
  // input
  let ax=0;
  if(keys.left) ax-=1; if(keys.right) ax+=1;
  const wantCrouch = p.power>0 && keys.down && p.onGround;
  p.crouch=wantCrouch;
  const run = keys.run?MAX_RUN:MAX_WALK;
  if(p.crouch){ /* no horizontal */ }
  else if(ax!==0){
    p.dir=ax;
    const a = (keys.run? RUN_ACC:ACC);
    p.vx += ax*a;
    if(Math.abs(p.vx)>run) p.vx = run*Math.sign(p.vx);
    p.skid = (Math.sign(p.vx)!==Math.sign(ax) && Math.abs(p.vx)>0.4 && p.onGround);
  } else {
    if(p.onGround){ p.vx *= (1-FRIC); if(Math.abs(p.vx)<0.06)p.vx=0; }
    p.skid=false;
  }
  // jump
  if(p.jbuf>0)p.jbuf--;
  if(p.coyote>0)p.coyote--;
  if(jumpPressed){ p.jbuf=8; jumpPressed=false; }
  if(p.jbuf>0 && (p.coyote>0)){ p.vy = -(JUMP + Math.abs(p.vx)*0.42); p.onGround=false; p.coyote=0; p.jbuf=0; p.jumping=true; sfx(p.power>0?'jumpBig':'jump'); }
  const g = (keys.jump && p.vy<0)? GRAV*0.55 : GRAV;
  p.vy += g; if(p.vy>MAXFALL)p.vy=MAXFALL;
  ...
}
```
Note: jumpPressed edge detection via keydown handler setting a flag.

Then move & collide:
```js
p.x+=p.vx; collideX(p);
p.y+=p.vy; collideY(p);
```
collideY for player: if vy<0 and hit → check bumped tiles; if vy>0 and hit → onGround=true, vy=0.

Also set p.coyote=6 when onGround.

Ride platform: after collideY, check mplates.

Order: I'll update mplates first (compute dx,dy), then if p.ride, add dx,dy to p.x,p.y before physics. Then set p.ride=null and re-detect landing.

Landing detection on mplate: after tile collide, for each mp: if p.x+p.w>mp.x+2 && p.x<mp.x+mp.w-2 && p.y+p.h>=mp.y && p.y+p.h<=mp.y+mp.h+8 && p.vy>=0 → snap.

Also enemies shouldn't use mplates (fine).

Also player must not fall through when platform moves down faster than gravity — acceptable.

collideY implementation:

```js
function collideY(e){
  e.onGround=false; e.bump=null;
  if(e.vy>0){
    const ty=Math.floor((e.y+e.h)/TILE);
    const x0=Math.floor((e.x+1)/TILE), x1=Math.floor((e.x+e.w-2)/TILE);
    for(let tx=x0;tx<=x1;tx++) if(solid(tx,ty)){ e.y=ty*TILE-e.h-0.001; e.vy=0; e.onGround=true; return; }
  } else if(e.vy<0){
    const ty=Math.floor(e.y/TILE);
    const x0=Math.floor((e.x+1)/TILE), x1=Math.floor((e.x+e.w-2)/TILE);
    let best=null;
    for(let tx=x0;tx<=x1;tx++) if(solid(tx,ty)) { if(!best || Math.abs((tx+0.5)*TILE-(e.x+e.w/2))<Math.abs((best+0.5)*TILE-(e.x+e.w/2))) best=tx; }
    if(best!==null){ e.y=(ty+1)*TILE+0.001; e.vy=0; e.bump={tx:best,ty}; }
  }
}
```
Careful: e.y+e.h when e.y is exactly at tile boundary... using floor((y+h)/TILE) with y+h = 208 → ty=13 → checks row 13 which is ground → lands at y=208-... wait e.h=14, y=194 → y+h=208 → ty=13 → solid → y = 13*16-14 = 194. Good, stable.

collideX:
```js
function collideX(e){
  e.hitWall=0;
  if(e.vx>0){
    const tx=Math.floor((e.x+e.w)/TILE);
    const y0=Math.floor((e.y+1)/TILE), y1=Math.floor((e.y+e.h-1)/TILE);
    for(let ty=y0;ty<=y1;ty++) if(solid(tx,ty)){ e.x=tx*TILE-e.w-0.001; e.vx=0; e.hitWall=1; return;}
  } else if(e.vx<0){
    const tx=Math.floor(e.x/TILE);
    ...
  }
}
```
Hmm e.x+e.w when e.x=100,w=11 → 111 → tx=6. If solid, x = 6*11... = 96-11=95. Good.

Edge case: when standing exactly flush against a wall, e.x+e.w = tx*16 exactly → floor gives tx which is the wall tile → would re-collide and set x back (same). vx>0 → set x = tx*16-w-0.001 → fine.

Now bumping: after collideY, if p.bump → bumpTile.

Also head-bump should also hit tiles that are 'COIN' (id 6)? No, coins are collected by overlap.

Coin tile collection: check overlap of player rect with coin tiles in the covered range:
```js
const x0=floor(p.x/16), x1=floor((p.x+p.w-1)/16), y0=floor(p.y/16), y1=floor((p.y+p.h-1)/16);
for tiles: if grid===6 → set 0, coin++.
```

Now bumpTile:
```js
function bumpTile(tx,ty){
  const t=tileAt(tx,ty);
  if(t===4){
    const key=ty*level.w+tx; const item=level.items[key]||'coin';
    setTile(tx,ty,5); bumps.push({tx,ty,t:14});
    if(item==='coin'){ addCoin(); popCoin(tx,ty); sfx('coin'); }
    else { spawnItem(tx,ty,item); sfx('appear'); }
    killEnemiesOn(tx,ty);
  } else if(t===3){
    if(player.power>0){ destroyBrick(tx,ty); sfx('brick'); killEnemiesOn(tx,ty);}
    else { bumps.push({tx,ty,t:12}); sfx('bump'); }
  } else { sfx('bump'); }
}
```
Also when a shell or enemy bumps? skip.

Bump rendering: when drawing tile at (tx,ty) if in bumps list with offset, draw at y - offset. Also push enemies above up.

killEnemiesOn: enemies whose bottom is at ty*16 and x within tile → kill (flip).

destroyBrick: set tile 0, spawn 4 shards, score 50.

spawnItem(tx,ty,kind): entity at x=tx*16, y=ty*16-16 with rise=16, kind. Update: rise>0 → y -= 0.5, rise--; vx for mushroom = 0.6 after rise; flower stays; star bounces.

Item pickup: overlap → apply.

powerUp: if kind==='mushroom' → power = max(1,power); if 'flower' → power=2; if 'life' → lives++; if 'star' → star=600.

Note: 'power' item resolves to mushroom or flower depending on current power: level.items stores 'power' → at spawn time decide: player.power>0 ? 'flower':'mushroom'.

Now the flag:
```js
if(game.state==='play' && player.x+player.w >= level.flagX*16+4 && level.flagX){ startClear(); }
```
startClear: compute heightScore from player.y relative to pole top; state='flag'; player.vx=0; player.vy=0; player.x = level.flagX*16 - player.w + 4; sfx('flag'); flag slide animation.

During 'flag' state: player.y += 1.5 until feet reach ground; then state='walkoff' timer; player walks right; when x > castleX*16+16 → state='clear' (tally).

If no castle, just after 60 frames.

Tally: while(time>0){ const d=Math.min(time, 3); time-=d; score+=d*50; } then done → 'levelclear' overlay awaiting input.

Then Enter: levelIndex++ → if >= LEVELS.length → 'win' else 'ready'.

Now the ready state: show card for 120 frames then 'play'. Reset time.

Game over: show; Enter → title.

Also add 'paused'.

Let me write the render for overlays with a helper `panel(x,y,w,h)` drawing a black rounded plate.

Text helper:
```js
function text(str,x,y,size=8,color='#fff',align='left'){ ctx.font=size+'px "Press Start 2P", monospace'; ctx.fillStyle=color; ctx.textAlign=align; ctx.textBaseline='top'; ctx.fillText(str,x,y); }
```
With shadow: draw offset black first.

Title screen: 
- background overworld theme with clouds animating
- ground strip
- big title "SUPER PIXEL BROS" — draw with pixel font at 24px? Press Start 2P at 24px is chunky. Width: 256px screen; "SUPER PIXEL" at 16px = 11 chars * 16 = 176px. OK: line1 "SUPER" 24px (5*24=120), line2 "PIXEL BROS" 16px (10*16=160). Good.
- blinking "PRESS ENTER / SPACE"
- "© 2024 HOME ARCADE" small
- a goomba walking across and a koopa
- high score display

Let me make the title screen look great with a logo plate: draw a red banner behind the title.

Now, DOM: also show FPS? nah.

Let me write the final code. Also handle `visibilitychange` → pause.

I think I'm ready. Let me write it all out.

Regarding the canvas font: I'll add `document.fonts.ready.then(()=>{})` and just draw; if font not ready, monospace fallback works.

Let me write the code for drawing background per theme.

```js
function drawBackground(){
  const th=TH[level.theme];
  const g=ctx.createLinearGradient(0,0,0,VH); g.addColorStop(0,th.skyA); g.addColorStop(1,th.skyB);
  ctx.fillStyle=g; ctx.fillRect(0,0,VW,VH);
  const t=game.frames;
  if(level.theme==='overworld'){
    // sun
    ctx.fillStyle='#ffe9a8'; ctx.fillRect(...) circle
    // hills
    for(let i=0;i<8;i++){ const hx=i*180 - (cam.x*0.35)%180... }
  }
}
```
Parallax: use modulo tiling: `for(let i=-1;i<VW/120+2;i++){ const x = i*140 - (cam.x*0.4)%140; drawHill(x, groundY) }`.

Clouds: `const cx = i*130 - (cam.x*0.2 + t*0.06)%130`.

For underground: fill dark; draw a subtle grid of rock blocks behind (parallax 0.5) — or just dark with vignette.

For sky: stars (deterministic pseudo-random), moon, distant spires.

Let me write helper `rnd(i)` = fract(sin(i*12.9898)*43758.5453).

OK writing now. Final answer time. I'll write carefully and completely.

Let me also double check the level 1 gap positions vs features: ground [[0,68],[71,152],[155,213]] → gaps at 69,70 and 153,154. Feature 'pipe',58,4 → occupies 58,59 rows 9..12. Fine. Coins at 69,70 y=9 (over gap) — reachable mid-jump. Good.

After gap, ground from 71. Bricks 74-77 y=9. Koopa at 82. plat 84 y=6 len 5 → x 84..88 at row 6. Coins at row 5 x 84..88.

q flower at 92 y=9. Stairs 96 h4 dir1: cols 96(h1),97(h2),98(h3),99(h4). Then stairs 102 h4 dir-1: cols 102(h4),103(h3),104(h2),105(h1). Hmm gap between 99 and 102 at top (rows 9..12 empty at 100,101) — fine, it's a plateau of 3 tiles at height 4? No: col 99 has height 4 (rows 9-12 filled), cols 100,101 have height 0, col 102 height 4. So there's a pit-ish dip of 2 tiles between two pyramids — that's fine, you can jump across.

Actually classic is: staircase up then immediately down. Let me make stairs down start at 100: stair 100 h4 dir-1 → cols 100(h4),101(h3),102(h2),103(h1). Then a flat run. Better.

Bricks 108-114 at y=5 with coins at y=4. Koopa at 118. Pipe 122 h2. Pipe 130 h4 piranha. q 136,137 y=9. Coins 141-145 y=9. Goombas 147,148. Gap 153,154. Stairs 156 h4 dir1 → 156..159. Flag at 166. Castle 172.

Wait — after the stairs up at 156-159 (height 4), the player needs to get down and continue to flag at ground level. Fine.

Level width 214; castle at 172 (5 wide) → 172-176. Then empty to 213. I'll add a solid wall at x=212-213 rows 0-12 to stop. Actually camera clamps at level width; player can wander right. Add 'wall' feature at 205.

Hmm, camera max = level.w*16 - VW = 214*16-256 = 3168. Fine.

Let me reduce level 1 width to 190 to keep it tighter: ground [[0,68],[71,152],[155,189]], castle 172-176, wall at 184. Let's set w=186 and add wall feature ['wall',182] → stone column rows 0..12 at x=182..185.

OK.

Level 2 w=150: ground [[0,54],[58,94],[98,149]]. Ceiling rows 0,1. Flag at 132, castle 138-142, wall 146.

Level 3 w=170: ground [[0,24],[46,64],[100,169]]. Flag 148, castle 154, wall 164.

Level 3 features:
```
['pipe',12,2],
['goomba',18],['goomba',21],
['plat',26,10,3],  // x26..28 y10
['c',26,9,3],
['plat',31,8,3],
['c',31,7,3],
['mplat',36,10,2,'y',6,11,0.7],   // moving vertical platform x=36 w=2 tiles
['plat',41,9,3],  // 41..43
['c',41,8,3],
// ground 46..64
['koopa',50],['b',52,9,3],['q',53,9,'power'],['b',54,9,1],
['c',52,8,3],
['pipe',58,3,'piranha'],
// gap 65..99
['mplat',66,10,3,'x',66,80,0.8],
['plat',74,6,3],
['c',74,5,3],
['plat',84,8,3],
['hopper',85],  // enemy on platform? place at 85 y=7
['mplat',90,10,2,'y',5,11,0.9],
['plat',95,11,3]? // near ground
// ground 100..169
['goomba',104],['goomba',106],
['b',110,9,5],['q',112,9,'coin'],
['c',110,8,5],
['koopa',118],
['b',122,5,4],['q',123,5,'flower'],
['pipe',128,4,'piranha'],
['goomba',134],['goomba',135],
['stair',138,5,1],
['flag',148],['castle',154],['wall',164]
```
Careful: hopper on platform at y=7 means y position = 7*16. I'll define enemy features with optional y: ['hopper',85,7].

Enemy default y = ground row (13). For platform enemies I'll pass y.

Let me define feature signatures:
- ['b', x, y, len] bricks
- ['q', x, y, item]
- ['c', x, y, len] coins
- ['s', x, y, len] stone
- ['pipe', x, h, extra]
- ['stair', x, h, dir]
- ['plat', x, y, len] wood platform
- ['rock', x, y, len] rock row (underground)
- ['ceil', y0, y1] full-width rock rows
- ['goomba'|'koopa'|'hopper', x, y?]
- ['piranha', x, y] (x = pipe left col, y = pipe top row) — or handled by pipe extra
- ['mplat', x, y, w, axis, a, b, sp]
- ['flag', x]
- ['castle', x]
- ['wall', x]

For piranha via pipe extra: ['pipe', x, h, 'piranha'] → spawn piranha at pipe top row.

Good. Now write buildLevel.

```js
function buildLevel(def){
  const g=[], items={};
  for(let y=0;y<ROWS;y++) g.push(new Array(def.w).fill(0));
  const setT=(x,y,v)=>{ if(x>=0&&x<def.w&&y>=0&&y<ROWS) g[y][x]=v; };
  const ents=[];
  for(const [a,b] of def.ground) for(let x=a;x<=b;x++){ setT(x,13,1); setT(x,14,1); }
  for(const f of def.f){
    switch(f[0]){
      case 'b': for(let i=0;i<(f[3]||1);i++) setT(f[1]+i,f[2],3); break;
      case 's': for(let i=0;i<(f[3]||1);i++) setT(f[1]+i,f[2],2); break;
      case 'rock': for(let i=0;i<(f[3]||1);i++) setT(f[1]+i,f[2],13); break;
      case 'ceil': for(let y=f[1];y<=f[2];y++) for(let x=0;x<def.w;x++){ setT(x,y,13);} break;
      case 'q': setT(f[1],f[2],4); items[f[2]*def.w+f[1]]=f[3]||'coin'; break;
      case 'c': for(let i=0;i<(f[3]||1);i++) setT(f[1]+i,f[2],6); break;
      case 'plat': for(let i=0;i<(f[3]||1);i++) setT(f[1]+i,f[2],11); break;
      case 'pipe': { const h=f[2], yt=13-h; setT(f[1],yt,7); setT(f[1]+1,yt,8); for(let y=yt+1;y<13;y++){ setT(f[1],y,9); setT(f[1]+1,y,10);} if(f[3]==='piranha') ents.push(mkPiranha(f[1],yt)); break; }
      case 'stair': { const dir=f[3]; for(let i=0;i<f[2];i++){ const col=f[1]+i; const hh=dir>0? i+1 : f[2]-i; for(let k=0;k<hh;k++) setT(col,12-k,14); } break; }
      case 'goomba': ents.push(mkEnemy('goomba',f[1],f[2])); break;
      ...
      case 'mplat': ents.push({t:'mplat',x:f[1]*16,y:f[2]*16,w:f[3]*16,h:8,axis:f[4],a:f[5]*16,b:f[6]*16,sp:f[7]||0.7,dir:1,dx:0,dy:0}); break;
      case 'flag': flagX=f[1]; for(let y=3;y<13;y++) setT(f[1],y,12); break;
      case 'castle': castleX=f[1]; break;
      case 'wall': for(let y=0;y<13;y++) for(let i=0;i<4;i++) setT(f[1]+i,y,2); break;
    }
  }
}
```
For stair dir -1: hh = f[2]-i gives heights h..1. Good.

mkEnemy(type, tx, ty): y row default 13 (ground top). For goomba: y = ty*16 - 13. For koopa: y = ty*16-22.

Now, note that enemies spawn at level start and respawn on level reload. Since the level grid mutates (bricks broken, coins taken), I rebuild the level on each respawn? Classic Mario keeps broken bricks within a life? Actually it resets the level state on death. Yes — SMB resets the level on death. I'll rebuild on respawn: simpler and consistent. But then re-collecting coins is fine.

Hmm, rebuilding on every death is fine and simple. Do it.

Now `level` object: {grid, items, w, theme, name, time, flagX, castleX}.

Let me write the code.

Also need to handle the case where the player spawns: x=3*16, y=11*16.

Camera: cam.x = clamp(player.x - 96, 0, level.w*16-VW); cam.x = max(cam.x, prevCamX)? For respawn reset to 0. I'll allow slight backward movement: no backtrack (classic). Set cam.x = Math.max(cam.x, target).

cam.y: target = clamp(player.y - 120, 0, ROWS*16-VH) → ROWS=15 → 240-224=16. Smooth lerp.

Alright, let me write the final code.

Also HUD "TIME" and hurry.

Let me write out everything now, then double-check a few functions.

For the DOM stat elements: score, hi, coins, lives, world, time, state.

I'll finalize now. Writing the answer.

One more: the `keys` object and touch. And `jumpPressed` edge.

Also prevent default on space to avoid page scroll and button re-trigger (buttons in DOM would capture space if focused — I'll blur buttons after click).

Let me write.

Final check on sizes: canvas 256x224 CSS scaled to ~700px wide → 2.7x. Pixelated. Good.

Write it.

# FILM-API: how to write a film for the three.js character engine

A film is one ES module in `engine/films/<name>.js` that exports `default async function film(ctx)` and returns `{ dur, frame(t) }`.
The page (`engine/index.html`, code in `engine/main.js`) loads it with the query `?viewer=1&film=<name>`, then offers
`window.DUR` (seconds), `window.ready`, and `window.frame(t)` which poses the scene at time `t` (seconds), renders and returns a JPEG data URL.
`render_farm.cjs` drives that, so every frame is a PURE FUNCTION OF t: no Date.now(), no Math.random() (use your own seeded function), no state carried between frames
(call `ctx.begin()` first in every frame: it resets the pose and the lights).
Working examples: `films/smoke.js` (4 s, smallest possible film), `films/paycut.js` (15 s: three people, a prop with a drawn face, 4 camera moves, DOF, a vertigo end shot).

## Skeleton
```js
export default async function film(ctx) {
  const { V, lerp, eio, clamp, face, place, idle, look, arm, Lw, FY, ZD, hips, yawTo, headC, cast } = ctx;
  const hero = ctx.character({ jacket:'#3d5a9c', jacket2:'#2d4478', details:['hoodie'], hat:'cap', hatCol:'#e43a2a', capBack:true });   // build ONCE, outside frame()
  return { dur: 15, frame(t) {
    ctx.begin('dim');                                   // 'dim' (cinematic default) | 'bright' | 'night'
    place(hero, 2.1, ZD - 0.55, 0, FY); idle(hero, t);   // x, z, yaw (radians), floor y
    face(hero, t < 2 ? 'calm' : 'wide');
    const u = eio(clamp(t / 4));                         // ease 0..1
    look(V(lerp(3.2, 2.3, u), 1.55, ZD + lerp(3.2, 1.4, u)), V(2.1, 1.5, ZD - 0.55), lerp(45, 34, u));   // camera pos, target, fov [, roll]
    ctx.end(t, { dof: [lerp(3.4, 1.5, u), 0.01], sunAt: V(2.1, 1, ZD) });                                // LAST call: depth of field [focusDistance, aperture], shadow follows sunAt
  } };
}
```

## What ctx gives you
| name | what |
|---|---|
| `V(x,y,z)`, `lerp(a,b,u)`, `clamp(x,0,1)`, `eio(u)` (ease in-out) | maths. Make more eases yourself (smootherstep `u*u*(3-2u)`). |
| `THREE`, `scene`, `camera`, `renderer`, `canvas`, `post`, `U` (grade uniforms), `sun`, `hemi`, `SUNDIR` | raw three.js access for custom props (canvas textures, meshes). Add objects once, outside `frame()`; set `.visible` inside it. |
| `character(opts)` | builds a NEW person (rig = Mixamo Xbot skeleton + our `stickrig.js`). Options below. Call in the film body, not in frame(). |
| `cast.thua, chief, ti, hoodie, vest, polo, extras[]` | the built-in cast: ready-made people (a boy in a red cap, a chief with a moustache and conical hat, a girl in yellow, hoodie/vest/polo outfits, 10 extras). Hide those you do not use (`c.root.visible=false`). |
| `place(c, x, z, ry=0, y)` | stand a person at (x,z) rotated ry (radians), feet at y (use `FY` = 0.4 office floor). Makes them visible. |
| `idle(c, t, clip='idle')` | breathing/standing clip sampled at time t. Other clips: any clip name in `Xbot.glb` (`SR.clipAt(c, clip, t)`), e.g. walk/run clips in the Mixamo set. |
| `face(c, mood)` | moods: `calm` (the deadpan default) `talk` `wide` `shout` `listen` `serious` `serioust` `laugh` `smug` `smugt` `flat` `pale` `palet` `squint` `grin`. Switch per time window. Check every mood at final size: worried vs angry is one brow. |
| `arm(c, 'Left'|'Right', worldTarget, hint?)` and `Lw(c, x, y, z)` | two-bone IK: put a hand at a point. `Lw` converts a point in the character's local space (x left/right, y up, z forward) to world. Typing: `arm(c,'Left',Lw(c,.16,.97+a,.52))`. |
| `hips(c, dy, fwd)` | lower/move the hips (sit down, slump). `waveArms`, `laughPose` for ready-made body acts. |
| `yawTo(x,z,tx,tz)` | angle for a person at (x,z) to face a point. `headC(c)` = world position of the head centre (put bubbles/labels there, aim the camera). |
| `look(pos, target, fov, roll=0)` | the camera. Heads sit ~2.2 m up in the cast scale: aim at `headC(c)` not at a guessed number. |
| `put(kit, name, x, z, ry=0, {k, y, noInk})` (async) | place a prop. Kits: `kenney` (141 glb: desks, computers, kitchen, TV, plants...), `kaykit` (53 gltf: furniture, beds, shelves, rugs, cactus...), `polyhaven` (only if downloaded; falls back to kenney). One scale per kit keeps proportions; `{k}` multiplies it, `{y}` lifts. Returns the object (rotate/move it inside frame for animation). Note: a model's origin can sit at a corner: measure it (below). |
| `O` | the set's object group (`O.children` has the furniture by name, e.g. `chairDesk`, `computerMouse`): hide/move things for your story. |
| `FY`, `Z`, `ZD` (= Z - 2.9: the desk row), `WW`, `HH` | floor height and set anchors. |
| `begin(look)`, `end(t, {dof:[d,a], sunAt})` | start/finish each frame (see skeleton). Grades: dim = exposure .42 sat 1.2 contrast 1.22 warm .07 vignette .55, warm sun #ffd29a + cool hemisphere; bright; night. |
| `Q` | the URL query as URLSearchParams (`&set=home`, `&light=bright`, `&chase=1`). |

## ctx.character options (all approved against reference frames; see engines/three3d/engine/main.js `base` for the defaults)
`jacket`, `jacket2` (body colours), `pattern: [kind, colour2]` (stripes hstripes pinstripe plaid dots zigzag vest), `details: [...]` (`hoodie` `buttons` `belt` `collar` `tie` `bow` `pocket` `sash` `vest`...), `tieCol`, `btn`, `beltCol`, `collarCol`, `style: 'tunic'`, `civil: true`, `knit`, hats: `hat: 'cap'|'nonla'|'boonie'|'beret'|'pith'` with `hatCol`, `capBack` (cap worn backwards), `moust`, `glasses`. Head and limbs follow the house defaults: white flat-shaded round head `headR .3`, dark-brown ink (`inkPx 4.5` screen pixels), pear body, noodle limbs `limbK .6`, white mittens. Differences between characters come from clothes and hats only (same head size).

## Reading numbers back (never guess positions)
`window.__dbg = () => ({ ... })` inside the film (see paycut.js: bounding boxes of props, head positions), then
`node render_farm.cjs --film myfilm --out ../work/x --eval "window.__dbg()" --at 3.5` prints them as JSON. Use this to place decals, aim the camera and avoid clipping.

## Rendering (all in engine/, software WebGL, no GPU needed)
```
node render_farm.cjs --film myfilm --stills 0.5,3,7 --out ../work/stills --w 540 --h 960     # LOOK at these first (Read the jpgs)
node render_farm.cjs --film myfilm --out ../work/frames --w 1080 --h 1920 --fps 30 --workers 2 [--fast 1]   # resumable: reruns skip existing frames
node bench.cjs "&film=myfilm" 540 960        # ms per frame at 7 times: measure BEFORE promising a duration
```
`--fast 1` = draft (no AO, no SMAA, 1024 shadows). `GPU=1` on a machine with a real GPU. Frames land as `f000001.jpg`. Then scripts/assemble.py joins frames + voice/music/sfx + captions into the mp4 (and QA).
The voice timings the engine reads for lip/gesture timing: `film/words.json` and `film/lines.json` (soundlab voice.py writes the same shape: copy them there). Fonts Anton + Inter Black are bundled in engine/film.

## Directing rules for a film file (house, from the approved skit)
Every shot has a size, an angle and a motivated move (establish crane-down 24-28 mm; hero low angle 38 mm slow push with shallow DOF; over-the-shoulder insert with a screen texture; ECU snap-zoom on the action; whip pan between reactions: hold, 0.28 s whip with slight roll, hold; dolly-zoom (camera pulls back while fov narrows so the face keeps its size: fov = 2*atan(halfHeight/dist)) with a dutch tilt on the "oh no"). Shots last 2-3.5 s. Set DOF per shot (focus distance close to the subject, aperture .006-.015). Every voice line has a matching action on screen; reactions land 0-3 frames BEFORE the word (use words.json times). Draw screens/faces on canvas textures (`THREE.CanvasTexture`, `MeshBasicMaterial({toneMapped:false})`) so props can have the same deadpan face as the people. Keep heads the brightest thing; frame luma ~100-130/255.

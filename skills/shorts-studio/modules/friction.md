# MODULE: friction (motion-graphics desktop app: what we keep from it)

## PURPOSE
Friction (friction.graphics, GPL-3.0, C++/Qt/Skia, based on enve) is a full desktop app for vector + raster animation with a timeline, expressions and shader effects. It is a GUI program: it cannot be built or run in the chat sandbox (no Qt, no display), so it is NOT an engine here. Joey can install it on his own PC and open projects there; this module only records what to borrow.

## WHAT WE KEEP (`vendor/friction-reference/`)
- `easings.js` + `expressions/*.fexpr`: the 32 classic Penner easings (quad, cubic, quart, quint, sine, expo, circ, back, elastic, bounce, each in/out/in-out) as plain JS `Math.easeOutBack(t, b, c, d)`. Drop into any film/HTML/canvas script. Also motion presets: `wiggle` (random shake), `wave`, `oscillation`, `orbitX/orbitY` (circular orbit), `rotation`, `noise`, `lerp`, `clamp`, `trackObject`, `frameRemapLoop(Bounce)`.
- `shaders/*.frag` + `examples/shaderEffects/*.gre`: small GLSL effects: wipe (left/right/any), noise fade, dots, explode, colorize, brightness/contrast, hue/saturation. Handy as transition ideas for the HTML/Chrome engines (port to WebGL or CSS masks) and as GLSL starting points for the three.js post chain.
- `examples/pathEffects`, `rasterEffects`: effect plugin examples (linearize, blur, shadow, oil).

## WHEN TO USE
- Need a specific easing curve (overshoot "back", "elastic" settle, "bounce" land): use `easings.js`, or write the same formula; the kit's `eio` in the 3D engine is smootherstep only.
- Want a transition style (noise dissolve, dot wipe, explode) and an idea of the maths.
- Joey wants a hand-animated vector short and has a PC: suggest Friction, export SVG/MP4 there; we help with scripts and expressions.

## RECIPES
- Expression pattern: `frame = $frame; return Math.easeOutElastic(frame - start, from, to - from, dur)` binds a property to the frame number; wiggle = noise(frame * speed) * amount.
- Easing picks for shorts: pop-in = `easeOutBack` (s 1.7), settle = `easeOutElastic`, drop = `easeOutBounce`, camera push = `easeInOutCubic`, hit-stop recovery = `easeOutQuart`, snap = `easeOutExpo`.
- Use with the 3D engine: `lerp(a, b, Math.easeOutBack(t0, 0, 1, dur))` inside `frame(t)` (pure function of t, so deterministic).

## GOTCHAS
- GPL-3.0: this folder carries GPL material; keep it separate from MIT code and keep its LICENSE.md. Easing formulas themselves are the standard public Penner equations.
- Elastic/back/bounce can overshoot past 1: clamp if a value must not exceed its target.
- Shaders are GLSL for Qt/Skia: uniforms differ from WebGL; port, do not paste.

## SKIPPED
The application itself (build needs Qt + Skia, GUI only), docs site, icons.

## CREDIT
friction2d/friction by Ole-André Rodlie and contributors (GPL-3.0); enve by Maurycy Liebner.

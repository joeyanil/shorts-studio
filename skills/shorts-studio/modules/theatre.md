# MODULE: theatre (Theatre.js keyframe + bezier-curve animation, replayed headless)

## PURPOSE
Theatre.js is a motion-design library: you describe animated objects (numbers, colours, vectors) on a timeline of keyframes with bezier easing, and it returns the value at any time. `@theatre/core` (Apache-2.0) replays a saved "state" JSON; `@theatre/studio` (AGPL, a visual editor) only designs that state, and is not needed here. We use core in Node to get exact, deterministic values for any time `t`.
Verified here: `npm i @theatre/core@0.7.2`, sampling at 0/0.5/1/... returns exact values; our helper `vendor/theatre-reference/theatre_sample.cjs` self-checks (`node theatre_sample.cjs`: smooth 0→10→0 curve, symmetric at 0.5).

## WHEN TO USE
- Hand-tuned motion with real curves: logo pops, counters, camera paths, text drifts, shake decays, anything needing overshoot or snap that plain lerp can't do.
- Precompute a per-frame table (JSON) of values, then use it in HTML scenes (motionvideo/hyperframes), the 3D film `frame(t)`, or ffmpeg expressions.
- Joey on his own PC: Studio can edit the curves visually and export state JSON; we then render from it here.
- For simple easings, `vendor/friction-reference/easings.js` is lighter.

## RECIPES
1. `npm i @theatre/core@0.7.2` in the project (CommonJS: `require`, ESM named imports fail).
2. `const {makeSheet}=require('./theatre_sample.cjs'); const s=makeSheet({title:{y:[[0,120],[0.4,0,'out'],[2.6,0],[3,-80,'in']], scale:[[0,0.6],[0.25,1.15],[0.45,1]]}}, 3, 30); await s.ready; for(f..) s.at(f/30)`.
3. Keyframes are `[seconds, value, ease?]`; ease = `lin` | `ease` | `in` | `out` | `[x1,y1,x2,y2]`. The ease on a keyframe shapes the segment that LEAVES it (the next segment). The last keyframe needs none.
4. Dump a table: `JSON.stringify(frames)` → load in the page as `window.TABLE[f]` → set transform per frame. Keep every film a pure function of t.
5. A real project state saved from Studio (`project.json`) can be passed straight to `getProject(name,{state})`; objects must be declared with the same names and prop types.

## KNOBS & NUMBERS
- Project name: 3-32 characters (else error). `subUnitsPerUnit` = fps (30). Sequence `length` in seconds.
- Declare `types.number(default,{range:[min,max]})`: values are clamped to the range; our helper widens it automatically.
- Handles per segment are cubic-bezier control points in 0..1 (CSS `cubic-bezier` equivalents): ease-in-out .42,0,.58,1; overshoot out `0.34,1.56,0.64,1` (y > 1 allowed).

## GOTCHAS
- Values are only valid after `await project.ready`.
- Set `sheet.sequence.position = t` then read `obj.value`; do not use `play()` (real-time clock, not deterministic).
- Do not import `@theatre/studio` in render code (AGPL, DOM UI).
- `@theatre/r3f` integrates with react-three-fiber: not used (our 3D engine is plain three.js).

## SKIPPED
Studio UI, r3f bindings, sync-server, the monorepo itself (only LICENSE, README and the basic-dom example kept in `vendor/theatre-reference/`).

## CREDIT
theatre-js/theatre (core Apache-2.0, studio AGPL-3.0). Helper `theatre_sample.cjs` is ours.

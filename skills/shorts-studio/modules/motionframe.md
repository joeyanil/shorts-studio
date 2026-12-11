# MODULE: MotionFrame (motion-vector flipbook textures from optical flow: smoother effect sprites with fewer frames)

Source: https://github.com/aki-null/MotionFrame (v2.1.0, Rust, GPL-3.0-only; the author states that textures you generate with it do not infect your own project). Web version: motionframe.aki-null.net (not reachable from the sandbox).
Vendored: vendor/motionframe/ (11 MB): full Rust source (crates/motionframe-engine = Farneback optical flow + atlas packing + encoding, -ui, -desktop, -web, -web-worker), Cargo files, scripts/, THIRD-PARTY-LICENSES.md, and OUR prebuilt Linux x86_64 binary `bin/motionframe-linux-x86_64.gz` (gunzip it, chmod +x). Left out: 17 MB of parity-test fixtures and the Japanese web font.
Licence note for Joey: GPL-3.0 applies to this tool's code/binary. Using it to make textures for his own videos is fine. If he ever re-shares the skill folder publicly, the GPL files must stay with it (they do).

## WHAT IT DOES (plain English)
You give it an image sequence of an effect (smoke, explosion, fire, magic burst, dust) that has FEW frames. It measures how every pixel moves between neighbouring frames (optical flow: "where did this bit go?"), then writes two pictures: a COLOR atlas (the frames in a grid) and a MOTION atlas (arrows per pixel). A shader (the author's MIT Unity shader, github.com/aki-null/UnityFlipbookMotionBlending) then slides pixels along those arrows between frames instead of cross-fading, so a 16-frame flipbook plays like 60 fps with no ghosting. It also outputs `<prefix>_meta.json` (motion strength, total frames, atlas size, columns/rows, pack mode, loop, premultiplied alpha).

## WHAT IT IS GOOD FOR IN SHORTS-STUDIO (honest: this is a niche tool for us)
1 CHEAP EFFECT SPRITES IN OUR THREE.JS ENGINE (engines/three3d): smoke puffs, impact dust, explosions, magic effects as flipbook planes. Render or pick a 12-24 frame sequence, convert with MotionFrame, and blend in a small shader (sample colour at frame A and B, offset each UV by +-strength x motion x blend factor, mix). Gains: smooth slow motion and no cross-fade mush; fewer texture frames. Our software-GL budget makes small flipbooks attractive. This needs a hand-written GLSL shader port of the author's Unity one (not done: look at the repo's README link and the "reference shader" for the formula; Unity's "sRGB off" rule means: read the motion atlas as LINEAR data in three.js: `texture.colorSpace = THREE.NoColorSpace`).
2 "SMOOTH THE SLOW-MO" FOR ANY FRAME SEQUENCE: feed a short clip's frames (e.g. an effect you rendered at 12 fps) with `--output-count N` to get a more even, blended set.
3 NOT NEEDED FOR PLAIN FRAME-RATE UPSCALING: for "render at 12 fps, play at 30 fps" use ffmpeg minterpolate instead (motion-compensated interpolation, built into ffmpeg 6.1 here, tested: `ffmpeg -i in.mp4 -vf "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" out.mp4`). It is slower than a plain duplicate and can smear thin lines and text, so use it only on organic motion (smoke, cloth, camera moves), never on captions or hard-edged flat art; and never where we WANT "on twos" stepping (cel/pixel looks keep their steps).
4 ANALYSIS: the Visualization tab idea (motion as arrows) is a way to check whether a sprite sequence moves smoothly; not needed day to day.

## TESTED HERE (sandbox, 2026-12-10)
- Build from source: the pinned toolchain 1.95.0 cannot be downloaded (static.rust-lang.org is blocked). Workaround that worked: the sandbox's own Rust 1.97 builds it if you bypass the pin: `cd <repo> && cargo build --release --bin motionframe` with the active stable toolchain (delete/ignore rust-toolchain.toml or set `RUSTUP_TOOLCHAIN=stable-x86_64-unknown-linux-gnu`). Took 6 min on 2 CPUs; one harmless warning (float literal). We ship the result so you do NOT need to rebuild: `gunzip -c vendor/motionframe/bin/motionframe-linux-x86_64.gz > /tmp/motionframe && chmod +x /tmp/motionframe`.
- CLI `convert` on a synthetic 8-frame 128x128 moving-ball PNG sequence with `--output-count 4 --layout auto --overwrite`: 0.3 s, produced `t_color_atlas.tga`, `t_motion_atlas.tga` (2x2 atlas, 256x256) and `t_meta.json` (strength 0.187, total_frames 4, pack_mode normal, loop false, premultiplied false).
- Not tested: the desktop GUI (needs a display), the web build, the Unity shader, the three.js port (not written).

## CLI CHEAT SHEET
`motionframe convert --input <dir-or-atlas> --output <prefix> [--overwrite] [--quiet] [--progress auto|plain|json|none] [--config file.toml]`
Options (run `convert --help` for all): `--output-count N` (target frames) | `--tile-width px` | `--layout auto|manual` with `--atlas-cols/--atlas-rows` | `--max-atlas-dim` | `--loop` / `--no-loop` | `--motion-vector-encoding staggered|normal` | `--stagger-pack` / `--flat-pack` (stagger packing puts the 2-channel motion into 4 channels = half the texture size, compresses well with ASTC) | `--premultiply-color` / `--straight-color` | `--analyze-skipped-frames` (use when the input has MORE frames than the output; analyses every input frame and accumulates the skipped motion; helps fast movement) | `--halve-motion-vector` / `--full-motion-vector` | `--temporal-smoothing 0..1` | `--extrude px` | `--resize-algorithm nearest|linear|cubic|lanczos` | `--input-atlas-cols/--input-atlas-rows` for a single-atlas input. Input: a folder of numbered frames (it infers the naming) or one atlas image (tile count auto-detected). Output: TGA atlases + JSON.
Rules: import the motion atlas as LINEAR (no sRGB); the JSON strength and total_frames feed the shader; use PNG with alpha for sprites (premultiply if your blend needs it).

## HOW TO DO IT FOR A SHORT (recipe)
1 Make or choose the effect frames (our own render from three3d with a transparent background via `renderer.setClearColor(0,0)`, or a CC0 sprite sheet).
2 `motionframe convert --input frames --output fx/smoke --output-count 16 --layout auto --loop --overwrite`.
3 Use the two atlases in the film's three.js scene as a plane with a ShaderMaterial (colour atlas + motion atlas + `uFrame` as a continuous time value; blend between floor(frame) and ceil(frame): `uvA = uv - motionA * strength * fract`, `uvB = uv + motionB * strength * (1 - fract)`; mix by fract). Keep `uFrame` a pure function of film time (our determinism rule).
4 Check with a still strip (frames at 0.1 s steps): the effect must read at final size, with no tearing at the blend seams.

## CAUTIONS
- Farneback flow fails on transparent/low-contrast areas and on thin fast streaks; look at the Visualization or at output strips before trusting it.
- GPL licence applies to the tool only, not to your textures.
- It does nothing for 2D character animation, text, or screen recordings.

## CREDIT
aki-null/MotionFrame (GPL-3.0-only); clippy/egui/wgpu/image crates see THIRD-PARTY-LICENSES.md; algorithm reference: klemenlozar.com/frame-blending-with-motion-vectors.

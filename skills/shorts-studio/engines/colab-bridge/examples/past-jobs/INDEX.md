# Past Colab jobs (copied from Joey's experiment repo Colab-GPU, which he keeps untouched)
Use as working examples of what ran on the real T4. Three jobs with ~7 MB of embedded payload (032, 033, 034: Tibeb render bundles) were left out; their builders live in `projects/2026-12-16-tibeb-kss-intro/` and `projects/2026-12-17-tibeb-app-tour/`.
| jobs | what | state on the real T4 |
|---|---|---|
| 001-006 | hello, machine info, GPU image (Julia set), expected error, big file, bridge self-test | ok |
| 007 | Tibeb KSS intro, 450 frames 4K, 2 Chrome workers, NVENC (285 s) | ok |
| 008-010 | ML research experiments (sparsity, antipodal, SAE): unrelated to video, stayed in the experiment repo | ok |
| 011-016 | NASA photo fetch, depth-parallax stills, "We Went Back" Artemis beat edit (Depth-Anything-V2-Small) | ok |
| 017-021 | Home Earth: stills, then 4 segments x 450 frames 1080x1920 (~39 s each) | ok |
| 022-030 | Tibi mascot in BLENDER on the T4: apt install libs + Blender, stills, 7-pose sheets, 783 s idle loop (90 frames) | ok (031 loop_b errored in 0.1 s) |
| 035-041 | Tibeb app tour 1080p in 6 parts + final concat (parts of 20 MB each) | ok |
| 042-046 | Tibi loop / writing / checking / done / error variants | scripts only (no results kept) |

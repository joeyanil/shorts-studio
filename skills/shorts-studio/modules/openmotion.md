# MODULE: openmotion (reference-video -> editable HTML motion project; Motion.md; template catalog; agent skills)

Source: https://github.com/nexu-io/openmotion (Apache-2.0, built on HyperFrames). Vendored here (knowledge only, ~72 MB of text): vendor/openmotion/{skills (9), library (104 skills + design systems + brand-kits + 289 catalog templates), templates, template-library, docs, packages/motion-package, UPSTREAM-*.md}. The app itself (server, Studio web UI, desktop, workers, 280 MB) is NOT vendored: see "Can it run in Colab" below.

## WHAT IT GIVES US
- 9 agent skills (vendor/openmotion/skills): `openmotion-recreate` (rebuild a reference video with our own brand and words), `openmotion-video-to-template`, `openmotion-template-to-video`, `openmotion-director` (plan a motion video), `openmotion-production` (edits, exports), `openmotion-media`, `openmotion-design`.
- 289 catalog templates (library/templates/catalog/<id>/ with TEMPLATE.md, template.json, source/motion.md + preview.html + timeline/tracks): **Motion.md** = a plain Markdown record of shot order, timing and transitions of a good video. Reading a few is a fast way to learn how strong promos are cut. Previews' cover images and videos were NOT copied (remote URLs); they are "reference guidance and authored HTML motion examples, not verified complete projects".
- 104 library skills + design systems + brand kits (library/skills, library/design/*): style recipes in text form.
- Motion Package tools (packages/motion-package/cli.mjs check|pack|lock): a portable format for a brand's motion system. Runs with plain Node (tested here: `check` on the product-story example returns ok).

## CAN IT RUN IN COLAB? (Joey asked: only if possible)
Honest answer, read from the source: the official way is the hosted **Cloud MCP + OAuth** (docs/install.md says never install a local runtime), which needs Joey's OpenMotion account in a browser. The self-host app is "container-first" (API + media/render workers + database) and its Studio is a web page, so it is not a good fit for a Colab terminal. What DOES work without the app: the skills and templates above as knowledge + the HyperFrames engine (modules/hyperframes.md) to render HTML projects, which already runs in the sandbox and on Colab. So: use OpenMotion as a library of recipes and Motion.md references, render with HyperFrames. A real Colab test of running the app is queued but optional: `library/gpu-tests/t30_openmotion_app.py` (CPU runtime). Only if it passes do we promote it.

## WHEN TO USE
Joey says "make it like this video": read `openmotion-recreate`/`video-to-template` skill text + `reverse-video` module (our measuring tools) + the closest Motion.md in the catalog, then build in HyperFrames.

## MIX IDEAS
Catalog Motion.md pacing + hyperframes registry blocks + sound-studio beat map = a promo cut like the reference, with our own words.

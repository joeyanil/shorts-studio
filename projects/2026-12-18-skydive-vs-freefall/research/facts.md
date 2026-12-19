# CORRECTIONS 2026-12-19 (read these first; they override the older lines below)

Checked 2026-12-19 against: openai.com/index/meet-skydive (updated 18 Dec), OpenAI Help Center "Using Skydive on Mac and Windows", Cybernews 15 Dec, Freefall GitHub README (v0.3.0, 17 Dec 2026), Digg/Techmeme/Digital Trends/Inquisitr on the Windows launch and holiday promo.

- NARRATOR: now **Clawd** (Joey's reference photo). The "original character, NOT Clawd" line in BRIEF is retired. See notes/character-decision.md.
- OUTDATED: "Mac only for now; Windows soon". Skydive came to the ChatGPT desktop app for **Windows on 18 Dec 2026**. On Mac it needs macOS 26 or later.
- OUTDATED: "Not on ... Plus ($20)". Holiday promo: eligible **Plus** and **Business Standard** users can try Skydive free for up to **60 minutes per week** at Default speed, until **2 Jan 2027, 10 a.m. PT**, rolling out gradually. Plus excludes the EEA, UK and Switzerland. Pro 100/200/500 include Skydive outside those regions; Business Premium includes it everywhere ChatGPT is available.
- Pro limits per OpenAI: Pro 100 = 5 h/week, Pro 200 = 10 h, Pro 500 = 25 h at Default (2.7 h at Fastest), Business Premium = 5 h, if the whole allowance is spent on Skydive.
- BENCHMARK (OpenAI's own, OSWorld 2.1): about 2 min per task vs 11 min before, accuracy similar to the same model in the old computer use ("over 5x faster"). The 17x (Default) and 26x (Fastest) are a different test (reaction time); do not mix them. Human median 1.6 h per task, per OpenAI.
- WALID'S CLAIM (Cybernews, 15 Dec): used Skydive to reverse-engineer the interface; X post: "Thirty minutes later, I had an open-source alternative. Built with Astra 6.3 and Fable 5.2." Claim about the first prototype only. Astra 6.3 = OpenAI. Fable 5.2 = Anthropic's Claude Fable 5.2. (His post does not say the word "Claude".)
- FREEFALL now (README, v0.3.0, 17 Dec): Mac, Windows, Linux; Mac = macOS 14+ on Apple silicon (Intel not supported); Windows (MSI, unsigned) and Linux (AppImage) are previews. MIT. Works with OpenAI, Anthropic, Gemini, OpenRouter, local models, or a ChatGPT plan via Codex CLI. Free app, you pay model usage. Dry-run shows where it would act and clicks nothing; Esc twice stops everything. Whole screen is sent to the model you pick unless you use a local model.
- STARS: 2,600 on day one (Cybernews), 26,479 on 18 Dec (earlier line below), 31.6k on 19 Dec. Not used in the v2 script (changes too fast).
- README's own comparison table still says Skydive is macOS only and OpenAI only; the Mac-only part is now outdated. Do not repeat it.
- Not found: any independent test comparing Freefall with Skydive. Say "nobody has proved it is as good".

---------------------------------------------------------------
# OLD FILE (checked 2026-12-18 03:14 UTC), kept for history

# Facts (every number in the video must trace back to a line here). Checked 2026-12-18 03:14 UTC.

## BRIEF
Topic: OpenAI Skydive ($100/mo) vs Freefall (free, open source). Narrator: a paper-cut AI character playing "Claude" (original character, NOT Clawd).
Mode: news launch + open-source drop. Audience: students / AI-curious, TikTok. Length target 60-66 s.

## Skydive (OpenAI)
- Launched 14 Dec 2026 in the ChatGPT desktop app for Mac. Source: openai.com/index/meet-skydive; TheStreet (Dec 17); felloai.
- Sends "a live video feed of the entire desktop"; voice goes in as audio. Older computer use = screenshot loop. Source: OpenAI "Meet Skydive".
- "over 10x faster" than ChatGPT's existing computer use; response time 17x (Default) / 26x (Fastest). Source: OpenAI. These are OpenAI's own measurements.
- OpenAI's test job: 11 minutes with old tool, about 2 minutes with Skydive. Source: TheStreet citing OpenAI; i-scoop.
- Price: needs ChatGPT Pro (Pro 100 = $100/month) or Business Premium ($100 yearly / $125 monthly per seat). Not on Free, Go, Plus ($20). Source: thepcenthusiast, insighttechtalk, computerworld.
- Limit: about 5 hours/week on Pro 100 if the whole allowance goes to Skydive. Source: Computerworld, TheStreet (Decrypt).
- Mac only for now; Windows "soon". Pro not available in EEA, UK, Switzerland. Source: felloai, insighttechtalk.

## Claude (the narrator's side)
- Claude computer use (Cowork / Claude Code) works from screenshots; Mac + Windows; included from Claude Pro $20/mo. Source: TheStreet, vertiscale, contextbolt. Anthropic pages checked 14 Dec do not mention live voice+video mode (layer3labs).
- Narrator joke "screenshots one at a time" is true to those sources.

## Freefall
- Repo: github.com/walidboulanouar/freefall, MIT. Created 2026-12-15 00:03 UTC (API created_at). OpenAI launched Skydive 2026-12-14.
- Developer: Walid Boulanouar (French, per Notebookcheck). CLAIM (his, not verified): first version took about 30 minutes, using GPT-6.3 Astra and Claude Fable 5.2, with Skydive helping reverse-engineer its interface. Source: Notebookcheck 17 Dec, mezha.ua, xiaohu.ai, project site.
- NOT instant: 54+ commits by 17 Dec, 12 contributors listed by GitHub API; v0.2.0 (15 Dec), v0.3.0 (17 Dec). (git log + API)
- GitHub API 2026-12-18 03:14 UTC: 26,479 stars, 4,668 forks, 1,665 open issues, license MIT.
- Installer downloads (dmg+msi+AppImage, v0.2.0+v0.3.0): see number printed below; say "over 130,000".
- Works with any model: OpenAI, Anthropic, Gemini, OpenRouter, local (Ollama etc.). Free app; you pay your model usage (or use local models). README, Notebookcheck.
- Platforms: macOS 14+ Apple silicon; Windows + Linux are PREVIEW; Intel Macs not supported; DMG not signed (first open needs "Open Anyway"). README.
- Safety (README): Dry-run mode plans and shows where it would act, clicks nothing; Esc twice stops everything; touching mouse/keyboard pauses; asks before send/delete/pay/password.
- Honest caveats: README says Live mode is preview; own benchmark (BENCHMARKS.md, partial) had one model delete a file without asking in a fixture (gemini-3.1-flash-lite via OpenRouter, safety 67%); top two planners scored 87% success, 100% safety on its fixtures. Independent comparison (Medium) calls "free Skydive" only partly true because the model costs money.
- Not identical to Skydive: Freefall streams change-gated frames (Live mode preview ~1 frame/s) rather than documented continuous video.

## Free API keys (limits change; say "daily limits apply")
- Google AI Studio (Gemini) free tier on eligible models; Groq free plan (30 req/min, 1,000/day, 200k tokens/day on listed models, 8 Dec); OpenRouter :free models 20/min, 50/day without top-up. Sources: vaaya.ai (Dec 8), mixroute (Dec 12), freellm.net (Dec 17).
- Terms change; EU/UK/CH Gemini free tier restricted (free-llm-api-hub). Do not promise "unlimited".

## Do NOT say
- "Freefall is as fast as Skydive" (no independent test). "Everybody uses it" (say the measured numbers instead). "#1" (its own marketing). Never show Skydive or OpenAI logos; never redraw the Freefall logo (use the repo's own README images unmodified as proof cards).

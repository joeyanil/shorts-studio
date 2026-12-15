# PR and issue status · 2026-12-06

## Awesome submission campaign

| Project | Submitted | Merged | Open | Closed, unmerged |
| --- | ---: | ---: | ---: | ---: |
| ViralForge | 100 | 6 | 91 | 3 |
| Whiteboard AI Tutor | 100 | 3 | 93 | 4 |

No state changes from the December 5 snapshot. These are submission counts, not accepted-listing counts. There are 199 distinct PR URLs because one historical PR recommends both projects. Full refreshed metadata: [snapshot](awesome-prs-verified-2026-12-06.json).

## ViralForge repository

- [PR #6](https://github.com/fendouai/ViralForge/pull/6) is **merged**, commit `96be11a4866ca2069f62a06d51f54ffe665db34c` (2026-12-06 15:11 Asia/Shanghai).
- Maintainer corrections reject invalid numeric UTC offsets and non-finite schedule dates, and require literal boolean `confirm: true` before publishing. Added 12 regression checks covering invalid/valid offsets and non-boolean confirmation values.
- Synced the contributor branch with current main, verified the final head, approved it and squash-merged using a head-commit guard.
- Validation: typecheck/build, README 31/31, browser smoke 29/29, media, MCP and 68 publishing adapter checks passed. The complete `npm run test:all` suite passed using the existing Anaconda Python environment with numpy/OpenCV. An initial default-Python run failed analysis because dependencies were unavailable there; it was resolved by selecting the dependency-equipped environment.
- Provider AI-disclosure field names were cross-checked against its official guide. Publishing requests in tests were mocked; no real uploads or credentialed platform calls were made.
- [Issue #5](https://github.com/fendouai/ViralForge/issues/5) was **automatically closed** by the merged PR. The publishing adapter remains optional and preview-first.

## Whiteboard AI Tutor repository

Current GitHub account has read access only (`push`, `triage`, `maintain`, and `admin` are false). No merge, issue closure, or repository writes were attempted.

Open PRs: [#1 CORS](https://github.com/molly554/whiteboard-ai-tutor/pull/1), [#2 budget concurrency](https://github.com/molly554/whiteboard-ai-tutor/pull/2), [#10 Chinese contribution guide](https://github.com/molly554/whiteboard-ai-tutor/pull/10), [#12 accessible board descriptions](https://github.com/molly554/whiteboard-ai-tutor/pull/12), [#13 Chinese contribution guide](https://github.com/molly554/whiteboard-ai-tutor/pull/13).

Read-only triage: #10 and #13 overlap and need one canonical contribution guide; #1 adds wildcard CORS to a server with a save endpoint and needs an origin-policy review; #2 has no locking on Windows and needs cross-platform concurrency/file-creation validation. These are triage findings, not a completed runtime review of that repository.

Open issues: #3 manual correction, #4 accessible descriptions, #5 font fallback, #6 Chinese contribution guide, #7 higher-level drawing operations, #8 discussion/feedback, #9 PDF export. Existing PRs #12 and #10/#13 correspond to issues #4 and #6; maintainers should resolve those issues after selecting and merging an implementation. PDF export is described by the current README, but issue #9 should be checked against its acceptance criteria before closure.

# projects/: one folder per video or song

Create with `sh skills/shorts-studio/scripts/new_project.sh <slug> <look>`, which makes `projects/YYYY-MM-DD-slug/` with:
`PROJECT.md` (status, decisions, exact rebuild commands) · `script/` · `visuals/` (film/scene source) · `audio/{voice,music,sfx,mix}/` · `captions/` · `renders/` (final mp4, committed) · `frames/` (raw, NOT committed) · `notes/` (Joey's feedback, QA numbers).
Index of finished work: `LOG.md`. Save with `scripts/save_project.sh`. Full playbook: `docs/GUIDE.md`.

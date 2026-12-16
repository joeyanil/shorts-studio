# gallery/

Pictures so Joey (and any Claude) can SEE the looks before choosing.

- `thumbs/<id>.jpg`: one small sample per look or skill (about 2 MB total). Ids are used in `../MY-SKILLS.md`.
- `sheets/looks-*.jpg`: labelled pick-a-look sheets. Claude sends these (SendUserFile) together with every set of ideas.
- `build_sheets.py`: rebuilds the pick-a-look sheets from thumbs.
- `skills_data.py`: the data behind `../MY-SKILLS.md` (name, plain description, video ideas, mix idea, status).
- `build_my_skills.py`: regenerates `../MY-SKILLS.md` after a skill is added: `python3 gallery/build_my_skills.py`.
- `manifest.tsv` + `../skills/shorts-studio/scripts/make_gallery.py`: rebuild thumbs from the upstream clones (`python3 make_gallery.py manifest.tsv gallery/thumbs --root /tmp` when the clones are in /tmp/new*, /tmp/src).
- `CREDITS.md`: where every picture comes from.

Adding a new skill: add its module note, add a tuple to `skills_data.py`, add a thumb (a preview image from its repo or our own still), regenerate MY-SKILLS.md, run `python3 scripts/check_repo.py`.

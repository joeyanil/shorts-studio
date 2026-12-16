#!/usr/bin/env python3
"""Regenerate MY-SKILLS.md (repo root) from gallery/skills_data.py. Run from anywhere."""
import os, sys
here=os.path.dirname(os.path.abspath(__file__)); root=os.path.dirname(here)
sys.path.insert(0,here)
import skills_data as d
ST={"T":"works here (tiny start check passed)","R":"wired up and read, not run yet","P":"needs your own PC or a paid service"}
o=[]
o.append("""# MY SKILLS - Joey's menu of everything this repo can do

This page is for YOU, not for Claude. Look at the pictures, pick a look, then mix skills in ways Claude would not think of.
Every picture is a real sample from the original project (credit in `gallery/CREDITS.md`) or from our own 3D engine.

**How to use it**
1. Scroll the **looks sheets** below and note the numbers or names you like.
2. Open a skill's card: what it does, three video ideas, and a **mix idea**.
3. Tell any Claude: *"Use [look A] with [sound B] and [idea style C]"*. That is the creative part only you do well.

**Status key:** T = works here (tiny start check passed) / R = wired up and read, not run yet / P = needs your own PC or a paid service.
No full video has ever been rendered in this repo on purpose. The first real video is the real test.

## Pick-a-look sheets
""")
for f,t in [("looks-characters.jpg","Characters and cartoons (stickman, anime, manga, comic, 3D deadpan, painted)"),("looks-drawn.jpg","Hand-drawn and painted styles (crayon, chalk, clay, ink, oil, blueprint)"),("looks-pixel-paper-motion.jpg","Pixel, paper-cut and motion-graphic styles"),("looks-film-styles.jpg","Film styles from lemo-opuscar (80s anime, brick toy, backrooms...)")]:
    if os.path.exists(os.path.join(here,"sheets",f)): o.append(f"**{t}**\n\n![{t}](gallery/sheets/{f})\n")
o.append("## Quick index\n")
for k,n,_ in d.CATS:
    items=[s for s in d.S if s[2]==k]
    o.append(f"- **{n}**: "+", ".join(f"[{s[1]}](#{s[0]})" for s in items))
o.append("")
for k,n,desc in d.CATS:
    o.append(f"\n---\n## {k}. {n}\n\n_{desc}_\n")
    for m,name,c,imgs,what,ideas,mix,st in [s for s in d.S if s[2]==k]:
        o.append(f'<a id="{m}"></a>\n### {name}\n')
        o.append(f"`modules/{m}.md` | status: **{st}** ({ST[st]})\n")
        if imgs:
            o.append("".join(f'<img src="gallery/thumbs/{i}.jpg" width="{210 if len(imgs)>3 else 260}" alt="{i}"> ' for i in imgs)+"\n")
        o.append(what+"\n")
        o.append("**Video ideas**\n"+"\n".join(f"- {x}" for x in ideas)+"\n")
        o.append(f"**Mix idea:** {mix}\n")
o.append("""
---
## Your own mixes (write ideas here, any Claude will read this)

| Look | Sound | Idea style | Notes |
|---|---|---|---|
|  |  |  |  |

## Rules Claude follows with this menu
- When you ask for ideas, Claude first runs the creativity skills (section D), then shows you pictures of candidate looks from this page next to each idea so you choose.
- Claude tells you if a look is only status R (not run yet) before building with it.
""")
open(os.path.join(root,"MY-SKILLS.md"),"w",encoding="utf8").write("\n".join(o))
print("wrote MY-SKILLS.md", len(d.S),"skills")

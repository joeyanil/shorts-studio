# Four style blocks from "Motion Graphics with Claude Code" (Damiano Caudullo). Paste under a base prompt, or follow when building HTML/GSAP scenes.

## Kinetic Type
```
STYLE: Kinetic Type
- The text is the whole video. No cards, no boxes.
- Font: Archivo Black (fonts/ArchivoBlack-400.woff2), all caps, huge. The main word fills
most of the width.
- Colours: black background, white text, one accent colour #c6ff3d for the most important
word on each screen.
- Motion: words slam in one by one, fast and snappy (power4.out, 0.25 to 0.4 seconds). Mix
the moves: slide in from the side, stretch from squashed to full height, split the letters
apart and back together. Each screen exits fast before the next one hits.
- Cut the screens on the rhythm of the words, like a beat.
```

## Liquid Glass
```
STYLE: Liquid Glass
- Frosted glass cards: white at about 80% opacity, 30px background blur, thin white border,
big rounded corners (32px), soft shadow.
- Background: soft light gradient with two or three blurred colour blobs (pale blue, lilac,
peach) drifting slowly.
- Font: Inter (fonts/Inter-700.woff2 for headings, fonts/Inter-400.woff2 for small text).
Dark grey text #1d1d1f, small uppercase grey labels above headings.
- Accent: green #34c759, only for ticks and checks.
- Motion: calm and smooth. Cards rise 30px and fade in with power3.out over 0.6 seconds,
scaling up slightly from 0.96. Text arrives piece by piece. Nothing bounces.
```

## Editorial Grain
```
STYLE: Editorial Grain
- It should look like a printed magazine page, not a screen.
- Background: warm paper colour #efe8dc with visible film grain over everything (an
animated SVG noise layer at about 12% opacity).
- Font: Instrument Serif (fonts/InstrumentSerif-400.woff2 and fonts/InstrumentSerif-400-
italic.woff2) for headlines, large, mixing upright and italic words. Small labels in Inter
(fonts/Inter-400.woff2), uppercase, letter-spaced.
- Colours: ink black #1a1a1a and one deep red accent #c2412d.
- Shapes: cut-out paper rectangles behind key words, slightly rotated (1 to 3 degrees),
thin rules, and small page numbers in the corners.
- Motion: unhurried and a bit imperfect. Staggered timings that are not perfectly even,
gentle slides and wipes, no bounces.
```

## Pop Bold
```
STYLE: Pop Bold
- Loud, playful, flat colour. No gradients, no glass.
- Font: Bricolage Grotesque ExtraBold (fonts/BricolageGrotesque-800.woff2), big and chunky.
- Colours: flat blocks of #c6ff3d (lime), #8a3cff (purple), #ff4fd8 (pink) and #111111,
with 4px black outlines and hard 8px offset shadows with no blur.
- Extras: rotating star and circle stickers, little arrows, a few simple shapes drawn in
CSS.
- Motion: bouncy and springy. Things pop in with back.out(2.5), overshoot, wobble a little,
squash and stretch. Stickers spin slowly the whole time.
```


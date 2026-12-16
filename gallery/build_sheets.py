#!/usr/bin/env python3
"""Rebuild gallery/sheets/looks-*.jpg (labelled pick-a-look sheets) from gallery/thumbs. Edit SHEETS to change them."""
import os
from PIL import Image, ImageDraw, ImageFont
here=os.path.dirname(os.path.abspath(__file__)); os.chdir(here)
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20)
def sheet(name,items,cols=4,cell=360):
    rows=(len(items)+cols-1)//cols; H=cell+40
    im=Image.new('RGB',(cols*cell,rows*H),(17,17,17)); dr=ImageDraw.Draw(im)
    for n,(tid,label) in enumerate(items):
        t=Image.open(f'thumbs/{tid}.jpg').convert('RGB'); t.thumbnail((cell-12,cell-12))
        x=(n%cols)*cell; y=(n//cols)*H
        im.paste(t,(x+(cell-t.width)//2,y+6+(cell-12-t.height)//2)); dr.text((x+10,y+cell+4),label,font=F,fill=(255,255,255))
    os.makedirs('sheets',exist_ok=True); im.save(f'sheets/{name}',quality=82,optimize=True); print(name,im.size)
SHEETS={
'looks-characters.jpg':([('ours-3d-film-still','3D deadpan (ours)'),('ours-3d-lineup','Our 18 characters'),('stickman-rain','Stickman: mood'),('stickman-landscape','Stickman: room'),('stickman-portrait','Whiteboard stickman'),('cartoon-shorts-anime','Anime'),('cartoon-shorts-manga','Manga'),('cartoon-shorts-comic','Comic'),('cartoon-shorts-painted','Painted'),('faceless-kids','Painted storybook'),('mv-xiaozhen','Painted MV cast'),('stick-three-doors','Moody stickman')],4),
'looks-drawn.jpg':([('claude-drawing-crayon','Crayon'),('claude-drawing-chalk','Chalkboard'),('claude-drawing-clay','Clay'),('claude-drawing-oil','Oil painting'),('claude-drawing-storybook','Storybook'),('claude-drawing-anime','Anime scene'),('claude-drawing-cartoon','Cartoon'),('claude-drawing-rainy','Flat editorial'),('anidoodle-styles','anidoodle: 32 styles'),('anidoodle-film','Blueprint film'),('line-art-village','Line art night'),('lemo-colored-pencil','Colour pencil')],4),
'looks-pixel-paper-motion.jpg':([('pixel-studio-capy','Pixel animal'),('pixel-studio-knight','Pixel knight'),('aseprite','Pixel farm'),('codixel','Codixel'),('pixelfx','Pixel effects'),('papercut','Paper cut'),('motion-skill-papercraft','Papercraft city'),('khan-board','Blackboard'),('bang-kinetic','Kinetic type'),('bang-flatvector','Flat vector'),('bang-vintage','Vintage sketch'),('five-styles','Five code styles')],4),
'looks-film-styles.jpg':([('lemo-cel-anime-80s','80s anime'),('lemo-brick-toy','Brick toy'),('lemo-comic-history','Comic history'),('lemo-crayon-book','Crayon book'),('lemo-chalkboard','Chalkboard'),('lemo-blueprint','Blueprint'),('lemo-bauhaus-shapes','Bauhaus'),('lemo-backrooms','Backrooms'),('lemo-ascii-crt','ASCII terminal')],3)}
for n,(it,c) in SHEETS.items(): sheet(n,it,c)

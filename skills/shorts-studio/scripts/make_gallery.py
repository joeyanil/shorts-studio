#!/usr/bin/env python3
"""Build gallery thumbnails (small JPEGs) from preview images of the upstream repos.
Usage: make_gallery.py MANIFEST.tsv OUTDIR [--root /tmp]
MANIFEST lines: id<TAB>source path (relative to --root)<TAB>credit/label
GIFs/animated webp use the middle frame. Thumbs: 420 px wide, JPEG q78."""
import sys, os
from PIL import Image
def main():
    a=sys.argv[1:]; root='/tmp'
    if '--root' in a: i=a.index('--root'); root=a[i+1]; del a[i:i+2]
    man,out=a[0],a[1]; os.makedirs(out,exist_ok=True); ok=bad=0
    for ln in open(man,encoding='utf8'):
        ln=ln.rstrip('\n')
        if not ln or ln.startswith('#'): continue
        p=ln.split('\t'); id_,src=p[0],os.path.join(root,p[1])
        try:
            im=Image.open(src)
            n=getattr(im,'n_frames',1)
            if n>1: im.seek(n//2)
            if im.mode in ('RGBA','LA','P'):
                im=im.convert('RGBA'); bg=Image.new('RGBA',im.size,(236,236,236,255)); bg.alpha_composite(im); im=bg
            im=im.convert('RGB'); w=420; h=max(1,round(im.height*w/im.width))
            if h>760: h=760; w=round(im.width*h/im.height)
            im.resize((w,h),Image.LANCZOS).save(os.path.join(out,id_+'.jpg'),quality=78,optimize=True,progressive=True); ok+=1
        except Exception as e:
            print('SKIP',id_,src,e); bad+=1
    print('ok',ok,'skipped',bad)
main()

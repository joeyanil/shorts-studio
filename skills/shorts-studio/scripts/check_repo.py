#!/usr/bin/env python3
"""check_repo.py: health check for the shorts-studio repo (run from anywhere inside it). Exit 1 on problems.
Checks: vendor dirs have a module note, an INDEX row and a get_repo.sh profile; modules are in INDEX + MY-SKILLS;
paths named in SKILL.md exist; gallery thumbs exist; no secrets, caches, node_modules or files >95 MB;
SKILL.md frontmatter is valid. Pure stdlib, no network, about 2 seconds."""
import os, re, sys, subprocess
def root():
    d=os.path.abspath(os.getcwd())
    while d!='/':
        if os.path.isdir(os.path.join(d,'skills','shorts-studio')): return d
        d=os.path.dirname(d)
    sys.exit('run inside the repo')
R=root(); S=os.path.join(R,'skills','shorts-studio'); bad=[]; warn=[]
def rd(p):
    try: return open(os.path.join(R,p),encoding='utf8',errors='ignore').read()
    except OSError: return ''
vp=os.path.join(S,'vendor'); SPARSE=not os.path.isdir(vp)
vend=sorted(os.listdir(vp)) if not SPARSE else []
if SPARSE: print('note: sparse clone (no vendor/): vendor checks skipped')
mods=sorted(f[:-3] for f in os.listdir(os.path.join(S,'modules')) if f.endswith('.md'))
idx=rd('catalog/INDEX.md'); mine=rd('MY-SKILLS.md'); getrepo=rd('skills/shorts-studio/scripts/get_repo.sh')
allmod=''.join(rd(f'skills/shorts-studio/modules/{m}.md') for m in mods)
for v in vend:
    if f'vendor/{v}' not in getrepo and v not in getrepo: bad.append(f'vendor/{v}: not in any get_repo.sh profile')
    if f'vendor/{v}' not in allmod and v not in allmod: bad.append(f'vendor/{v}: no module note mentions it')
    if v.replace('-reference','') not in idx and f'vendor/{v}' not in idx: warn.append(f'vendor/{v}: not named in catalog/INDEX.md')
for m in mods:
    if m not in idx: bad.append(f'modules/{m}.md: not in catalog/INDEX.md')
    if f'id="{m}"' not in mine: bad.append(f'modules/{m}.md: missing in MY-SKILLS.md (add to gallery/skills_data.py and rebuild)')
sk=rd('skills/shorts-studio/SKILL.md')
fm=re.match(r'---\n(.*?)\n---',sk,re.S)
if not fm: bad.append('SKILL.md: no frontmatter')
else:
    d=re.search(r'^description:\s*(.*)$',fm.group(1),re.M)
    if not d: bad.append('SKILL.md: no description')
    elif ': ' in d.group(1).strip('"\''): bad.append('SKILL.md: description contains ": " (breaks YAML)')
for pth in sorted(set(re.findall(r'`((?:modules|vendor|engines|scripts|library|assets)/[A-Za-z0-9_./-]+)`',sk))):
    q=pth.rstrip('/.,')
    if '*' in q or '<' in q: continue
    if not SPARSE and not os.path.exists(os.path.join(S,q)) or (SPARSE and not q.startswith(('vendor/','engines/','assets/')) and not os.path.exists(os.path.join(S,q))): bad.append(f'SKILL.md names missing path: {q}')
for t in sorted(set(re.findall(r'gallery/thumbs/([A-Za-z0-9_-]+)\.jpg',mine))):
    if not os.path.exists(os.path.join(R,'gallery','thumbs',t+'.jpg')): bad.append(f'MY-SKILLS.md: missing thumb {t}')
for f in ['looks-characters.jpg','looks-drawn.jpg','looks-pixel-paper-motion.jpg','looks-film-styles.jpg']:
    if not os.path.exists(os.path.join(R,'gallery','sheets',f)): bad.append(f'gallery/sheets/{f} missing')
pat=re.compile(rb'(github_pat_[A-Za-z0-9_]{30,}|ghp_[A-Za-z0-9]{30,}|sk-ant-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16})')
for dp,dn,fn in os.walk(R):
    dn[:]=[x for x in dn if x not in ('.git','node_modules','__pycache__')]   # local installs are gitignored; tracked junk is checked via git ls-files
    for f in fn:
        p=os.path.join(dp,f); rel=os.path.relpath(p,R)
        if '__pycache__' in rel or '/node_modules/' in '/'+rel: bad.append(f'junk committed: {rel}'); continue
        try: sz=os.path.getsize(p)
        except OSError: continue
        if sz>95*1024*1024: bad.append(f'too big for GitHub: {rel}')
        if sz<2_000_000 and f.rsplit('.',1)[-1].lower() not in ('png','jpg','jpeg','gif','webp','wav','mp3','mp4','ttf','otf','woff','woff2','glb','sf2','zip','gz','pdf','ico'):
            m=pat.search(open(p,'rb').read())
            if m and b'EXAMPLE' not in m.group(0) and b'xxxx' not in m.group(0) and b'test' not in m.group(0).lower() and b'fake' not in m.group(0).lower() and b'good' not in m.group(0).lower() and not re.search(rb'(.)\1{7,}',m.group(0)): warn.append(f'possible secret in {rel}: {m.group(0)[:12].decode()}... (check it is a fake example)')
try:
    tracked=subprocess.run(['git','-C',R,'ls-files'],capture_output=True,text=True).stdout.splitlines()
    for t in tracked:
        if '__pycache__' in t or '/node_modules/' in '/'+t: bad.append(f'junk committed: {t}')
except Exception: pass
try:
    if subprocess.run(['git','-C',R,'ls-files','--error-unmatch','gallery/thumbs'],capture_output=True).returncode and os.path.isdir(os.path.join(R,'.git')): warn.append('gallery/thumbs not tracked by git yet')
except Exception: pass
print(f'vendor {len(vend)} | modules {len(mods)} | problems {len(bad)} | warnings {len(warn)}')
for b in bad: print('PROBLEM:',b)
for w in warn[:40]: print('warn:',w)
sys.exit(1 if bad else 0)

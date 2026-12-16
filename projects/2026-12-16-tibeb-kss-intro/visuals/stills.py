from playwright.sync_api import sync_playwright
import json,subprocess
c=json.load(open('caps.json'));ts=[1.8]+[c[i][1] for i in (1,2,3,4)]+[c[2][0]-.1,c[5][0]+1.2,14.9]
with sync_playwright() as p:
    g=p.chromium.launch().new_page(viewport={'width':1920,'height':1080})
    e=[];g.on('pageerror',lambda x:e.append(str(x)));g.goto('file:///home/claude/v/video.html');g.evaluate('document.fonts.ready')
    for i,t in enumerate(ts):g.evaluate(f'seek({t})');g.screenshot(path=f's{i}.png')
    print(e)
subprocess.run('ffmpeg -y -v error -i s%d.png -vf scale=640:360,tile=2x4:padding=6 -frames:v 1 sheet.jpg',shell=True)

# Moon edit engine. Runs as one Colab job. MODE: fetch | stills | render | audio
import os, io, json, math, random, subprocess, urllib.request, urllib.parse, wave
import numpy as np

MODE = os.environ.get("MODE", "render")
PICKS = {"apollo": ["as17-134-20466", .42, .5], "pad": ["KSC-01172026-Artemis II_Rollout-8", .5, .5],
 "launch": ["KSC-04012026-Artemis II_Launch-2", .53, .5], "earth": ["SLS_MAF_20260401_ArtemisIILaunch_08", .53, .5],
 "orion": ["art002e041711", .66, .5], "moon": ["art002e019914", .64, .5],
 "earthset": ["art002e021007", .48, .5], "splash": ["KSC-20260410-PH-JNV01_0001", .5, .5]}
OUT = os.environ.get("JOB_OUT", "out"); os.makedirs(OUT, exist_ok=True)
CACHE = "/content/moon_cache" if os.path.isdir("/content") else "cache"; os.makedirs(CACHE, exist_ok=True)
W, H, FPS, BEAT, BEATS, SR = 1080, 1920, 30, 12, 36, 48000   # 150 BPM: 1 beat = 12 frames
TOTAL = BEATS * BEAT

QUERIES = {
 "apollo": "Apollo 17 astronaut flag moon", "pad": "Artemis II SLS rocket launch pad",
 "launch": "Artemis II liftoff", "earth": "Artemis II Earth from Orion",
 "orion": "Artemis II Orion spacecraft", "moon": "Artemis II lunar flyby moon",
 "earthset": "Artemis II Earthset", "splash": "Artemis II splashdown"}

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "moon-edit/1.0"})
    return urllib.request.urlopen(req, timeout=60).read()

def image_bytes(nid):
    p = os.path.join(CACHE, nid.replace("/", "_"))
    if not os.path.exists(p):
        files = json.loads(get("https://images-api.nasa.gov/asset/" + urllib.parse.quote(nid)))
        urls = [i["href"] for i in files["collection"]["items"] if i["href"].lower().endswith((".jpg", ".png"))]
        urls.sort(key=lambda u: next((n for n, k in enumerate(["~large", "~orig", "~medium"]) if k in u), 9))
        open(p, "wb").write(get(urls[0].replace("http://", "https://").replace(" ", "%20")))
    return open(p, "rb").read()

def fetch():
    from PIL import Image, ImageDraw
    sheet = Image.new("RGB", (1600, 300 * len(QUERIES)), "black"); d = ImageDraw.Draw(sheet); meta = {}
    for row, (slot, q) in enumerate(QUERIES.items()):
        url = "https://images-api.nasa.gov/search?media_type=image&q=" + urllib.parse.quote(q)
        items = json.loads(get(url))["collection"]["items"][:8]
        meta[slot] = []
        for it in items:
            if len(meta[slot]) == 5: break
            try:
                info = it["data"][0]; th = next(l["href"] for l in it["links"] if l.get("render") == "image")
                im = Image.open(io.BytesIO(get(th.replace(" ", "%20")))).convert("RGB"); im.thumbnail((316, 270))
            except Exception as e:
                print("skip", e); continue
            col = len(meta[slot]); sheet.paste(im, (col * 320, row * 300 + 24))
            d.text((col * 320 + 4, row * 300 + 6), f"{slot} #{col}", fill="yellow")
            meta[slot].append({"id": info["nasa_id"], "title": info.get("title", "")[:90]})
        for n, m in enumerate(meta[slot]): print(slot, n, m["id"], "|", m["title"])
    sheet.save(os.path.join(OUT, "candidates.jpg"), quality=82)

# ---------------- music (original, synthesized) ----------------
def make_audio(path):
    rng = np.random.default_rng(7); beat = BEAT / FPS; N = int(TOTAL / FPS * SR)
    music = np.zeros(N); drums = np.zeros(N); duck = np.ones(N)
    def T(d): return np.arange(int(d * SR)) / SR
    def add(buf, at, s, g=1.0):
        i = int(at * beat * SR); n = min(len(s), N - i)
        if n > 0: buf[i:i + n] += s[:n] * g
    def noise(d): return rng.standard_normal(int(d * SR))
    t = T(.35); kick = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(48 + 130 * np.exp(-t * 35)) / SR) * np.exp(-t * 9))
    t = T(.18); clap = np.diff(noise(.18), prepend=0) * np.exp(-t * 28)
    t = T(.05); hat = np.diff(np.diff(noise(.05), prepend=0), prepend=0) * np.exp(-t * 90)
    def bell(f):
        t = T(.22); s = np.sign(np.sin(2 * np.pi * f * t)) + np.sign(np.sin(2 * np.pi * f * 1.48 * t))
        return np.convolve(s, np.ones(6) / 6, "same") * np.exp(-t * 16)
    def bass(f, d):
        t = T(d); return np.tanh(2.5 * np.sin(2 * np.pi * f * t)) * np.minimum(1, (d - t) * 30) * np.minimum(1, t * 200)
    notes = [587, 587, 698, 587, 523, 587, 440, 523]
    for h in range(BEATS * 2):                       # melody in half-beats
        b = h / 2
        add(music, b, bell(notes[h % 8]), .10 if b < 8 else .17)
    for b in range(8, 34):
        add(drums, b, kick, .9); add(music, b, bass([73.4, 73.4, 87.3, 65.4][(b // 4) % 4], beat * .95), .38)
        i = int(b * beat * SR); env = 1 - .75 * np.exp(-T(beat) * 14); duck[i:i + len(env)] = env[:max(0, N - i)]
        if b % 2: add(drums, b, clap, .22)
        for k in range(4): add(drums, b + k / 4, hat, .05 if k % 2 else .09)
    for k in range(16): add(drums, 6 + k / 8, clap, .02 + .012 * k)      # build-up roll
    r = noise(8 * beat); add(music, 0, r * np.linspace(0, 1, len(r)) ** 3, .10)
    t = T(1.4); boom = np.sin(2 * np.pi * np.cumsum(35 + 60 * np.exp(-t * 4)) / SR) * np.exp(-t * 2.5)
    add(drums, 8, boom, .8); add(drums, 34, boom, .9)
    for b in [4, 8, 12, 16, 20, 24, 28, 34]:          # whoosh into each cut
        w = noise(.32); w = np.convolve(w, np.ones(12) / 12, "same") * np.linspace(0, 1, len(w)) ** 2
        add(drums, b - .32 / beat, w, .5)
    mix = np.tanh((music * duck + drums) * 1.1) * .85
    mix[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR))
    raw = path + ".raw.wav"
    with wave.open(raw, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32000).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-ar", str(SR), "-ac", "2", path], check=True)
    os.remove(raw)

# ---------------- picture (GPU) ----------------
# shot: start beat, end beat, slot, zoom from, zoom to, pan x, roll degrees, transition INTO this shot
SHOTS = [
 (0, 4, "apollo", 1.05, 1.22, .00, 0, None),     (4, 8, "pad", 1.02, 1.30, .00, 0, "zoom"),
 (8, 12, "launch", 1.45, 1.08, .00, -3, "flash"), (12, 16, "earth", 1.05, 1.25, .04, 4, "shatter"),
 (16, 20, "orion", 1.10, 1.01, -.02, 0, "halftone"), (20, 24, "moon", 1.02, 1.45, .00, -5, "whip"),
 (24, 28, "earthset", 1.25, 1.05, .03, 0, "zoom"), (28, 29, "launch", 1.15, 1.35, 0, 3, "glitch"),
 (29, 30, "earth", 1.35, 1.15, 0, -3, "glitch"),  (30, 31, "orion", 1.15, 1.40, 0, 3, "glitch"),
 (31, 32, "moon", 1.50, 1.25, 0, -3, "glitch"),   (32, 36, "splash", 1.28, 1.04, .00, 0, "halftone")]
TEXT = [(0.5, 4, "1972\nTHE LAST TIME"), (4.5, 8, "54 YEARS\nLATER"), (9, 12, "APRIL\n2026"),
        (16.5, 20, "4 HUMANS\nABOARD"), (24.5, 28, "252,756\nMILES AWAY"), (34, 36, "WE WENT\nBACK.")]

def render(stills):
    import torch, torch.nn.functional as F
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    torch.manual_seed(3); random.seed(3)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    def ten(a): return torch.from_numpy(np.asarray(a).copy()).to(dev).permute(2, 0, 1)[None].float() / 255
    yy, xx = torch.meshgrid(torch.linspace(-1, 1, H, device=dev), torch.linspace(-1, 1, W, device=dev), indexing="ij")
    px, py = (xx + 1) * W / 2, (yy + 1) * H / 2

    depth_model = None
    try:
        from transformers import pipeline
        depth_model = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device=0)
    except Exception as e: print("depth off:", e)

    imgs = {}
    for slot in {s[2] for s in SHOTS}:
        nid, fx, fy = PICKS[slot]
        im = Image.open(io.BytesIO(image_bytes(nid))).convert("RGB")
        r = max(W / im.width, H / im.height) * 1.12
        im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
        cw, ch = int(W * 1.12), int(H * 1.12)
        x = int(min(max(fx * im.width - cw / 2, 0), im.width - cw)); y = int(min(max(fy * im.height - ch / 2, 0), im.height - ch))
        im = im.crop((x, y, x + cw, y + ch))
        dep = torch.zeros(1, 1, H, W, device=dev)
        if depth_model:
            d = depth_model(im)["predicted_depth"].float(); d = d.reshape(1, 1, *d.shape[-2:]).to(dev)
            d = (d - d.min()) / (d.max() - d.min() + 1e-6)
            dep = F.avg_pool2d(F.interpolate(d, (H, W), mode="bilinear"), 21, 1, 10) - .5
        imgs[slot] = (ten(im), dep)

    def warp(img, zoom, tx=0., ty=0., rot=0., disp=None):
        a = math.radians(rot); c, s = math.cos(a), math.sin(a)
        X, Y = xx * W / 2, yy * H / 2
        gx = (c * X - s * Y) / (W / 2) / zoom / 1.12 * 1.0 - tx
        gy = (s * X + c * Y) / (H / 2) / zoom / 1.12 * 1.0 - ty
        if disp is not None: gx = gx + disp[0]; gy = gy + disp[1]
        return F.grid_sample(img, torch.stack([gx, gy], -1)[None], mode="bilinear", padding_mode="reflection", align_corners=False)

    def camera(shot, f):
        start, end, slot, z0, z1, pan, roll, _ = shot
        a, n = start * BEAT, (end - start) * BEAT
        u = (f - a) / n
        u = min(max(u, -.2), 1.2)
        # time remap: fast burst, slow middle, fast exit
        r = u + .11 * math.sin(2 * math.pi * u)
        zoom = z0 + (z1 - z0) * r
        beat_t = (f % BEAT) / FPS
        punch = math.exp(-beat_t * 14) if 8 * BEAT <= f < 34 * BEAT else 0
        zoom *= 1 + .06 * punch
        since = (f - a) / FPS
        k = (1.6 if start == 8 else 1) * math.exp(-max(since, 0) * 7) if start >= 8 else 0
        tx = pan * (r - .5) + .025 * k * math.sin(f * 2.9)
        ty = .018 * k * math.sin(f * 3.7)
        img, dep = imgs[slot]
        disp = (dep[0, 0] * .035 * (r - .5), dep[0, 0] * .012 * math.sin(u * math.pi))
        return warp(img, max(zoom, 1.0), tx, ty, roll * (r - .5) + 1.2 * k * math.sin(f * 2.1), disp)

    def shot_frame(shot, f):     # motion blur: average 5 moments inside the shutter
        return sum(camera(shot, f + o) for o in (-.24, -.12, 0, .12, .24)) / 5

    # shatter shards: jittered grid split into triangles
    GX, GY = 5, 8
    pts = {(i, j): ((i / GX + (random.uniform(-.06, .06) if 0 < i < GX else 0)) * W,
                    (j / GY + (random.uniform(-.04, .04) if 0 < j < GY else 0)) * H)
           for i in range(GX + 1) for j in range(GY + 1)}
    shards = []
    for i in range(GX):
        for j in range(GY):
            q = [pts[i, j], pts[i + 1, j], pts[i + 1, j + 1], pts[i, j + 1]]
            for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                m = Image.new("L", (W, H)); ImageDraw.Draw(m).polygon(tri, fill=255)
                cx, cy = sum(p[0] for p in tri) / 3, sum(p[1] for p in tri) / 3
                shards.append((torch.from_numpy(np.array(m)).to(dev)[None, None].float() / 255,
                               cx / W * 2 - 1, cy / H * 2 - 1, random.uniform(-70, 70), random.uniform(.8, 1.5)))

    def shatter(A, B, p):
        out = B; e = p ** 1.6
        for m, cx, cy, spin, sp in shards:
            a = math.radians(spin * e); c, s = math.cos(a), math.sin(a)
            dx, dy = cx * e * 1.6 * sp, cy * e * 1.2 * sp + 1.1 * e * e
            X, Y = (xx - cx - dx) * W / 2, (yy - cy - dy) * H / 2
            gx = (c * X + s * Y) / (W / 2) + cx; gy = (-s * X + c * Y) / (H / 2) + cy
            g = torch.stack([gx, gy], -1)[None]
            r = F.grid_sample(torch.cat([A, m], 1), g, align_corners=False)
            out = out * (1 - r[:, 3:]) + r[:, :3] * (1 - .25 * e) * r[:, 3:]
        return out

    def zoomblur(img, amt):
        acc = 0
        for i in range(12):
            s = 1 + amt * i / 11
            g = torch.stack([xx / s, yy / s], -1)[None]
            acc = acc + F.grid_sample(img, g, padding_mode="reflection", align_corners=False)
        return acc / 12

    def whip(img, shift, blur):
        acc = 0
        for i in range(14):
            g = torch.stack([xx + shift + blur * (i / 13 - .5), yy], -1)[None]
            acc = acc + F.grid_sample(img, g, padding_mode="reflection", align_corners=False)
        return acc / 14

    def halftone(A, B, p):
        c = 54.0
        u, v = (px + py) / 1.4142, (px - py) / 1.4142
        d = torch.sqrt((torch.remainder(u, c) - c / 2) ** 2 + (torch.remainder(v, c) - c / 2) ** 2)
        rad = ((p * 1.9 - (py / H) * .9).clamp(0, 1)) * c * .75
        m = (rad - d).clamp(0, 1)[None, None]
        edge = ((rad + 5 - d).clamp(0, 1)[None, None] - m).clamp(0, 1)
        col = torch.tensor([1., .45, .1], device=dev).view(1, 3, 1, 1)
        return (A * (1 - m) + B * m) * (1 - edge) + col * edge

    def rgbsplit(img, k):
        s = int(k)
        return img if s == 0 else torch.cat([torch.roll(img[:, :1], s, 3), img[:, 1:2], torch.roll(img[:, 2:], -s, 3)], 1)

    def glitch(img, k, f):
        out = img.clone(); g = random.Random(f)
        for _ in range(14):
            y = g.randrange(0, H - 120); h = g.randrange(12, 120)
            out[:, :, y:y + h] = torch.roll(out[:, :, y:y + h], g.randrange(-130, 130), 3)
        return rgbsplit(out, 28 * k)

    lum_w = torch.tensor([.299, .587, .114], device=dev).view(1, 3, 1, 1)
    def grade(img):
        img = img.clamp(0, 1)
        img = img + .55 * (img * img * (3 - 2 * img) - img)                       # contrast
        lum = (img * lum_w).sum(1, keepdim=True)
        img = lum + (img - lum) * 1.18
        sh, hi = (1 - lum) ** 2, lum ** 2
        img = img + sh * torch.tensor([-.025, .012, .045], device=dev).view(1, 3, 1, 1) \
                  + hi * torch.tensor([.05, .012, -.04], device=dev).view(1, 3, 1, 1)
        small = F.interpolate((img - .82).clamp(0, 1), scale_factor=.125, mode="bilinear")
        for _ in range(3): small = F.avg_pool2d(small, 9, 1, 4)
        img = 1 - (1 - img.clamp(0, 1)) * (1 - (F.interpolate(small, (H, W), mode="bilinear") * .6).clamp(0, 1))   # glow
        vig = 1 - .32 * ((xx ** 2 + yy ** 2) / 2) ** 1.4
        return img * vig

    fpath = os.path.join(CACHE, "Anton.ttf")
    if not os.path.exists(fpath):
        open(fpath, "wb").write(get("https://raw.githubusercontent.com/google/fonts/main/ofl/anton/Anton-Regular.ttf"))
    labels = []
    for a, b, s in TEXT:
        size = 170
        while True:
            font = ImageFont.truetype(fpath, size)
            box = ImageDraw.Draw(Image.new("L", (1, 1))).multiline_textbbox((0, 0), s, font=font, align="center", stroke_width=4)
            if box[2] - box[0] <= 740: break
            size -= 6
        im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
        ly = 430 if s.startswith("4 HUMANS") else 1090
        d.multiline_text((W / 2, ly), s, font=font, anchor="mm", align="center", fill="white", stroke_width=4, stroke_fill="black")
        t = ten(im); labels.append((a * BEAT, b * BEAT, t, ly / H * 2 - 1))

    def overlay(img, f):
        for a, b, t, cy in labels:
            if a <= f < b:
                u = min((f - a) / 6, 1); s = 1 + 1.1 * (1 - u) ** 3
                g = torch.stack([xx / s, (yy - cy) / s + cy], -1)[None]
                l = F.grid_sample(t, g, align_corners=False)
                al = l[:, 3:] * min(u * 2, 1)
                col = rgbsplit(l[:, :3], 14 * (1 - u))
                img = img * (1 - al) + col * al
        return img

    def frame(f):
        i = next(n for n, s in enumerate(SHOTS) if s[0] * BEAT <= f < s[1] * BEAT)
        shot = SHOTS[i]; a = shot[0] * BEAT; kind = shot[7]; since = f - a
        img = shot_frame(shot, f)
        nxt = SHOTS[i + 1] if i + 1 < len(SHOTS) else None
        to_end = shot[1] * BEAT - f
        if nxt and nxt[7] == "zoom" and to_end <= 4: img = zoomblur(img, .5 * (1 - (to_end - 1) / 4))
        if nxt and nxt[7] == "whip" and to_end <= 5: k = 1 - (to_end - 1) / 5; img = whip(img, k * k * .9, k * .8)
        if kind == "zoom" and since < 5: img = zoomblur(img, .45 * (1 - since / 5))
        if kind == "whip" and since < 6: k = 1 - since / 6; img = whip(img, -k * k * .9, k * .8)
        if kind == "shatter" and since < 11: img = shatter(shot_frame(SHOTS[i - 1], a - 1), img, (since + 1) / 12)
        if kind == "halftone" and since < 9: img = halftone(shot_frame(SHOTS[i - 1], a - 1), img, (since + 1) / 10)
        if kind == "glitch" and since < 4: img = glitch(img, 1 - since / 4, f)
        img = grade(img)
        if 8 * BEAT <= f < 34 * BEAT: img = rgbsplit(img, 7 * math.exp(-(f % BEAT) / 2.5))
        img = overlay(img, f)
        if kind == "flash" and since < 8: img = img + .75 * (1 - since / 8) ** 2
        if f >= 34 * BEAT and f < 34 * BEAT + 5: img = img + (1 - (f - 34 * BEAT) / 5) * .7
        img = img + torch.randn(1, 1, H, W, device=dev) * .022
        return (img.clamp(0, 1)[0].permute(1, 2, 0) * 255).byte().cpu().numpy()

    if stills:
        picks = [30, 75, 99, 130, 148, 175, 196, 215, 243, 280, 310, 338, 372, 390, 420]
        sheet = Image.new("RGB", (1350, 1440))
        for n, f in enumerate(picks):
            sheet.paste(Image.fromarray(frame(f)).resize((270, 480), Image.LANCZOS), (n % 5 * 270, n // 5 * 480))
        sheet.save(os.path.join(OUT, "stills.jpg"), quality=85); return

    audio = os.path.join(CACHE, "beat.m4a"); make_audio(audio)
    out = os.path.join(OUT, "moon_edit.mp4")
    def encode(codec):
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
              "-r", str(FPS), "-i", "-", "-i", audio, "-c:v", codec, "-b:v", "11M", "-maxrate", "13M", "-bufsize", "22M",
              "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        for f in range(TOTAL):
            p.stdin.write(frame(f).tobytes())
            if f % 60 == 0: print("frame", f, flush=True)
        p.stdin.close(); assert p.wait() == 0
    try: encode("h264_nvenc")
    except Exception as e: print("nvenc failed, using x264:", e); encode("libx264")
    print("size MB", round(os.path.getsize(out) / 1e6, 1))

if MODE == "fetch": fetch()
elif MODE == "audio": make_audio(os.path.join(OUT, "beat.m4a"))
else: render(MODE == "stills")

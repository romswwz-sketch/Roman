"""Генератор Shorts для канала «Каска и правила».
Использование: python3 make_video.py episode.json
"""
import json, subprocess, sys, os, math, wave, struct
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
YEL, BLK, WHT = (255, 196, 0), (18, 18, 18), (245, 245, 245)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def wrap(d, text, font, maxw):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=font) <= maxw: cur = t
            else: lines.append(cur); cur = w
        lines.append(cur)
    return lines

def stripes(d, y, h):
    d.rectangle([0, y, W, y + h], fill=YEL)
    for x in range(-h, W + h, 80):
        d.polygon([(x, y + h), (x + 40, y + h), (x + 40 + h, y), (x + h, y)], fill=BLK)

def helmet(d, cx, cy, r):
    d.pieslice([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=YEL)
    d.rectangle([cx - r - 30, cy - 8, cx + r + 30, cy + 18], fill=YEL)
    d.rectangle([cx - 14, cy - r, cx + 14, cy - 8], fill=(220, 160, 0))

def slide(s, idx, total, channel, path):
    im = Image.new("RGB", (W, H), BLK); d = ImageDraw.Draw(im)
    stripes(d, 0, 70); stripes(d, H - 70, 70)
    helmet(d, W // 2, 330, 120)
    d.text((W // 2, 420), channel.upper(), font=ImageFont.truetype(FB, 44), fill=YEL, anchor="mt")
    y = 640
    if s.get("num"):
        d.rounded_rectangle([W//2-90, y-10, W//2+90, y+150], 30, fill=YEL)
        d.text((W // 2, y + 70), str(s["num"]), font=ImageFont.truetype(FB, 120), fill=BLK, anchor="mm")
        y += 220
    f = ImageFont.truetype(FB, s.get("size", 76))
    for ln in wrap(d, s["title"], f, W - 140):
        d.text((W // 2, y), ln, font=f, fill=WHT if not s.get("accent") else YEL, anchor="mt"); y += int(f.size * 1.25)
    if s.get("text"):
        y += 40; f2 = ImageFont.truetype(FR, 52)
        for ln in wrap(d, s["text"], f2, W - 160):
            d.text((W // 2, y), ln, font=f2, fill=(200, 200, 200), anchor="mt"); y += 70
    # прогресс
    bw = (W - 200) / total
    for i in range(total):
        d.rectangle([100 + i*bw + 4, H - 130, 100 + (i+1)*bw - 4, H - 118], fill=YEL if i <= idx else (70, 70, 70))
    im.save(path)

def music(path, dur):
    # простой спокойный фон: аккорды синусами (без авторских прав)
    sr = 44100; chords = [(220, 277.2, 329.6), (196, 246.9, 293.7), (174.6, 220, 261.6), (196, 246.9, 293.7)]
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        buf = bytearray()
        for n in range(int(sr * dur)):
            t = n / sr; c = chords[int(t / 2) % 4]; ph = (t % 2) / 2
            env = min(1, ph * 8) * (1 - ph * 0.5)
            v = sum(math.sin(2 * math.pi * f * t) for f in c) / 3 * env * 0.18
            v *= min(1, t / 1.5, (dur - t) / 1.5)
            buf += struct.pack("<h", int(v * 32767))
        w.writeframes(bytes(buf))

def main(ep_path):
    ep = json.load(open(ep_path, encoding="utf-8"))
    out_dir = os.path.dirname(os.path.abspath(ep_path)); work = os.path.join(out_dir, "build"); os.makedirs(work, exist_ok=True)
    slides = ep["slides"]; fade = 0.5
    durs = [s.get("dur", 5) for s in slides]
    clips = []
    for i, s in enumerate(slides):
        png = f"{work}/s{i}.png"; slide(s, i, len(slides), ep["channel"], png)
        mp4 = f"{work}/s{i}.mp4"; frames = int(durs[i] * FPS)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", png, "-vf",
            f"scale=1188:2112,zoompan=z='1+0.06*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS}",
            "-frames:v", str(frames), "-c:v", "libx264", "-pix_fmt", "yuv420p", mp4], check=True)
        clips.append(mp4)
    total = sum(durs) - fade * (len(durs) - 1)
    wav = f"{work}/music.wav"; music(wav, total)
    inputs = sum([["-i", c] for c in clips], [])
    fc, last, off = [], "[0:v]", 0
    for i in range(1, len(clips)):
        off += durs[i - 1] - fade
        fc.append(f"{last}[{i}:v]xfade=transition=fade:duration={fade}:offset={off:.2f}[v{i}]"); last = f"[v{i}]"
    out = os.path.join(out_dir, ep.get("output", "video.mp4"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-i", wav, "-filter_complex", ";".join(fc),
        "-map", last, "-map", f"{len(clips)}:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out], check=True)
    print("Готово:", out, f"({total:.1f} c)")

if __name__ == "__main__":
    main(sys.argv[1])

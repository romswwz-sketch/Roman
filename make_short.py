"""Shorts в стиле «Каска и Правила».
python3 make_short.py episode.json
В JSON у каждого слайда можно указать "bg": путь к фото/видео со стройки (иначе тёмный фон).
Логотип: файл logo.png рядом со скриптом (если нет, рисуется временный значок).
"""
import json, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from make_video import music, wrap, W, H, FPS
YEL, RED, BLK, WHT = (255, 200, 0), (214, 30, 30), (0, 0, 0), (255, 255, 255)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
HERE = os.path.dirname(os.path.abspath(__file__))

def logo(size):
    p = os.path.join(HERE, "logo.png")
    if os.path.exists(p):
        im = Image.open(p).convert("RGBA").resize((size, size))
    else:
        im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = size // 2
        d.ellipse([0, 0, size - 1, size - 1], fill=BLK, outline=WHT, width=6)
        d.pieslice([r - 70, r - 80, r + 70, r + 60], 180, 360, fill=YEL)
        d.rectangle([r - 85, r - 12, r + 85, r + 4], fill=YEL)
        d.line([(r - 30, r + 35), (r - 5, r + 60), (r + 40, r + 15)], fill=WHT, width=14)
    m = Image.new("L", (size, size), 0); ImageDraw.Draw(m).ellipse([0, 0, size - 1, size - 1], fill=255)
    im.putalpha(Image.composite(im.getchannel("A"), m, m)); return im

def bg_image(path):
    if path and os.path.exists(path):
        if path.lower().endswith((".mp4", ".mov")):
            tmp = path + ".frame.png"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1", "-i", path, "-frames:v", "1", tmp], check=True); path = tmp
        im = Image.open(path).convert("RGB"); s = max(W / im.width, H / im.height)
        im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1))
        l, t = (im.width - W) // 2, (im.height - H) // 2
        return im.crop((l, t, l + W, t + H))
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        c = int(40 + 25 * y / H); d.line([(0, y), (W, y)], fill=(c, c - 5, c - 15))
    for x in range(-H, W, 140):  # силуэт лесов
        d.line([(x, H), (x + H, 0)], fill=(60, 55, 45), width=3)
    return im

def frame(ep, s, path):
    im = bg_image(s.get("bg")); d = ImageDraw.Draw(im)
    # заголовок
    ft = ImageFont.truetype(FB, 118); y = 150
    for ln in wrap(d, ep["title"].upper(), ft, W - 100):
        d.text((W // 2, y), ln, font=ft, fill=YEL, anchor="mt", stroke_width=10, stroke_fill=BLK); y += 140
    # красная плашка
    fp = ImageFont.truetype(FB, 46); tw = d.textlength(ep["plashka"], font=fp)
    d.rounded_rectangle([W//2 - tw/2 - 30, y + 20, W//2 + tw/2 + 30, y + 100], 12, fill=RED)
    d.text((W // 2, y + 60), ep["plashka"], font=fp, fill=WHT, anchor="mm")
    # текст слайда в тёмном блоке
    fs = ImageFont.truetype(FB, 58); lines = wrap(d, s["text"], fs, W - 220)
    bh = len(lines) * 78 + 60; top = H - 520 - bh
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle([80, top, W - 80, top + bh], 24, fill=(0, 0, 0, 175))
    im = Image.alpha_composite(im.convert("RGBA"), ov); d = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        d.text((W // 2, top + 30 + i * 78), ln, font=fs, fill=WHT, anchor="mt")
    lg = logo(220); im.alpha_composite(lg, (W // 2 - 110, H - 400))
    im.convert("RGB").save(path)

def main(p):
    ep = json.load(open(p, encoding="utf-8")); out_dir = os.path.dirname(os.path.abspath(p))
    work = os.path.join(out_dir, "build"); os.makedirs(work, exist_ok=True)
    sl = ep["slides"]; durs = [s.get("dur", 4) for s in sl]; fade = 0.4; clips = []
    for i, s in enumerate(sl):
        png = f"{work}/k{i}.png"; frame(ep, s, png); n = int(durs[i] * FPS); mp4 = f"{work}/k{i}.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", png, "-vf",
            f"scale=1188:2112,zoompan=z='1+0.05*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}",
            "-frames:v", str(n), "-c:v", "libx264", "-pix_fmt", "yuv420p", mp4], check=True); clips.append(mp4)
    total = sum(durs) - fade * (len(durs) - 1); wav = f"{work}/m.wav"; music(wav, total)
    fc, last, off = [], "[0:v]", 0
    for i in range(1, len(clips)):
        off += durs[i - 1] - fade; fc.append(f"{last}[{i}:v]xfade=transition=fade:duration={fade}:offset={off:.2f}[v{i}]"); last = f"[v{i}]"
    out = os.path.join(out_dir, ep["output"])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *sum([["-i", c] for c in clips], []), "-i", wav,
        "-filter_complex", ";".join(fc), "-map", last, "-map", f"{len(clips)}:a", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-shortest", out], check=True)
    print("Готово:", out, f"({total:.1f} c)")

if __name__ == "__main__": main(sys.argv[1])

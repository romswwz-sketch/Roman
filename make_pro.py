"""Shorts «Каска и Правила»: Pexels-видео + нейроголос + фирменный стиль.
python3 make_pro.py episode.json
Поля слайда: "text" (на экране), "voice" (что говорит голос, по умолчанию = text), "query" (что искать на Pexels, по-английски).
"""
import json, subprocess, sys, os, urllib.request, urllib.parse, random
from PIL import Image, ImageDraw, ImageFont
from make_video import wrap, W, H
from make_short import logo, YEL, RED, BLK, WHT, FB
FPS = 30
VOICE = os.environ.get("VOICE", "ru-RU-DmitryNeural")
PROXY = os.environ.get("HTTPS_PROXY", "")

def run(*a): subprocess.run(a, check=True)
def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))

def tts(text, out, rate="+8%", pitch="+0Hz"):
    cmd = [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tts_run.py"), "--voice", VOICE, f"--rate={rate}", f"--pitch={pitch}", "--text", text, "--write-media", out]
    if PROXY: cmd[2:2] = ["--proxy", PROXY]
    import time
    if os.path.exists(out) and os.path.getsize(out) > 1000: return
    for k in range(8):
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 0 and os.path.getsize(out) > 1000: return
        print("Озвучка, попытка", k + 1, ":", r.stderr.strip()[-300:], flush=True)
        time.sleep(10 + 10 * k)
    raise RuntimeError("Озвучка не удалась: " + text)

def pixabay(query, out, used, pid=None):
    key = os.environ.get("PIXABAY_KEY")
    if not key: raise RuntimeError("Нет переменной PIXABAY_KEY")
    params = {"key": key, "id": pid} if pid else {"key": key, "q": query, "per_page": 20, "safesearch": "true"}
    url = "https://pixabay.com/api/videos/?" + urllib.parse.urlencode(params)
    hits = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "kaska-shorts"}), timeout=30))["hits"]
    if not hits and query != "construction site":
        return pixabay("construction site", out, used)
    hits = [h for h in hits if h["id"] not in used] or hits
    h = hits[0] if pid else random.choice(hits[:3]); used.add(h["id"])
    v = h["videos"]; f = next((v[k] for k in ("large", "medium", "small") if v.get(k, {}).get("url")), None)
    req = urllib.request.Request(f["url"], headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as r, open(out, "wb") as fo: fo.write(r.read())
    return {"id": h["id"], "author": h["user"], "url": h["pageURL"]}

def pexels(query, out, used):
    url = "https://api.pexels.com/videos/search?" + urllib.parse.urlencode({"query": query, "orientation": "portrait", "per_page": 15, "size": "medium"})
    req = urllib.request.Request(url, headers={"Authorization": "proxy-injected", "User-Agent": "kaska-shorts"})
    vids = json.load(urllib.request.urlopen(req, timeout=30))["videos"]
    vids = [v for v in vids if v["id"] not in used] or vids
    v = vids[0] if len(vids) < 3 else random.choice(vids[:5]); used.add(v["id"])
    files = sorted([f for f in v["video_files"] if f.get("height") and f["height"] >= 1280 and f["height"] <= 2160], key=lambda f: f["height"])
    f = files[0] if files else max(v["video_files"], key=lambda f: f.get("height") or 0)
    urllib.request.urlretrieve(f["link"], out)
    return {"id": v["id"], "author": v["user"]["name"], "url": v["url"]}

FT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FC = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FSYM = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
GREEN, RED2 = (60, 220, 70), (235, 45, 45)
STYLE = {"intro": (YEL, ""), "ok": (GREEN, "✓ "), "bad": (RED2, "✗ "), "case": (RED2, "⚠ "), "outro": (YEL, "")}

def hazard(d, y, h):
    d.rectangle([0, y, W, y + h], fill=YEL)
    for x in range(-h, W + h, 64):
        d.polygon([(x, y + h), (x + 32, y + h), (x + 32 + h, y), (x + h, y)], fill=BLK)

def title_line(d, x, y, sym, txt, font, sfont, color):
    sw = d.textlength(sym, font=sfont) if sym else 0; tw = d.textlength(txt, font=font); x0 = x - (sw + tw) / 2
    if sym: d.text((x0, y + 4), sym, font=sfont, fill=color, stroke_width=8, stroke_fill=BLK)
    d.text((x0 + sw, y), txt, font=font, fill=color, stroke_width=8, stroke_fill=BLK)

def overlay(ep, s, path, credit):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(560):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(110 * (1 - y / 560))))
    if ep.get("stripe", False): hazard(d, 0, 56)
    kind = s.get("type", "intro"); color, sym = STYLE.get(kind, STYLE["intro"])
    title = (s.get("title") or ep["title"]).upper()
    ft = ImageFont.truetype(FT, 84); sf = ImageFont.truetype(FSYM, 80); y = 175
    lines = wrap(d, title, ft, W - 140 - (70 if sym else 0))
    for i, ln in enumerate(lines):
        title_line(d, W // 2, y, sym if i == 0 else "", ln, ft, sf, color); y += 100
    if kind == "outro":
        f2 = ImageFont.truetype(FT, 64); d.text((W // 2, y + 5), "Каска и Правила", font=f2, fill=YEL, anchor="mt", stroke_width=7, stroke_fill=BLK)
        im.alpha_composite(logo(300), (W // 2 - 150, 780))
    if s.get("tag"):
        fg = ImageFont.truetype(FC, 40); t = "● " + s["tag"]; tw = d.textlength(t, font=fg)
        d.rounded_rectangle([W//2 - tw/2 - 24, y + 20, W//2 + tw/2 + 24, y + 86], 33, fill=(0, 0, 0, 190), outline=RED2, width=4)
        d.text((W // 2, y + 53), t, font=fg, fill=WHT, anchor="mm")
    fs = ImageFont.truetype(FC, 46); lines = wrap(d, s["text"], fs, W - 260)
    lw = max(d.textlength(l, font=fs) for l in lines); bh = len(lines) * 60 + 44; top = 1560 - bh
    d.rounded_rectangle([W//2 - lw/2 - 34, top, W//2 + lw/2 + 34, top + bh], 16, fill=(10, 10, 10, 205))
    for i, ln in enumerate(lines):
        d.text((W // 2, top + 22 + i * 60), ln, font=fs, fill=WHT, anchor="mt")
    if credit: d.text((64, 1775), credit, font=ImageFont.truetype(FC, 26), fill=(235, 235, 235))
    im.save(path)

def main(p):
    ep = json.load(open(p, encoding="utf-8")); base = os.path.dirname(os.path.abspath(p))
    work = os.path.join(base, "build", os.path.splitext(os.path.basename(p))[0]); os.makedirs(work, exist_ok=True)
    used, credits, parts = set(), [], []
    for i, s in enumerate(ep["slides"]):
        a = f"{work}/a{i}.mp3"; tts(s.get("voice", s["text"]), a, s.get("rate", "+8%"), s.get("pitch", "+0Hz")); d = dur(a) + 0.35
        bg = s.get("bg") or f"{work}/bg{i}.mp4"
        if s.get("pids"):
            srcs = []
            for k, pid in enumerate(s["pids"]):
                src = f"{work}/bg{i}_{k}.mp4"
                if not os.path.exists(src): credits.append(pixabay(None, src, used, pid))
                srcs.append(src)
            n = len(srcs); seg = d / n; ins = []; fl = []
            for k, src in enumerate(srcs):
                ins += ["-ss", "0.5", "-stream_loop", "-1", "-i", src]
                fl.append(f"[{k}:v]trim=duration={seg:.2f},setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1[c{k}]")
            fl.append("".join(f"[c{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=0[o]")
            run("ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", ";".join(fl), "-map", "[o]", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", bg)
        elif not s.get("bg") and not os.path.exists(bg):
            credits.append(pixabay(s.get("query", ep.get("query", "construction site")), bg, used, s.get("pid")))
        ov = f"{work}/o{i}.png"; overlay(ep, s, ov, ep.get("credit", ""))
        out = f"{work}/p{i}.mp4"
        run("ffmpeg", "-y", "-loglevel", "error", *(["-loop","1"] if bg.endswith(".png") else ["-stream_loop","-1"]), "-i", bg, "-loop", "1", "-i", ov, "-i", a,
            "-filter_complex", f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1[b];[b][1:v]overlay=0:0[v];[2:a]apad[aa]",
            "-map", "[v]", "-map", "[aa]", "-t", f"{d:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "44100", "-ac", "2", out)
        parts.append(out)
    lst = f"{work}/list.txt"; open(lst, "w").write("".join(f"file '{x}'\n" for x in parts))
    out = os.path.join(base, ep["output"])
    run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out)
    desc = ep.get("youtube_description", "") + "\n\nВидео: Pixabay — " + ", ".join(sorted({c["author"] for c in credits}))
    open(os.path.splitext(out)[0] + "_youtube.txt", "w").write(ep.get("youtube_title", ep["title"]) + "\n\n" + desc + "\n")
    print("Готово:", out, f"({dur(out):.1f} c)")

if __name__ == "__main__": main(sys.argv[1])

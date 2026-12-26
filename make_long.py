"""Длинный ролик 16:9 (1920x1080) «Каска и Правила»: те же схемы make_info, голос, субтитры по словам, звук, главы.
Использование (из папки ролика, где лежат slides.py и scenes.py):  python3 <корень проекта>/make_long.py .
  slides.py: S = [(тип, заголовок, плашка, голос, shots, доп), ...]
     тип: intro | chapter | case | bad | ok | outro;  доп: boom_frac, memo (список [(текст, слово)]), sub (подзаголовок главы)
  scenes.py: SC = {"имя": {"els": [...], "cam": {...}}}  — элементы как в make_info.py, кадр 1920x1080
Выход: <id>.mp4, <id>_oblozhka.jpg (1280x720), <id>_glavy.txt (тайминги глав для описания YouTube).
"""
import hashlib, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import make_info; make_info.set_size(1920, 1080)
import make_pro, make_v3, make_ai
from make_pro import run, dur, logo, YEL, BLK, WHT, STYLE, FT, FC, FSYM, RED2, GREEN
W, H, FPS = 1920, 1080, 30
CAP_Y = 905  # верх субтитров

def rate_pitch(t): return {"case": ("-5%", "-2Hz"), "outro": ("+0%", "-2Hz")}.get(t, ("+8%", "+0Hz"))

def audio_path(work, voice, t):
    r, p = rate_pitch(t); h = hashlib.md5(f"{voice}|{r}|{p}|{make_pro.VOICE}".encode()).hexdigest()[:12]
    return os.path.join(work, "audio", f"{h}.mp3"), r, p

def F(path, size): return ImageFont.truetype(path, size)

def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]

# ---------- оформление ----------
def hazard(d, y, h):
    d.rectangle([0, y, W, y + h], fill=YEL)
    for x in range(-h, W + h, 64): d.polygon([(x, y + h), (x + 32, y + h), (x + 32 + h, y), (x + h, y)], fill=BLK)

def title_png(s, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if s["type"] == "chapter":
        d.rectangle([0, 0, W, H], fill=(0, 0, 0, 120)); hazard(d, 0, 34); hazard(d, H - 34, 34)
        f1 = F(FT, 190); d.text((W // 2, 430), s["title"].upper(), font=f1, fill=YEL, anchor="mm", stroke_width=14, stroke_fill=BLK)
        if s.get("sub"): d.text((W // 2, 610), s["sub"].upper(), font=F(FT, 90), fill=WHT, anchor="mm", stroke_width=10, stroke_fill=BLK)
        im.save(path); return
    for y in range(260): d.line([(0, y), (W, y)], fill=(0, 0, 0, int(140 * (1 - y / 260))))
    color, sym = STYLE.get(s["type"], STYLE["intro"]); ft = F(FT, 70); sf = F(FSYM, 66); x = 60; y = 40
    if sym: d.text((x, y + 4), sym, font=sf, fill=color, stroke_width=8, stroke_fill=BLK); x += d.textlength(sym, font=sf)
    d.text((x, y), s["title"].upper(), font=ft, fill=color, stroke_width=8, stroke_fill=BLK)
    badge = s.get("tag") or s.get("ref")
    if badge:
        fg = F(FC, 40); t = ("● " if s.get("tag") else "") + badge; tw = d.textlength(t, font=fg)
        d.rounded_rectangle([60, 140, 60 + tw + 48, 204], 32, fill=(0, 0, 0, 200), outline=RED2 if s.get("tag") else YEL, width=4)
        d.text((84, 172), t, font=fg, fill=WHT, anchor="lm")
    if s["type"] == "outro":
        im.alpha_composite(logo(300), (190, 300)); d.text((340, 660), "Каска и Правила", font=F(FT, 72), fill=YEL, anchor="mm", stroke_width=8, stroke_fill=BLK)
    im.save(path)

def memo_pngs(s, work, i):
    """Памятка: панель слева, пункты появляются по одному (возвращает [(png, слово)])."""
    out = []; items = s["memo"]; f = F(FT, 44); sf = F(FSYM, 46)
    for k in range(len(items) + 1):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([40, 190, 1180, 860], 30, fill=(0, 0, 0, 185))
        for j, (txt, _) in enumerate(items[:k]):
            y = 225 + j * 104; d.text((80, y), "✓", font=sf, fill=GREEN); d.text((150, y + 2), txt, font=f, fill=WHT)
        p = f"{work}/memo{i}_{k}.png"; im.save(p); out.append((p, items[k - 1][1] if k else None))
    return out

HIL = make_v3.HIL
def caption_png(ch, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(CAP_Y - 90, H): d.line([(0, y), (W, y)], fill=(0, 0, 0, int(150 * (y - CAP_Y + 90) / (H - CAP_Y + 90))))
    f = F(FT, 66); lines = wrap(d, " ".join(w for w, _, _ in ch), f, W - 200); y = CAP_Y + (40 if len(lines) == 1 else 0)
    for ln in lines[:2]:
        x = W / 2 - d.textlength(ln, font=f) / 2
        for w in ln.split():
            d.text((x, y), w, font=f, fill=YEL if HIL.search(w) else WHT, stroke_width=8, stroke_fill=BLK); x += d.textlength(w + " ", font=f)
        y += 78
    im.save(path)

# ---------- сборка ----------
def build_bg(SC, work, i, plan, wt):
    parts = []
    for k, (rng, t0, dst) in enumerate(plan):
        out = f"{work}/bg{i}_{k}.mp4"
        if not os.path.exists(out): make_info.render(SC[rng[5:]], out, dst, make_ai.word_clock(wt, t0))
        parts.append(out)
    if len(parts) == 1: return parts[0]
    fc = "".join(f"[{k}:v]" for k in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=0[v]"
    out = f"{work}/bg{i}.mp4"
    run("ffmpeg", "-y", "-loglevel", "error", *sum((["-i", x] for x in parts), []), "-filter_complex", fc, "-map", "[v]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out)
    return out

def scene_video(s, i, work, SC, fx):
    a, r, p = audio_path(work, s["voice"], s["type"]); make_pro.tts(s["voice"], a, r, p)
    d = dur(a) + (0.7 if s["type"] == "chapter" else 0.45)
    out = f"{work}/v_{i}.mp4"
    if os.path.exists(out): return out, d
    plan, wt = make_ai.shot_plan(s, a, d); bg = build_bg(SC, work, i, plan, wt)
    tp = f"{work}/t{i}.png"; title_png(s, tp)
    ins = ["-i", bg, "-loop", "1", "-i", tp]; fc = [f"[0:v]fps={FPS},setsar=1[b0]"]; last = "b0"; n = 2
    if s["type"] == "bad":
        fc.append(f"[{last}]drawbox=x=0:y=0:w=iw:h=ih:color=red@0.35:t=fill:enable='lt(t,0.18)'[bf]"); last = "bf"
    if s["type"] == "chapter":
        fc.append(f"[{last}][1:v]overlay=x=0:y=0:format=auto,fade=t=in:st=0:d=0.15[bt]"); last = "bt"
    else:
        fc.append(f"[{last}][1:v]overlay=x='if(lt(t,0.22),-1100+1100*t/0.22,0)':y=0:eval=frame[bt]"); last = "bt"
    if s.get("memo"):
        clock = make_ai.word_clock(make_v3.word_times(s["voice"], a), 0); pngs = memo_pngs(s, work, i)
        times = [0.0] + [clock(wd) for _, wd in pngs[1:]] + [d]
        for k, (pp, _) in enumerate(pngs):
            ins += ["-loop", "1", "-i", pp]; fc.append(f"[{last}][{n}:v]overlay=0:0:enable='between(t,{times[k]:.2f},{times[k+1]:.2f})'[m{k}]"); last = f"m{k}"; n += 1
    if s["type"] != "chapter":
        caps = make_v3.chunks(make_v3.word_times(s["voice"], a))
        for k, ch in enumerate(caps):
            cp = f"{work}/c{i}_{k}.png"; caption_png(ch, cp); ins += ["-loop", "1", "-i", cp]
            t0 = ch[0][1]; t1 = caps[k + 1][0][1] if k + 1 < len(caps) else d
            fc.append(f"[{last}][{n}:v]overlay=0:0:enable='between(t,{t0:.2f},{t1:.2f})'[v{k}]"); last = f"v{k}"; n += 1
    ins += ["-i", a, "-i", fx["whoosh"]]; mix = [f"[{n}:a]adelay=120|120,apad[va]", f"[{n+1}:a]volume={0.9 if s['type'] == 'chapter' else 0.5}[wh]"]
    streams = "[va][wh]"; hits = []
    if s["type"] in ("bad", "chapter"): hits.append((fx["hit"], 0))
    if s.get("boom_frac") is not None: hits.append((fx["boom"], int(s["boom_frac"] * d * 1000)))
    for j, (f, ms) in enumerate(hits):
        ins += ["-i", f]; mix.append(f"[{n+2+j}:a]adelay={ms}|{ms}[h{j}]"); streams += f"[h{j}]"
    mix.append(f"{streams}amix={2+len(hits)}:normalize=0:duration=first[aout]")
    run("ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", ";".join(fc + mix), "-map", f"[{last}]", "-map", "[aout]",
        "-t", f"{d:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-ar", "44100", "-ac", "2", out)
    return out, d

def thumb(SC, scene, l1, l2, badge, out):
    fr = out + ".frame.png"; make_info.render(SC[scene], None, 0, still_path=fr)
    im = Image.open(fr).convert("RGBA"); d = ImageDraw.Draw(im)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(sh)
    for x in range(1100): g.line([(x, 0), (x, H)], fill=(0, 0, 0, int(215 * (1 - x / 1100))))
    im.alpha_composite(sh); d = ImageDraw.Draw(im)
    def fit(t, size, maxw):
        while F(FT, size).getlength(t) > maxw: size -= 4
        return F(FT, size)
    d.text((70, 120), l1, font=fit(l1, 230, 1050), fill=YEL, stroke_width=14, stroke_fill=BLK)
    d.text((70, 400), l2, font=fit(l2, 150, 1050), fill=WHT, stroke_width=12, stroke_fill=BLK)
    fb = fit(badge, 90, 900); tw = fb.getlength(badge)
    d.rounded_rectangle([70, 660, 70 + tw + 80, 800], 30, fill=RED2, outline=WHT, width=6); d.text((110, 730), badge, font=fb, fill=WHT, anchor="lm")
    im.alpha_composite(logo(190), (W - 230, 40))
    im.convert("RGB").resize((1280, 720), Image.LANCZOS).save(out, quality=92); os.remove(fr)

def main(work, out_name, S, SC, cover=None):
    os.makedirs(f"{work}/audio", exist_ok=True); fx = make_v3.sfx(work); parts, chapters, t = [], [], 0.0
    for i, s in enumerate(S):
        v, d = scene_video(s, i, work, SC, fx); real = dur(v); parts.append(v)
        if s.get("chapter"): chapters.append((t, s["chapter"]))
        t += real; print(f"сцена {i}: {real:.1f} c", flush=True)
    lst = f"{work}/list.txt"; open(lst, "w").write("".join(f"file '{x}'\n" for x in parts))
    joined = f"{work}/joined.mp4"; run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined)
    total = dur(joined); mus = f"{work}/music.wav"; make_v3.music(mus, total)
    out = os.path.join(work, out_name)
    run("ffmpeg", "-y", "-loglevel", "error", "-i", joined, "-i", mus, "-filter_complex",
        "[0:a]asplit[v1][v2];[1:a]volume=0.5[m];[m][v1]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=300[duck];[v2][duck]amix=2:normalize=0,alimiter=limit=0.95[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out + ".tmp.mp4")
    run("ffmpeg", "-y", "-loglevel", "error", "-i", out + ".tmp.mp4", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out)
    os.remove(out + ".tmp.mp4")
    stem = os.path.splitext(out)[0]
    open(stem + "_glavy.txt", "w", encoding="utf-8").write("".join(f"{int(a // 60)}:{int(a % 60):02d} {name}\n" for a, name in chapters))
    if cover: thumb(SC, *cover, stem + "_oblozhka.jpg")
    print("Готово:", out, f"({dur(out):.1f} c)")
    return out, chapters

if __name__ == "__main__":
    work = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "."); sys.path.insert(0, work)
    import build; build.run(work)

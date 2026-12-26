"""v3: «живая» версия Shorts «Каска и Правила».
Субтитры по словам, звуковые эффекты, фоновая музыка, анимация заголовка, вспышки.
Использует голос и кадры, собранные make_pro.py (папка build/<эпизод>).
python3 make_v3.py episode.json
"""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
import make_pro
from make_pro import W, H, FPS, run, dur, wrap, logo, YEL, BLK, WHT, STYLE, title_line, FT, FC, FSYM, RED2

def speech_segments(audio):
    out = subprocess.run(["ffmpeg", "-i", audio, "-af", "silencedetect=n=-38dB:d=0.12", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    total = dur(audio); segs, t = [], 0.0
    for s0, e0 in zip(starts, ends + [total]):
        if s0 > t + 0.05: segs.append((t, s0))
        t = e0
    if t < total - 0.05: segs.append((t, total))
    return segs or [(0, total)]

def word_times(text, audio):
    """Время каждого слова: длина слова по буквам, распределённая по участкам речи (паузы пропускаются)."""
    words = text.split(); segs = speech_segments(audio)
    speech = sum(b - a for a, b in segs); weights = [len(w) + 1.5 for w in words]; tot = sum(weights)
    def at(x):  # x: доля речи -> реальное время
        acc = 0
        for a, b in segs:
            if acc + (b - a) >= x: return a + (x - acc)
            acc += b - a
        return segs[-1][1]
    res, acc = [], 0
    for w, wt in zip(words, weights):
        res.append((w, at(acc / tot * speech), at((acc + wt) / tot * speech))); acc += wt
    return res

def chunks(wt, n=3):
    out, cur = [], []
    for w, a, b in wt:
        cur.append((w, a, b))
        if len(cur) == n or re.search(r"[.?!,:—…]$", w): out.append(cur); cur = []
    if cur: out.append(cur)
    return out

HIL = re.compile(r"(\d|метр|полтора|полуметр|тонн|креплени|нет|никто|погиб|грунт|край|точка|не наоборот)", re.I)

def caption_png(ch, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FT, 82); words = [w for w, _, _ in ch]
    lines = wrap(d, " ".join(words), f, W - 140); y = 1180
    for ln in lines:
        x = W / 2 - d.textlength(ln, font=f) / 2
        for w in ln.split():
            c = YEL if HIL.search(w) else WHT
            d.text((x, y), w, font=f, fill=c, stroke_width=9, stroke_fill=BLK); x += d.textlength(w + " ", font=f)
        y += 100
    im.save(path)

def title_png(ep, s, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(560): d.line([(0, y), (W, y)], fill=(0, 0, 0, int(120 * (1 - y / 560))))
    kind = s.get("type", "intro"); color, sym = STYLE.get(kind, STYLE["intro"])
    ft = ImageFont.truetype(FT, 84); sf = ImageFont.truetype(FSYM, 80); y = 175
    for i, ln in enumerate(wrap(d, (s.get("title") or ep["title"]).upper(), ft, W - 140 - (70 if sym else 0))):
        title_line(d, W // 2, y, sym if i == 0 else "", ln, ft, sf, color); y += 100
    badge = s.get("tag") or s.get("ref")
    if badge:
        fg = ImageFont.truetype(FC, 40); t = ("● " if s.get("tag") else "") + badge; tw = d.textlength(t, font=fg)
        d.rounded_rectangle([W//2 - tw/2 - 24, y + 20, W//2 + tw/2 + 24, y + 86], 33, fill=(0, 0, 0, 190), outline=RED2 if s.get("tag") else YEL, width=4)
        d.text((W // 2, y + 53), t, font=fg, fill=WHT, anchor="mm")
    if s.get("ai_label"):  # честная метка для ИИ-кадров
        fl = ImageFont.truetype(FC, 34); t = "РЕКОНСТРУКЦИЯ (ИИ)"; tw = d.textlength(t, font=fl)
        d.rounded_rectangle([W//2 - tw/2 - 20, 60, W//2 + tw/2 + 20, 116], 28, fill=(0, 0, 0, 170))
        d.text((W // 2, 88), t, font=fl, fill=(230, 230, 230), anchor="mm")
    if kind == "outro":
        f2 = ImageFont.truetype(FT, 64); d.text((W // 2, y + 5), "Каска и Правила", font=f2, fill=YEL, anchor="mt", stroke_width=7, stroke_fill=BLK)
        im.alpha_composite(logo(300), (W // 2 - 150, 700))
    im.save(path)

def sfx(work):
    """Синтез звуков: вжух, удар, фоновый гул с пульсом. Всё своё, без авторских прав."""
    p = {k: f"{work}/sfx_{k}.wav" for k in ("whoosh", "boom", "hit")}
    if not os.path.exists(p["whoosh"]):
        run("ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anoisesrc=d=0.45:c=pink:a=0.6",
            "-af", "highpass=f=400,lowpass=f=5000,afade=t=in:d=0.25,afade=t=out:st=0.25:d=0.2,volume=0.7", "-ar", "44100", "-ac", "2", p["whoosh"])
        run("ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=f=48:d=1.4", "-f", "lavfi", "-i", "anoisesrc=d=0.5:c=brown:a=0.9",
            "-filter_complex", "[0]volume=1.6,afade=t=out:st=0.05:d=1.3[a];[1]lowpass=f=250,afade=t=out:st=0.02:d=0.45[b];[a][b]amix=2:normalize=0,volume=1.3",
            "-ar", "44100", "-ac", "2", p["boom"])
        run("ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=f=90:d=0.35", "-f", "lavfi", "-i", "anoisesrc=d=0.12:c=white:a=0.5",
            "-filter_complex", "[0]afade=t=out:st=0.02:d=0.3[a];[1]highpass=f=1500,afade=t=out:d=0.1[b];[a][b]amix=2:normalize=0,volume=1.2",
            "-ar", "44100", "-ac", "2", p["hit"])
    return p

def music(path, total):
    # тревожный фон: низкий гул + «сердцебиение» ~70 уд/мин
    run("ffmpeg", "-y", "-loglevel", "error",
        "-f", "lavfi", "-i", f"sine=f=55:d={total}", "-f", "lavfi", "-i", f"sine=f=82.4:d={total}",
        "-f", "lavfi", "-i", f"aevalsrc='0.9*sin(2*PI*45*t)*exp(-25*mod(t,0.86))+0.6*sin(2*PI*45*t)*exp(-25*mod(t-0.22,0.86))*gte(mod(t,0.86),0.22)':d={total}:s=44100",
        "-filter_complex", "[0]volume=0.35,tremolo=f=0.3:d=0.5[a];[1]volume=0.18[b];[2]volume=0.55[c];[a][b][c]amix=3:normalize=0,lowpass=f=600,"
        f"afade=t=in:d=1.5,afade=t=out:st={max(total-2,0)}:d=2,volume=0.55", "-ar", "44100", "-ac", "2", path)

def main(p, ep=None):
    ep = ep or json.load(open(p, encoding="utf-8")); base = os.path.dirname(os.path.abspath(p))
    work = os.path.join(base, "build", os.path.splitext(os.path.basename(p))[0]); os.makedirs(work, exist_ok=True)
    fx = sfx(work); parts = []
    for i, s in enumerate(ep["slides"]):
        a = f"{work}/a{i}.mp3"
        make_pro.tts(s.get("voice", s["text"]), a, s.get("rate", "+8%"), s.get("pitch", "+0Hz"))
        d = dur(a) + 0.45; bg = f"{work}/bg{i}.mp4"
        if not os.path.exists(bg): raise RuntimeError(f"Нет кадра {bg}: сначала запусти make_pro.py")
        tp = f"{work}/t{i}.png"; title_png(ep, s, tp)
        caps = chunks(word_times(s.get("voice", s["text"]), a))
        ins = ["-stream_loop", "-1", "-i", bg, "-loop", "1", "-i", tp]; fc = []
        # плавное приближение кадра
        fc.append(f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                  f"scale=w='{W}*(1+0.05*t/{d:.2f})':h=-2:eval=frame,crop={W}:{H},fps={FPS},setsar=1[b0]")
        last = "b0"
        if s.get("type") == "bad":  # красная вспышка
            fc.append(f"[{last}]drawbox=x=0:y=0:w=iw:h=ih:color=red@0.35:t=fill:enable='lt(t,0.18)'[bf]"); last = "bf"
        # заголовок въезжает сверху
        fc.append(f"[{last}][1:v]overlay=x=0:y='if(lt(t,0.22),-260+260*t/0.22,0)':eval=frame[bt]"); last = "bt"
        for k, ch in enumerate(caps):
            cp = f"{work}/c{i}_{k}.png"; caption_png(ch, cp); ins += ["-loop", "1", "-i", cp]
            t0 = ch[0][1]; t1 = caps[k + 1][0][1] if k + 1 < len(caps) else d
            fc.append(f"[{last}][{k+2}:v]overlay=0:0:enable='between(t,{t0:.2f},{t1:.2f})'[v{k}]"); last = f"v{k}"
        # звук: голос + вжух в начале + удар для ошибок/случая
        na = len(caps) + 2; ins += ["-i", a, "-i", fx["whoosh"]]; mix = [f"[{na}:a]adelay=120|120,apad[va]", f"[{na+1}:a]volume=0.5[wh]"]; streams = "[va][wh]"
        hits = []
        if s.get("type") == "bad": hits.append((fx["hit"], 0))
        if s.get("boom_frac") is not None: hits.append((fx["boom"], int(s["boom_frac"] * d * 1000)))
        for j, (f, ms) in enumerate(hits):
            ins += ["-i", f]; mix.append(f"[{na+2+j}:a]adelay={ms}|{ms}[h{j}]"); streams += f"[h{j}]"
        if s.get("bg_audio"):  # живой звук самого клипа (стройка, обрушение)
            mix.append(f"[0:a]volume={s['bg_audio']}[bga]"); streams += "[bga]"; hits.append(None)
        mix.append(f"{streams}amix={2+len(hits)}:normalize=0:duration=first[aout]")
        out = f"{work}/v3_{i}.mp4"
        run("ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", ";".join(fc + mix), "-map", f"[{last}]", "-map", "[aout]",
            "-t", f"{d:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "44100", "-ac", "2", out)
        parts.append(out)
    lst = f"{work}/v3list.txt"; open(lst, "w").write("".join(f"file '{x}'\n" for x in parts))
    joined = f"{work}/v3_joined.mp4"; run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined)
    total = dur(joined); mus = f"{work}/music.wav"; music(mus, total)
    out = os.path.join(base, ep.get("output_v3") or ep["output"].replace(".mp4", "_v3.mp4"))
    run("ffmpeg", "-y", "-loglevel", "error", "-i", joined, "-i", mus, "-filter_complex",
        "[0:a]asplit[v1][v2];[1:a]volume=0.6[m];[m][v1]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=300[duck];[v2][duck]amix=2:normalize=0,alimiter=limit=0.95[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out + ".tmp.mp4")
    run("ffmpeg", "-y", "-loglevel", "error", "-i", out + ".tmp.mp4", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out); os.remove(out + ".tmp.mp4")
    print("Готово:", out, f"({dur(out):.1f} c)")

if __name__ == "__main__": main(sys.argv[1])

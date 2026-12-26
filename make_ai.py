"""Ежедневный конвейер «Каска и Правила»: один ИИ-клип на эпизод -> готовый Shorts + обложка + текст для YouTube.
python3 make_ai.py episodes/epNN_xxx.json

Поля эпизода:
  "clip": путь к ИИ-клипу (mp4 из Canva), "output_v3": имя итогового видео,
  "slides": [ {type, title, tag|ref, voice, rate, pitch, boom_frac, bg_audio,
               "shots": [["0-3", null], ["3-8.5", "Креплений"], ...]} ]
     shots: кусок клипа "от-до" (сек) и слово из voice, с которого он начинается (null = с начала сцены).
     Границы прилипают к началу фразы (после паузы в голосе), куски растягиваются/сжимаются под фразу.
  "cover": {"t": секунда клипа, "l1": "...", "l2": "...", "badge": "..."}
  "youtube": {"titles": [...], "description": "...", "tags": "..."}
"""
import json, multiprocessing, os, subprocess, sys
import make_pro, make_v3
from make_pro import dur

HERE = os.path.dirname(os.path.abspath(__file__))

def atempo(k):  # k = во сколько раз ускорить звук; ffmpeg принимает 0.5..100 за один фильтр
    parts = []
    while k < 0.5: parts.append("atempo=0.5"); k /= 0.5
    parts.append(f"atempo={k:.4f}"); return ",".join(parts)

def cut(clip, out, segs):
    """segs: [(a, b, dst)] -> один ролик из кусков клипа, каждый растянут до dst секунд."""
    has_a = "audio" in subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", clip],
                                      capture_output=True, text=True).stdout
    fc = []
    for i, (a, b, dst) in enumerate(segs):
        k = dst / (b - a)
        fc.append(f"[0:v]trim={a}:{b},setpts=(PTS-STARTPTS)*{k:.4f},fps=30,scale=768:1344,setsar=1[v{i}]")
        src = f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,{atempo(1 / k)}," if has_a else f"anullsrc=r=44100:cl=stereo,"
        fc.append(f"{src}apad,atrim=0:{dst},aformat=sample_rates=44100:channel_layouts=stereo[a{i}]")
    fc.append("".join(f"[v{i}][a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=1[v][a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", clip, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "44100", "-ac", "2", out], check=True)

def norm(w): return w.strip(".,!?…:—«»\"").lower()

def shot_plan(s, audio, d):
    """Каждый кусок: (источник, начало в сцене, длительность). Начало — по слову, прилипает к началу фразы."""
    shots = s["shots"]; wt = make_v3.word_times(s["voice"], audio); segs = make_v3.speech_segments(audio)
    starts = [0.0]
    for rng, word in shots[1:]:
        t = next((a for w, a, b in wt if word and norm(w).startswith(word.lower())), None)
        if t is None: raise RuntimeError(f"Слово «{word}» не найдено в тексте сцены: {s['voice']}")
        snap = min((a for a, b in segs), key=lambda a: abs(a - t)); starts.append(snap + 0.12)
    ends = starts[1:] + [d]
    return [(rng, t0, max(t1 - t0, 0.3)) for (rng, _), t0, t1 in zip(shots, starts, ends)], wt

def word_clock(wt, t0):
    """wt(слово) -> секунда от начала куска (первое такое слово не раньше начала куска)."""
    def f(word):
        key = word.lower(); n = 1
        if "#" in key: key, n = key.split("#"); n = int(n)
        hits = [a + 0.12 - t0 for w, a, b in wt if norm(w).startswith(key) and a + 0.12 >= t0 - 0.05]
        if len(hits) < n: raise RuntimeError(f"Слово «{word}» не найдено после начала кадра")
        return max(hits[n - 1], 0.0)
    return f

def build_bg(ep, base, work, i, plan, wt):
    """Фон сцены: куски клипа Canva ("от-до") и/или схемы ("info:имя"), склеенные подряд."""
    import make_info
    parts = []
    for k, (rng, t0, dst) in enumerate(plan):
        out = f"{work}/bg{i}_{k}.mp4"
        if rng.startswith("info:"):
            make_info.render(ep["scenes"][rng[5:]], out, dst, word_clock(wt, t0))
        else:
            clip = ep["clip"] if os.path.isabs(ep["clip"]) else os.path.join(base, ep["clip"])
            a, b = map(float, rng.split("-")); cut(clip, out, [(a, b, dst)])
        parts.append(out)
    fc = "".join(f"[{k}:v]fps=30,scale=1080:1920,setsar=1,format=yuv420p[v{k}];" for k in range(len(parts)))
    fc += "".join(f"[v{k}]" for k in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=0[v]"
    ins = sum((["-i", x] for x in parts), [])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "20", "-pix_fmt", "yuv420p", f"{work}/bg{i}.mp4"], check=True)

def main(p):
    ep = json.load(open(p, encoding="utf-8")); base = os.path.dirname(os.path.abspath(p))
    work = os.path.join(base, "build", os.path.splitext(os.path.basename(p))[0]); os.makedirs(work, exist_ok=True)
    clip = None
    if ep.get("clip"): clip = os.path.join(base, ep["clip"]) if not os.path.isabs(ep["clip"]) else ep["clip"]
    pool = multiprocessing.get_context("fork").Pool(max(1, min(4, (os.cpu_count() or 2) - 1))); jobs = []  # схемы сцен рисуются параллельно
    for i, s in enumerate(ep["slides"]):
        s["ai_label"] = any(not r.startswith("info:") for r, _ in s["shots"]); s.setdefault("text", s["voice"])
        a = f"{work}/a{i}.mp3"; make_pro.tts(s["voice"], a, s.get("rate", "+8%"), s.get("pitch", "+0Hz"))
        d = dur(a) + 0.45
        plan, wt = shot_plan(s, a, d); jobs.append(pool.apply_async(build_bg, (ep, base, work, i, plan, wt)))
        print(f"сцена {i}: {d:.1f} c", flush=True)
    for j in jobs: j.get()
    pool.close(); pool.join()
    make_v3.main(p, ep)
    out = os.path.join(base, ep["output_v3"]); stem = os.path.splitext(out)[0]
    c = ep.get("cover")
    if c:
        fr = f"{work}/cover_frame.png"
        if c.get("scene"):
            import make_info; make_info.render(ep["scenes"][c["scene"]], None, 0, still_path=fr)
        else:
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(c["t"]), "-i", clip, "-frames:v", "1",
                            "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920", fr], check=True)
        subprocess.run([sys.executable, os.path.join(HERE, "make_cover.py"), fr, stem + "_oblozhka.png", c["l1"], c["l2"], c["badge"], "" if c.get("scene") else "РЕКОНСТРУКЦИЯ (ИИ)"], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-t", "0.4", "-i", stem + "_oblozhka.png", "-f", "lavfi", "-t", "0.4",
                        "-i", "anullsrc=r=44100:cl=stereo", "-i", out, "-filter_complex",
                        "[0:v]scale=1080:1920,fps=30,setsar=1,format=yuv420p[c];[2:v]fps=30,setsar=1,format=yuv420p[m];[c][1:a][m][2:a]concat=n=2:v=1:a=1[v][a]",
                        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "192k",
                        stem + "_s_oblozhkoy.mp4"], check=True)
    y = ep.get("youtube")
    if y:
        txt = "=== НАЗВАНИЕ (выберите одно) ===\n\n" + "\n".join(f"{i+1}) {t}" + ("   ← рекомендую" if i == 0 else "") for i, t in enumerate(y["titles"]))
        txt += "\n\n\n=== ОПИСАНИЕ ===\n\n" + y["description"].strip() + "\n\n\n=== ТЕГИ ===\n\n" + y["tags"].strip() + "\n"
        open(stem + "_youtube.txt", "w", encoding="utf-8").write(txt)
    print("Готово:", out, f"({dur(out):.1f} c)")

if __name__ == "__main__": main(sys.argv[1])

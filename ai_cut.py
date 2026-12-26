"""Нарезка ИИ-клипа под фразы голоса: python3 ai_cut.py clip.mp4 out.mp4 "src0-src1:dst" ...
src0-src1: кусок клипа (сек), dst: сколько он должен длиться в ролике (сек)."""
import subprocess, sys
clip, out, *segs = sys.argv[1:]; fc = []; n = len(segs)
for i, sg in enumerate(segs):
    rng, dst = sg.split(":"); a, b = map(float, rng.split("-")); dst = float(dst); k = dst / (b - a)
    fc.append(f"[0:v]trim={a}:{b},setpts=(PTS-STARTPTS)*{k:.4f},fps=30,scale=768:1344,setsar=1[v{i}]")
    fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,atempo={1/k:.4f},apad,atrim=0:{dst}[a{i}]")
fc.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", clip, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "44100", "-ac", "2", out], check=True)

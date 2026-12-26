import hashlib, os, subprocess, sys, time
import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import make_pro, make_long
from slides import S
os.makedirs("audio", exist_ok=True)
for t, _, _, v, _, _ in S:
    out, r, p = make_long.audio_path(".", v, t)
    k = 0
    while not (os.path.exists(out) and os.path.getsize(out) > 1000):
        k += 1
        cmd = ["edge-tts", "--proxy", make_pro.PROXY, "--voice", make_pro.VOICE, f"--rate={r}", f"--pitch={p}", "--text", v, "--write-media", out]
        try: subprocess.run(cmd, capture_output=True, timeout=60)
        except subprocess.TimeoutExpired: pass
        if not (os.path.exists(out) and os.path.getsize(out) > 1000): time.sleep(6)
    print(f"ok ({k} попыток)", v[:40], flush=True)
print("ВСЁ", flush=True)

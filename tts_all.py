"""Озвучить все сцены эпизода заранее (кеш make_ai.py): python3 ../tts_all.py <id>.json. По очереди, с паузами."""
import json, os, subprocess, sys, time
p = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); ep = json.load(open(p, encoding="utf-8"))
work = os.path.join(os.path.dirname(os.path.abspath(p)), "build", os.path.splitext(os.path.basename(p))[0]); os.makedirs(work, exist_ok=True)
ok = lambda f: os.path.exists(f) and os.path.getsize(f) > 1000
todo = list(range(len(ep["slides"]))); t0 = time.time(); n = 0
while time.time() - t0 < 2400:
    todo = [i for i in todo if not ok(f"{work}/a{i}.mp3")]
    if not todo: print("Вся озвучка готова"); break
    i = todo[n % len(todo)]; n += 1; s = ep["slides"][i]; f = f"{work}/a{i}.mp3"
    cmd = [sys.executable, H + "/tts_run.py", "--proxy", os.environ.get("HTTPS_PROXY", ""), "--voice", os.environ.get("VOICE", "ru-RU-DmitryNeural"),
           f"--rate={s.get('rate', '+8%')}", f"--pitch={s.get('pitch', '+0Hz')}", "--text", s["voice"], "--write-media", f + ".tmp"]
    try: r = subprocess.run(cmd, capture_output=True, text=True, timeout=60).returncode
    except subprocess.TimeoutExpired: r = -1
    if r == 0 and ok(f + ".tmp"): os.replace(f + ".tmp", f); print(f"сцена {i} озвучена, попытка {n}", flush=True); time.sleep(5)
    else: print(f"сцена {i}: отказ, попытка {n}", flush=True); time.sleep(25)
else: sys.exit("Не озвучены сцены: " + str(todo))

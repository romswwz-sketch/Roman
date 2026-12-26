import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, ".")
import make_info; make_info.set_size(1920, 1080)
from scenes import SC
from slides import S
from PIL import Image
norm = lambda w: w.strip(".,!?…:—«»\"").lower()
# проверка слов: каждое слово сцены звучит не раньше слова начала своего кадра
bad = 0
for t, title, badge, voice, shots, extra in S:
    toks = [norm(w) for w in voice.split()]
    for k, (src, start) in enumerate(shots):
        name = src.split(":")[1]; i0 = 0
        if start: i0 = next(i for i, w in enumerate(toks) if w.startswith(start.lower()))
        sc = SC[name]; ws = []
        for e in sc["els"]:
            for key in ("word", "hide"):
                if e.get(key): ws.append(e[key])
            if e.get("move", {}).get("word"): ws.append(e["move"]["word"])
        if sc.get("cam", {}).get("shake"): ws.append(sc["cam"]["shake"]["word"])
        for w in ws:
            if not any(x.startswith(w.lower()) for x in toks[i0:]): print("НЕТ СЛОВА", name, w); bad += 1
print("проверка слов:", "OK" if not bad else bad)
names = list(SC) if len(sys.argv) < 2 else sys.argv[1:]
for n in names: make_info.render(SC[n], None, 0, still_path=f"prev/{n}.png")
ims = [Image.open(f"prev/{n}.png").resize((640, 360)) for n in names]
for p in range(0, len(ims), 9):
    sheet = Image.new("RGB", (1920, 1080), "white")
    for j, im in enumerate(ims[p:p + 9]): sheet.paste(im, ((j % 3) * 640, (j // 3) * 360))
    sheet.save(f"prev/sheet{p // 9}.png")
print(names)

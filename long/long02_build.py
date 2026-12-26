import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_long
from slides import S as RAW
from scenes import SC

MEMO = [("ЛЕСТНИЦА — ИСПЫТАНА И ИСПРАВНА", "Лестница"), ("ВЫШКА — ПРИНЯТА, БЕЗ ПЛЁНКИ", "Вышка"), ("КУЗОВ — НА ШТАТНОМ УПОРЕ", "Кузов"),
        ("КОТЛОВАН — ОГРАДА, МОСТКИ, СВЕТ", "Котлован"), ("СНОС — ПО ППР И С ЛЕСОВ", "Снос"), ("КОНСТРУКЦИИ — РАСКРЕПИТЬ", "Конструкции")]
def slides():
    out = []
    for i, (t, title, badge, voice, shots, extra) in enumerate(RAW):
        s = {"type": t, "title": title, "voice": voice, "shots": shots}
        if badge: s["tag" if t == "case" else "ref"] = badge
        if extra.get("boom_frac") is not None: s["boom_frac"] = extra["boom_frac"]
        if t == "chapter":
            s["sub"] = voice.split(".")[1].strip(); s["chapter"] = f"{title} — {s['sub'].lower()}"
        if i == 0: s["chapter"] = "6 случаев, которых могло не быть"
        if extra.get("memo"): s["memo"] = MEMO; s["chapter"] = "Памятка: 6 правил"
        out.append(s)
    return out

def run(work):
    return make_long.main(work, "long02_6sluchaev.mp4", slides(), SC, cover=("cover", "6 СЛУЧАЕВ", "КОТОРЫХ МОГЛО НЕ БЫТЬ", "РЕАЛЬНЫЕ СЛУЧАИ"))

if __name__ == "__main__":
    run(os.path.dirname(os.path.abspath(__file__)))

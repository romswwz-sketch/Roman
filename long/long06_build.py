import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_long
from slides import S as RAW
from scenes import SC

MEMO = [("НЕТ ОЦЕНКИ РИСКОВ — НЕ НАЧИНАТЬ", "Нет"), ("ЗОНА ОБРУШЕНИЯ — ОГРАДИТЬ", "Зона"), ("ПОДЪЁМНИК — ВНЕ ЗОНЫ", "Подъёмник"),
        ("ГРУЗ — ТОЛЬКО В ПУСТУЮ ЗОНУ", "Груз"), ("ДВЕ КОМПАНИИ — ОДИН ОТВЕТСТВЕННЫЙ", "Две")]
def slides():
    out = []
    for i, (t, title, badge, voice, shots, extra) in enumerate(RAW):
        s = {"type": t, "title": title, "voice": voice, "shots": shots}
        if badge: s["tag" if t == "case" else "ref"] = badge
        if extra.get("boom_frac") is not None: s["boom_frac"] = extra["boom_frac"]
        if t == "chapter":
            s["sub"] = voice.split(".")[1].strip(); s["chapter"] = f"{title}. {s['sub']}"
        if i == 0: s["chapter"] = "Расследование: как погибли двое"
        if extra.get("memo"): s["memo"] = MEMO; s["chapter"] = "Где надо было сказать «стоп»"
        out.append(s)
    return out

def run(work):
    return make_long.main(work, "long06_rassledovanie.mp4", slides(), SC, cover=("cover", "РАССЛЕДОВАНИЕ", "КАК ПОГИБЛИ ДВОЕ", "РЕАЛЬНЫЙ СЛУЧАЙ"))

if __name__ == "__main__":
    run(os.path.dirname(os.path.abspath(__file__)))

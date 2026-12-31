import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_long
from slides import S as RAW
from scenes import SC

MEMO = [("СТОЙКИ — ДО КОНЦА РАЗГРУЗКИ", "Стойки"), ("ПРОЁМ — ЗАКРЫТЬ ЦЕЛИКОМ", "Проём"), ("СТРЕМЯНКА — НЕ ДЛЯ ИНСТРУМЕНТА", "Стремянка"),
        ("ЧЕРДАК — СНАЧАЛА ОСМОТРЕТЬ", "Чердак"), ("КРАЙ КРЫШИ — С ОГРАЖДЕНИЕМ", "Край"), ("МАЧТА У ПРОВОДОВ — ОПУСТИТЬ", "Мачта")]
def slides():
    out = []
    for i, (t, title, badge, voice, shots, extra) in enumerate(RAW):
        s = {"type": t, "title": title, "voice": voice, "shots": shots}
        if badge: s["tag" if t == "case" else "ref"] = badge
        if extra.get("boom_frac") is not None: s["boom_frac"] = extra["boom_frac"]
        if t == "chapter":
            s["sub"] = voice.split(".")[1].strip(); s["chapter"] = f"{title} {s['sub'].lower()}"
        if i == 0: s["chapter"] = "Один день прораба: найди ошибки"
        if extra.get("memo"): s["memo"] = MEMO; s["chapter"] = "Конец смены: 6 правил"
        out.append(s)
    return out

def run(work):
    return make_long.main(work, "long05_den_proraba.mp4", slides(), SC, cover=("cover", "ОДИН ДЕНЬ ПРОРАБА", "НАЙДИ 6 ОШИБОК", "ПО РЕАЛЬНЫМ СЛУЧАЯМ"))

if __name__ == "__main__":
    run(os.path.dirname(os.path.abspath(__file__)))

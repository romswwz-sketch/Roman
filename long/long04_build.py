import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_long
from slides import S as RAW
from scenes import SC

MEMO = [("НАЗАД — ПО КОМАНДЕ", "Назад"), ("ГРУЗ — НА ОТТЯЖКАХ", "Груз"), ("ОПУСКАТЬ — СТРОПОМ", "Опускать"),
        ("ПРОВОДА НАД ГОЛОВОЙ — СТОП", "Над"), ("ПРОЁМ — ПОД ПРОЧНЫЙ ЩИТ", "Проём"), ("ПЕРВЫЙ ЗВОНОК — ДО КОНЦА", "Первый")]
def slides():
    out = []
    for i, (t, title, badge, voice, shots, extra) in enumerate(RAW):
        s = {"type": t, "title": title, "voice": voice, "shots": shots}
        if badge: s["tag" if t == "case" else "ref"] = badge
        if extra.get("boom_frac") is not None: s["boom_frac"] = extra["boom_frac"]
        if t == "chapter":
            s["sub"] = voice.split(".")[1].strip(); s["chapter"] = f"{title} — {s['sub'].lower()}"
        if i == 0: s["chapter"] = "6 реальных аварий: «и так сойдёт»"
        if extra.get("memo"): s["memo"] = MEMO; s["chapter"] = "Памятка: 6 правил"
        out.append(s)
    return out

def run(work):
    return make_long.main(work, "long04_soydet.mp4", slides(), SC, cover=("cover", "И ТАК СОЙДЁТ", "6 РЕАЛЬНЫХ АВАРИЙ", "РАЗБОР ПО НОРМАМ КР"))

if __name__ == "__main__":
    run(os.path.dirname(os.path.abspath(__file__)))

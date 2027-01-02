import sys, math, importlib, os
sys.path.insert(0, "/home/user/roman"); import make_long
OUT = "/home/user/roman/oblozhki"; os.makedirs(OUT, exist_ok=True)
def load(folder):
    sys.path.insert(0, folder)
    for m in ("scenes",): sys.modules.pop(m, None)
    sc = importlib.import_module("scenes"); sys.path.remove(folder); return sc
def clean(els): return [e for e in els if e["t"] not in ("tag", "big")]
def rot_poly(e, piv, deg):  # прямоугольник box/rect -> повернутый многоугольник
    a = math.radians(deg); cx, cy = piv
    pts = [(e["x"], e["y"]), (e["x"] + e["w"], e["y"]), (e["x"] + e["w"], e["y"] + e["h"]), (e["x"], e["y"] + e["h"])]
    r = [[cx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a), cy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a)] for x, y in pts]
    return {"t": "poly", "pts": r, "color": e["color"]}
# ---- long06
S6 = load("/home/user/roman/long06"); SC6 = S6.SC
fallen = S6.HALL + [rot_poly(e, S6.PIV, 28) for e in S6.RACK + S6.WTS] + [{"t": "worker", "x": 1790, "y": S6.GY, "s": 0.72, "pose": "fall"},
          {"t": "spark", "x": 1560, "y": 480, "r": 80}, {"t": "ring", "x": 1500, "y": 560, "r": 260}]
SCX = {"c1": {"els": fallen}, "c2": {"els": clean(SC6["r2"]["els"])}, "c3": {"els": clean(SC6["who"]["els"])}}
make_long.thumb(SCX, "c1", "РАССЛЕДОВАНИЕ", "СТЕЛЛАЖ УБИЛ ДВОИХ", "РЕАЛЬНЫЙ СЛУЧАЙ", f"{OUT}/long06_oblozhka_1.jpg")
make_long.thumb(SCX, "c2", "3 РЕШЕНИЯ", "ДО ГИБЕЛИ", "РАЗБОР ПО НОРМАМ КР", f"{OUT}/long06_oblozhka_2.jpg")
make_long.thumb(SCX, "c3", "ГДЕ СКАЗАТЬ", "«СТОП»?", "ИСПЫТАНИЕ СТЕЛЛАЖА", f"{OUT}/long06_oblozhka_3.jpg")
# ---- long05
S5 = load("/home/user/roman/long05"); SC5 = S5.SC
SCY = {"c1": {"els": clean(SC5["cover"]["els"])}, "c2": {"els": clean(SC5["f_story"]["els"])}, "c3": {"els": clean(SC5["c_story"]["els"])}}
make_long.thumb(SCY, "c1", "ОДИН ДЕНЬ ПРОРАБА", "НАЙДИ 6 ОШИБОК", "ПО РЕАЛЬНЫМ СЛУЧАЯМ", f"{OUT}/long05_oblozhka_1.jpg")
make_long.thumb(SCY, "c2", "6 ОШИБОК", "ЗА ОДНУ СМЕНУ", "08:00 → 18:00", f"{OUT}/long05_oblozhka_2.jpg")
make_long.thumb(SCY, "c3", "НАЙДИ ОШИБКУ", "ДО РАЗБОРА", "6 СИТУАЦИЙ • НОРМЫ КР", f"{OUT}/long05_oblozhka_3.jpg")

# Широкие схемы 1920x1080, ролик №6 «Расследование». Главное в зоне y=150..860, подписи слева (x≈420, y 400/510).
SKY = {"t": "sky"}
def G(y=860): return {"t": "ground", "y": y}
def T(text, y, word=None, color="red", x=420, size=50, **k):
    e = {"t": "tag", "text": text, "x": x, "y": y, "color": color, "size": size}; e.update(k)
    if word: e["word"] = word
    return e
def W(x, y, s=0.72, **k): e = {"t": "worker", "x": x, "y": y, "s": s}; e.update(k); return e
def X(x, y, word, **k): e = {"t": "x", "x": x, "y": y, "r": 48, "word": word}; e.update(k); return e
def V(x, y, word, **k): e = {"t": "check", "x": x, "y": y, "r": 48, "word": word}; e.update(k); return e
def cam(z=(1.0, 1.06), f=(1100, 560), **k): c = {"zoom": list(z), "focus": list(f)}; c.update(k); return c
def big(text, word=None, color="yel", x=420, y=470, size=260):
    e = {"t": "big", "text": text, "x": x, "y": y, "color": color, "size": size}
    if word: e["word"] = word
    return e
def B(x, y, w, h, color, outline=None, **k):
    e = {"t": "box", "x": x, "y": y, "w": w, "h": h, "color": color, "outline": outline or color}; e.update(k); return e
def R(x, y, w, h, color, **k): e = {"t": "rect", "x": x, "y": y, "w": w, "h": h, "color": color}; e.update(k); return e
def L(x1, y1, x2, y2, color="steel2", w=6, **k): e = {"t": "line", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "color": color, "w": w}; e.update(k); return e
def RING(x, y, r, word, **k): e = {"t": "ring", "x": x, "y": y, "r": r, "word": word}; e.update(k); return e
def Z(x, y, w, h, word=None, **k):
    e = {"t": "zone", "x": x, "y": y, "w": w, "h": h}; e.update(k)
    if word: e["word"] = word
    return e
def LEAN(x, y, h, ang, **k): e = {"t": "lean", "x": x, "y": y, "h": h, "ang": ang}; e.update(k); return e

SC = {}
def big(text, word=None, color="yel", x=420, y=470, size=260, **k):
    e = {"t": "big", "text": text, "x": x, "y": y, "color": color, "size": size}; e.update(k)
    if word: e["word"] = word
    return e
SC = {}
GY = 846
HALL = [R(0, 0, 1920, 1080, "room"), R(0, GY, 1920, 234, "concrete2"), R(0, GY, 1920, 14, "concrete")]
RACK = [B(x, 230, 24, GY - 230, "steel", "steel2") for x in (880, 1090, 1300)] + [B(870, y, 454, 22, "vest", "blk") for y in (400, 580, 760)]
WTS = [B(x, y - 80, 150, 80, "concrete", "concrete2") for y in (760, 580, 400) for x in (912, 1122)]
PIV = [1324, GY]
LIFT = {"t": "mewp", "x": 1500, "y": GY, "h": 430}
CREW = [W(1450, GY - 430, s=0.5), W(1550, GY - 430, s=0.5, flip=True)]
BASE = HALL + RACK + WTS[:4] + [LIFT] + CREW
SC["hook"] = {"els": BASE + [RING(1500, GY - 480, 150, "люльке"), big("?", "Как", "yel", 420, 330, 300), T("2 ПОГИБЛИ", 600, "погибли"),
              T("ВИНОВАТ СТЕЛЛАЖ?", 710, "стеллаж", color="yel")], "cam": cam((1.0, 1.06), (1250, 540))}
SC["obj"] = {"els": HALL + RACK + [dict(w, word="грузами") for w in WTS[:4]] + [T("СТАЛЬНЫЕ СТЕЛЛАЖИ", 400, "стеллажей", color="yel"),
             T("ИСПЫТАНИЕ НАГРУЗКОЙ", 510, "испытать"), T("ГРУЗЫ ДО 2 Т", 620, "двух")], "cam": cam((1.0, 1.05), (1150, 540))}
SC["two"] = {"els": HALL + RACK + WTS[:4] + [W(1470, GY, word="владелец"), W(1800, GY, flip=True, word="подрядчик"),
             T("ВЛАДЕЛЕЦ", 540, "владелец", color="yel", x=1470, size=30), T("ПОДРЯДЧИК", 540, "подрядчик", color="yel", x=1800, size=30),
             T("ДВЕ КОМПАНИИ", 400, "две"), T("УЛИКА №1", 510, "улика", color="yel")], "cam": cam((1.0, 1.05), (1300, 560))}
ZONE = Z(860, 200, 820, GY - 200)
SC["r1"] = {"els": HALL + RACK + WTS[:4] + [dict(ZONE, word="упадёт"), {"t": "plan", "x": 1620, "y": 620, "s": 0.8, "word": "бумаге"}, X(1680, 520, "бумаге"),
            T("РЕШЕНИЕ №1", 400, "первое", color="yel"), T("НЕТ ОЦЕНКИ РИСКОВ", 510, "оценки"), T("МОЖНО БЫЛО ОСТАНОВИТЬСЯ", 620, "остановиться", color="green", size=42)],
            "cam": cam((1.0, 1.05), (1250, 540))}
SC["r2"] = {"els": HALL + RACK + WTS[:4] + [dict(LIFT, word="подъёмника")] + [dict(c, word="подъёмника") for c in CREW] + [dict(ZONE, word="упадёт"),
            RING(1390, 500, 110, "вплотную"), T("РЕШЕНИЕ №2", 400, "второе", color="yel"), T("ЛЮЛЬКА ВПЛОТНУЮ", 510, "вплотную"),
            T("МОЖНО БЫЛО ОСТАНОВИТЬСЯ", 620, "остановиться", color="green", size=42)], "cam": cam((1.0, 1.05), (1250, 540))}
FORK = {"t": "forklift", "x": 1780, "y": GY, "s": 0.6, "flip": True}
SC["r3"] = {"els": HALL + RACK + WTS[:4] + [dict(WTS[4], word="Груз"), dict(WTS[5], word="грузом"), LIFT] + CREW + [FORK,
            T("РЕШЕНИЕ №3", 400, "третье", color="yel"), T("ГРУЗ ЗА ГРУЗОМ", 510, "Груз"), T("ПОСЛЕДНИЙ ШАНС", 620, "последний", color="yel")],
            "cam": cam((1.0, 1.06), (1300, 540))}
FULL = HALL + RACK + WTS + [LIFT] + CREW
SC["who"] = {"els": FULL + [RING(1500, GY - 480, 150, "директор"), T("УЛИКА №2", 400, "Вторая", color="yel"), T("ДИРЕКТОР В ЛЮЛЬКЕ", 510, "директор"),
             T("ОСТАНОВИТЬ НЕКОМУ", 620, "некому")], "cam": cam((1.0, 1.06), (1350, 520))}
SC["boom1"] = {"els": FULL + [T("ОКТЯБРЬ 2020", 400, "Октябрь", color="yel"), T("ОЧЕРЕДНЫЕ ГРУЗЫ", 510, "грузы")], "cam": cam((1.0, 1.05), (1300, 540))}
SC["boom2"] = {"els": HALL + [dict(e, move={"word": "рушиться", "to": [e["x"], e["y"]], "dur": 1.0, "rot": -26, "pivot": PIV}) for e in RACK + WTS] +
               [dict(LIFT, move={"word": "опрокидывается", "to": [LIFT["x"], LIFT["y"]], "dur": 0.9, "rot": -62, "pivot": [1620, GY]})] +
               [dict(c, move={"word": "опрокидывается", "to": [1790 + 60 * k, GY], "dur": 0.9, "rot": 85}) for k, c in enumerate(CREW)] +
               [T("СТЕЛЛАЖ РУШИТСЯ", 400, "рушиться"), T("ПОДЪЁМНИК ОПРОКИНУЛСЯ", 510, "опрокидывается", size=44), T("2 ПОГИБШИХ", 620, "погибли")],
               "cam": cam((1.04, 1.1), (1400, 560), shake={"word": "бьёт", "dur": 0.9})}
SC["i1"] = {"els": FULL + [{"t": "plan", "x": 1760, "y": 640, "s": 0.8, "word": "оценила"}, X(1820, 540, "оценила"),
            T("РИСКИ НЕ ОЦЕНИЛИ", 400, "оценила"), T("БЕЗ ППР — НЕ ДОПУСКАЕТСЯ", 510, "допускаются", color="green", size=42)], "cam": cam((1.0, 1.05), (1350, 540))}
LIFT2 = dict(LIFT, x=1780); CREW2 = [W(1730, GY - 430, s=0.5), W(1830, GY - 430, s=0.5, flip=True)]
SC["i2"] = {"els": HALL + RACK + WTS + [dict(ZONE, word="обрушения"), dict(LIFT, hide="пределами")] + [dict(c, hide="пределами") for c in CREW] +
            [X(1500, 250, "работали", hide="пределами"), dict(LIFT2, word="пределами")] + [dict(c, word="пределами") for c in CREW2] +
            [V(1780, 250, "пределами"), T("ЛЮДИ В ЗОНЕ ОБРУШЕНИЯ", 400, "обрушения", size=44), T("ЗДЕСЬ БЫТЬ ЗАПРЕЩЕНО", 510, "запрещено"),
             T("РАБОТА — ВНЕ ЗОНЫ", 620, "пределами", color="green")], "cam": cam((1.0, 1.04), (1350, 540))}
SC["i3"] = {"els": HALL + RACK + WTS + [W(1460, GY), W(1860, GY, flip=True), X(1660, 400, "ни", hide="контролирует"), W(1660, GY, word="контролирует"),
            RING(1660, 720, 120, "контролирует", color="green"), T("СХЕМЫ НЕ БЫЛО", 400, "продумала"), T("ОДИН КОНТРОЛИРУЕТ", 510, "контролирует", color="green"),
            T("ВЫВЕСТИ ИЗ ЗОНЫ", 620, "вывести", color="green")], "cam": cam((1.0, 1.05), (1350, 560))}
SC["verdict"] = {"els": HALL + RACK + WTS + [{"t": "plan", "x": 1600, "y": 600, "s": 0.9}, T("ВЛАДЕЛЕЦ: £97 500", 400, "девяносто", color="yel"),
                 T("ПОДРЯДЧИК: £60 000", 510, "шестьдесят", color="yel"), T("СУД ЧЕРЕЗ 5 ЛЕТ", 620, "пять")], "cam": cam((1.0, 1.05), (1250, 540))}
RIGHT = HALL + RACK + WTS + [{"t": "zone", "x": 860, "y": 200, "w": 560, "h": GY - 200, "color": "yel"}, {"t": "fence", "x": 1440, "y": GY, "w": 110, "h": 150},
        LIFT2] + CREW2
SC["right"] = {"els": HALL + RACK + WTS + [dict(RIGHT[len(HALL + RACK + WTS)], word="наметить"), dict(RIGHT[len(HALL + RACK + WTS) + 1], word="оградить"),
               dict(LIFT2, word="пределами")] + [dict(c, word="пределами") for c in CREW2] + [V(1780, 250, "пределами"),
               T("ЗОНУ ОБРУШЕНИЯ — ОГРАДИТЬ", 400, "оградить", color="green", size=40), T("ЛЮДИ ЗА ЗОНОЙ", 510, "пределами", color="green"),
               T("ГРУЗ — В ПУСТУЮ ЗОНУ", 620, "никого", color="green", size=44)], "cam": cam((1.0, 1.05), (1350, 540))}
SCAF = {"t": "scaffold", "x": 1000, "base": GY, "w": 520, "levels": [GY, 620, 400], "guard": [False, True, True]}
SC["kr"] = {"els": [SKY, G(GY), SCAF] + [dict(B(x, 320, 140, 80, "concrete", "concrete2"), word="испытания") for x in (1060, 1320)] +
            [{"t": "plan", "x": 1720, "y": 600, "s": 0.8, "word": "акт"}, V(1780, 480, "акт"), T("ИСПЫТАНИЕ ЛЕСОВ", 400, "Подвесные", color="yel"),
             T("РЕЗУЛЬТАТ — В АКТ", 510, "акт", color="green"), T("ИСПЫТАНИЕ — ТОЖЕ ОПАСНО", 620, "опасная", size=44)], "cam": cam((1.0, 1.05), (1300, 540))}
for n in (1, 2, 3, 4): SC[f"ch{n}"] = {"els": FULL if n != 2 else BASE, "cam": cam((1.12, 1.22), (1300, 520))}
SC["memo"] = {"els": RIGHT, "cam": cam((1.0, 1.04), (1350, 540))}
SC["outro"] = {"els": RIGHT, "cam": cam((1.0, 1.05), (1350, 540))}
SC["cover"] = {"els": FULL + [{"t": "ring", "x": 1500, "y": GY - 480, "r": 150}], "cam": cam()}

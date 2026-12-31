# Широкие схемы 1920x1080, ролик №5 «Один день прораба». Главное в зоне y=150..860, подписи слева (x≈420, y 400/510).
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
# ---------- 6. Задний ход ----------
YARD = [SKY, G(), R(0, 846, 1920, 14, "concrete2"), {"t": "blocks", "x": 260, "y": 860, "nx": 3, "ny": 2, "bw": 90, "bh": 60}]
TRUCK = {"t": "truck", "x": 1560, "y": 860, "s": 0.9}
def Qs(base, focus=(1250, 560)):  # «Стоп! Найди ошибки» с отсчётом 3-2-1
    return {"els": base + [big("?", "Стоп", "yel", 420, 430, 380, hide="Три"), big("3", "Три", "red", 420, 430, 380, hide="Два"),
                           big("2", "Два", "red", 420, 430, 380, hide="Один"), big("1", "Один", "red", 420, 430, 380),
                           T("НАЙДИ 2 ОШИБКИ", 700, "Найди", color="yel")], "cam": cam((1.04, 1.12), focus)}
def big(text, word=None, color="yel", x=420, y=470, size=260, **k):
    e = {"t": "big", "text": text, "x": x, "y": y, "color": color, "size": size}; e.update(k)
    if word: e["word"] = word
    return e
SC = {}
# ---------- 1. 08:00 Разгрузка плит ----------
TRK = [SKY, G(), {"t": "flatbed", "x": 1150, "y": 860, "posts": False}]
SLABS = [B(1040, 440, 28, 310, "steel2", "blk"), B(1074, 440, 28, 310, "steel", "blk")]
POSTS = [B(961, 490, 18, 260, "red", "blk"), B(1321, 490, 18, 260, "red", "blk")]
GPOSTS = [dict(p, color="green") for p in POSTS]
ONB = W(1200, 750, s=0.66)
SC["a_story"] = {"els": TRK + SLABS + [dict(p, hide="сняли") for p in POSTS] + [dict(ONB, word="Рабочий"),
                 T("ГРАНИТНЫЕ ПЛИТЫ", 400, "гранитные", color="yel"), T("СТОЙКИ СНЯЛИ", 510, "сняли"), T("ОДИН, ДВЕ ПЛИТЫ СРАЗУ", 620, "сразу", size=44)],
                 "cam": cam((1.0, 1.05), (1250, 580))}
SC["a_q"] = Qs(TRK + SLABS + [ONB])
SC["a_case1"] = {"els": TRK + SLABS + [ONB, RING(1200, 640, 120, "один"), T("РАБОТАЛ ОДИН", 400, "один"), T("СТОЙКИ СНЯЛИ", 510, "Стойки")],
                 "cam": cam((1.0, 1.05), (1250, 580))}
SC["a_case2"] = {"els": TRK + [dict(s, move={"word": "падают", "to": [s["x"], s["y"]], "dur": 0.8, "rot": -62, "pivot": [1102, 750]}) for s in SLABS] +
                 [dict(ONB, move={"word": "падают", "to": [1330, 750], "dur": 0.7, "rot": 80}), T("БОЛЕЕ 900 КГ", 400, "девятисот", color="yel"), T("РАБОЧИЙ ПОГИБ", 510, "погиб")],
                 "cam": cam((1.04, 1.12), (1200, 600), shake={"word": "падают", "dur": 0.8})}
SC["a_bad1"] = {"els": TRK + SLABS + [ONB, X(1070, 360, "неустойчиво", hide="устойчиво")] + [dict(p, word="устойчиво") for p in GPOSTS] +
                [V(1070, 360, "устойчиво"), T("БЕЗ СТОЕК — НЕУСТОЙЧИВО", 400, "неустойчиво", size=44), T("СТОЙКИ ДЕРЖАТ ГРУЗ", 510, "устойчиво", color="green")],
                "cam": cam((1.0, 1.05), (1200, 580))}
SC["a_bad2"] = {"els": TRK + SLABS + GPOSTS + [Z(900, 420, 500, 330, "груза"), dict(ONB, hide="вне"), X(1200, 380, "один", hide="вне"), W(780, 860, word="вне"),
                W(890, 860, word="ответственного", flip=True), V(830, 300, "вне"), T("ОДИН У ГРУЗА", 400, "один"),
                T("ПОД РУКОВОДСТВОМ", 510, "ответственного", color="green"), T("ВНЕ ОПАСНОЙ ЗОНЫ", 620, "вне", color="green")],
                "cam": cam((1.0, 1.04), (1150, 580))}
SC["a_ok"] = {"els": TRK + SLABS[:1] + GPOSTS + [W(780, 860), W(890, 860, flip=True), V(1070, 360, "Стойки"),
              T("СТОЙКИ ДО КОНЦА", 400, "Стойки", color="green"), T("ПО ОДНОЙ, ВДВОЁМ", 510, "одной", color="green"), T("ШТРАФ £50 000", 620, "штраф", color="yel")],
              "cam": cam((1.0, 1.05), (1150, 580))}

# ---------- 2. 09:30 Проём под лестницу ----------
FL = 520
ROOM = [R(0, 0, 1920, 1080, "room"), R(0, 860, 1920, 220, "concrete2"), R(0, 846, 1920, 14, "concrete"),
        R(700, FL, 480, 32, "concrete"), R(1480, FL, 440, 32, "concrete")]
BOARDS = B(1180, FL - 12, 170, 14, "wood", "wood2")
WALL = B(1040, FL - 220, 60, 220, "brick", "brick2")
SWEEP = W(1290, FL - 12, s=0.62)
SC["b_story"] = {"els": ROOM + [dict(BOARDS, word="доски"), dict(WALL, word="стену"), dict(SWEEP, word="Подсобник"), RING(1415, FL + 10, 80, "весь"),
                 T("ПРОЁМ В ПЕРЕКРЫТИИ", 400, "проём", color="yel"), T("ЗАКРЫТ НЕ ВЕСЬ", 510, "весь"), T("НЕТ ОГРАЖДЕНИЯ", 620, "Ограждения")],
                 "cam": cam((1.0, 1.05), (1250, 560))}
SC["b_q"] = Qs(ROOM + [BOARDS, WALL, SWEEP])
SC["b_case1"] = {"els": ROOM + [BOARDS, WALL, SWEEP, T("ПОДМЕТАЛ ПЫЛЬ", 400, "подметал", color="yel"), T("СТЕНА РУХНУЛА", 510, "рухнула")],
                 "cam": cam((1.0, 1.05), (1250, 560))}
SC["b_case2"] = {"els": ROOM + [BOARDS, dict(WALL, move={"word": "столкнула", "to": [1040, FL - 220], "dur": 0.6, "rot": -70, "pivot": [1100, FL]}),
                 dict(SWEEP, move={"word": "столкнула", "to": [1420, 860], "dur": 0.9, "rot": 85}),
                 {"t": "dim", "x1": 1560, "y1": FL + 32, "x2": 1560, "y2": 846, "label": "3 М", "word": "трёх", "dx": 100, "size": 50},
                 T("В ОТКРЫТЫЙ КРАЙ", 400, "край"), T("ПЕРЕЛОМЫ, МЕСЯЦ В БОЛЬНИЦЕ", 510, "переломы", size=40)],
                 "cam": cam((1.04, 1.1), (1300, 600), shake={"word": "столкнула", "dur": 0.8})}
SHB = B(1170, FL - 16, 320, 18, "wood", "wood2")
SC["b_bad1"] = {"els": ROOM + [dict(BOARDS, hide="целиком"), WALL, SWEEP, X(1415, 380, "частично", hide="целиком"), dict(SHB, word="целиком"),
                {"t": "rail", "x": 1480, "y": FL, "w": 300, "color": "green", "m": 120, "word": "ограждением"},
                {"t": "dim", "x1": 1640, "y1": FL + 32, "x2": 1640, "y2": 846, "label": "> 1,8 М", "word": "восьмидесяти", "dx": 120, "size": 44},
                V(1340, 250, "целиком"), T("ЗАКРЫТ ЧАСТИЧНО", 400, "частично"), T("ОГРАЖДЕНИЕ", 510, "ограждением", color="green"),
                T("ЩИТ НА ВЕСЬ ПРОЁМ", 620, "целиком", color="green")],
                "cam": cam((1.0, 1.04), (1300, 560))}
SC["b_bad2"] = {"els": ROOM + [BOARDS, WALL, SWEEP, X(1290, 300, "знаков"), RING(1415, FL + 10, 80, "опасности"),
                T("НИ ЗНАКОВ, НИ ИНСТРУКТАЖА", 400, "знаков", size=40), T("МАСТЕРА НЕ БЫЛО", 510, "мастера")],
                "cam": cam((1.0, 1.05), (1250, 560))}
SC["b_ok"] = {"els": ROOM + [SHB, WALL, {"t": "rail", "x": 1480, "y": FL, "w": 300, "color": "green", "m": 120},
              {"t": "sign", "x": 1820, "y": FL, "s": 0.7, "kind": "warn", "word": "знак"}, W(900, FL), V(1330, 380, "щитом"),
              T("ЩИТ И ОГРАЖДЕНИЕ", 400, "щитом", color="green"), T("ЗНАК У ПРОЁМА", 510, "знак", color="green"), T("ШТРАФ £60 000", 620, "штраф", color="yel")],
              "cam": cam((1.0, 1.04), (1300, 560))}

# ---------- 3. 11:00 Опалубка лестницы ----------
HALL3 = [R(0, 0, 1920, 1080, "room"), R(0, 860, 1920, 220, "concrete2"), R(0, 846, 1920, 14, "concrete"), R(1580, 400, 340, 32, "concrete"),
         {"t": "poly", "pts": [[960, 846], [1580, 420], [1580, 470], [1060, 846]], "color": "wood"}]
for k in range(1, 5): HALL3.append(L(960 + k * 124, 846 - k * 85, 960 + k * 124, 846, "wood2", 10))
STEP = {"t": "stepladder", "x": 1220, "y": 860, "h": 320}
TOPW = W(1220, 530, s=0.62)
GUN = B(1262, 420, 60, 26, "blk", "steel")
SC["c_story"] = {"els": HALL3 + [STEP, dict(TOPW, word="Один"), dict(GUN, word="пистолетом"), RING(1220, 520, 90, "верху"),
                 T("ВЕРХ СТРЕМЯНКИ", 400, "верху", color="yel"), T("ГАЗОВЫЙ ПИСТОЛЕТ", 510, "пистолетом"), T("ИНСПЕКТОР УЖЕ ЗАПРЕЩАЛ", 620, "запрещал", size=44)],
                 "cam": cam((1.0, 1.05), (1250, 560))}
SC["c_q"] = Qs(HALL3 + [STEP, TOPW, GUN])
SC["c_case1"] = {"els": HALL3 + [STEP, TOPW, GUN, RING(1220, 520, 90, "верху"), T("ВЕРХ СТРЕМЯНКИ", 400, "верху", color="yel"), T("ГВОЗДЕЗАБИВНОЙ ПИСТОЛЕТ", 510, "гвоздезабивным", size=42)],
                 "cam": cam((1.0, 1.05), (1250, 560))}
SC["c_case2"] = {"els": HALL3 + [STEP, dict(TOPW, move={"word": "падает", "to": [1060, 860], "dur": 0.8, "rot": -85}),
                 dict(GUN, move={"word": "падает", "to": [1000, 830], "dur": 0.8}),
                 {"t": "dim", "x1": 1400, "y1": 540, "x2": 1400, "y2": 846, "label": "1,65 М", "word": "метр", "dx": 110, "size": 48},
                 T("ПАДЕНИЕ СО СТРЕМЯНКИ", 400, "падает"), T("ТЯЖЁЛЫЕ ТРАВМЫ РУК", 510, "Раздроблены", size=46)],
                 "cam": cam((1.04, 1.1), (1250, 600), shake={"word": "падает", "dur": 0.7})}
SC["c_bad1"] = {"els": HALL3 + [STEP, dict(TOPW, hide="Работают"), W(1220, 660, s=0.62, word="Работают"), X(1060, 380, "верху", hide="Работают"),
                {"t": "dim", "x1": 1380, "y1": 540, "x2": 1380, "y2": 660, "label": "1 М", "word": "метра", "dx": 90, "size": 44},
                V(1060, 380, "метра"), T("НА САМОМ ВЕРХУ", 400, "верху"), T("1 М ДО ВЕРХА ЛЕСТНИЦЫ", 510, "метра", color="green", size=44)],
                "cam": cam((1.0, 1.05), (1250, 580))}
SC["c_bad2"] = {"els": HALL3 + [dict(STEP, hide="подмости"), dict(TOPW, hide="подмости"), dict(GUN, hide="подмости"), X(1060, 380, "машинами", hide="подмости"),
                {"t": "tower", "x": 1100, "base": 860, "w": 260, "h": 300, "word": "подмости"}, W(1230, 560, s=0.62, word="подмости"), V(1060, 380, "подмости"),
                T("РУЧНАЯ МАШИНА СО СТРЕМЯНКИ", 400, "машинами", size=40), T("ПОДМОСТИ С ПЕРИЛАМИ", 510, "подмости", color="green", size=46)],
                "cam": cam((1.0, 1.05), (1250, 560))}
SC["c_ok"] = {"els": HALL3 + [{"t": "tower", "x": 1100, "base": 860, "w": 260, "h": 300}, W(1230, 560, s=0.62), V(1060, 380, "Подмости"),
              T("ПОДМОСТИ ВМЕСТО СТРЕМЯНКИ", 400, "Подмости", color="green", size=42), T("ЗАПРЕТ — ПЕРВЫЙ ЗВОНОК", 510, "звонок", color="yel", size=44),
              T("ШТРАФ £24 000", 620, "штраф", color="yel")], "cam": cam((1.0, 1.05), (1250, 560))}

# ---------- 4. 13:30 Чердак ----------
AF = 490
HOUSE = [SKY, G(), R(800, AF, 1040, 370, "brick"), R(830, AF + 20, 980, 340, "room"),
         {"t": "poly", "pts": [[760, AF], [1320, 150], [1880, AF]], "color": "brick2"},
         {"t": "poly", "pts": [[860, AF - 6], [1320, 215], [1780, AF - 6]], "color": [70, 66, 62]},
         R(800, AF, 400, 22, "wood2"), R(1320, AF, 520, 22, "wood2"), R(1200, AF, 120, 22, "blk")]
FOAM = [{"t": "foam", "x": 860, "y": AF - 34, "w": 340}, {"t": "foam", "x": 1320, "y": AF - 34, "w": 440}]
FOAMH = {"t": "foam", "x": 1200, "y": AF - 34, "w": 120}
ROOFER = W(1080, AF - 34, s=0.55, pose="crouch")
SC["d_story"] = {"els": HOUSE + FOAM + [dict(FOAMH, hide="люк"), dict(ROOFER, word="Один"), RING(1260, AF, 85, "люк"),
                 T("СНИМАЕТ УТЕПЛИТЕЛЬ", 400, "утеплитель", color="yel"), T("ПОД НИМ ЛЮК", 510, "люк"), T("НЕ ОТМЕТИЛИ, НЕ ЗАКРЫЛИ", 620, "закрыл", size=44)],
                 "cam": cam((1.0, 1.05), (1320, 520))}
SC["d_q"] = Qs(HOUSE + FOAM + [ROOFER], (1320, 520))
SC["d_case1"] = {"els": HOUSE + FOAM + [W(1150, AF - 34, s=0.55), RING(1260, AF, 85, "люк"), T("УБИРАЛ УТЕПЛИТЕЛЬ", 400, "утеплитель", color="yel"),
                 T("НЕЗАКРЫТЫЙ ЛЮК", 510, "люк")], "cam": cam((1.0, 1.05), (1320, 520))}
SC["d_case2"] = {"els": HOUSE + FOAM + [W(1260, AF - 20, s=0.55, move={"word": "трёх", "to": [1260, 860], "dur": 0.9, "rot": 90}),
                 {"t": "dim", "x1": 1480, "y1": AF + 22, "x2": 1480, "y2": 846, "label": "3+ М", "word": "трёх", "dx": 100, "size": 48},
                 T("ПАДЕНИЕ НА СПИНУ", 400, "спину"), T("ПЕРЕЛОМ ПОЗВОНКА", 510, "Перелом")],
                 "cam": cam((1.04, 1.1), (1320, 560), shake={"word": "трёх", "dur": 0.7})}
SHD = B(1185, AF - 16, 150, 18, "wood", "wood2")
SC["d_bad1"] = {"els": HOUSE + FOAM + [ROOFER, {"t": "plan", "x": 1600, "y": 660, "s": 0.8, "word": "планировании"}, X(1660, 560, "планировании", hide="щитом"),
                dict(SHD, word="щитом"), V(1260, 380, "щитом"), T("НЕ НАШЛИ ПРИ ПЛАНИРОВАНИИ", 400, "планировании", size=40),
                T("ЩИТ ИЛИ ОГРАЖДЕНИЕ", 510, "щитом", color="green")], "cam": cam((1.0, 1.05), (1320, 520))}
SC["d_bad2"] = {"els": HOUSE + FOAM + [ROOFER, W(1550, 860, s=0.6), X(1550, 580, "подготовки"), RING(1260, AF, 85, "Опасность"),
                T("РУКОВОДИЛИ БЕЗ ПОДГОТОВКИ", 400, "подготовки", size=40), T("ОПАСНОСТЬ НЕ УВИДЕЛИ", 510, "Опасность")],
                "cam": cam((1.0, 1.05), (1320, 560))}
SC["d_ok"] = {"els": HOUSE + FOAM + [SHD, ROOFER, V(1260, 380, "закрыть"), T("ОСМОТРЕТЬ ВЕСЬ ЧЕРДАК", 400, "пройти", color="green", size=46),
              T("ПРОЁМЫ ЗАКРЫТЬ", 510, "закрыть", color="green"), T("ШТРАФ £20 000", 620, "штраф", color="yel")], "cam": cam((1.0, 1.05), (1320, 520))}

# ---------- 5. 16:00 Фото от соседей ----------
RF = 380
BLD5 = [SKY, G(), R(960, RF, 560, 480, "brick"), R(950, RF - 14, 580, 16, "concrete2"),
        R(1640, 140, 280, 720, "concrete")]
for yy in (450, 600, 740):
    for xx in (1010, 1160, 1310, 1440): BLD5.append(B(xx, yy, 60, 80, "win", "brick2"))
for yy in (200, 330, 460, 590, 720): BLD5.append(B(1700, yy, 70, 80, "win", "concrete2")); BLD5.append(B(1810, yy, 70, 80, "win", "concrete2"))
ROOFW = [W(1380, RF - 14, s=0.6), W(1480, RF - 14, s=0.6, flip=True)]
MAKESHIFT = [{"t": "stepladder", "x": 880, "y": 860, "h": 380}, B(820, 466, 160, 14, "wood", "wood2")]
PHONE = {"t": "phone", "x": 1780, "y": 300, "s": 1.1}
SC["e_story"] = {"els": BLD5 + MAKESHIFT + ROOFW + [dict(PHONE, word="фото"), RING(1430, RF - 90, 120, "краю"), RING(880, 470, 90, "доске"),
                 T("ФОТО ОТ СОСЕДЕЙ", 400, "фото", color="yel"), T("КРАЙ БЕЗ ОГРАЖДЕНИЯ", 510, "ограждения", size=46), T("ДОСКА НА СТРЕМЯНКЕ", 620, "доске", size=46)],
                 "cam": cam((1.0, 1.05), (1250, 500))}
SC["e_q"] = Qs(BLD5 + MAKESHIFT + ROOFW + [PHONE], (1250, 500))
SC["e_case1"] = {"els": BLD5 + MAKESHIFT + ROOFW + [dict(PHONE, word="фото"), T("ФОТО ОТ СОСЕДЕЙ", 400, "фото", color="yel"), T("ГОДАМИ", 510, "годами")],
                 "cam": cam((1.0, 1.05), (1250, 500))}
SC["e_case2"] = {"els": BLD5 + MAKESHIFT + ROOFW + [PHONE, {"t": "plan", "x": 1150, "y": 640, "s": 0.8, "word": "оценке"}, X(1210, 540, "поставили"),
                 T("ИНСПЕКТОРЫ ТРЕБОВАЛИ", 400, "требовали", size=46), T("ВСЁ ПОВТОРЯЛОСЬ", 510, "повторялось"), T("ЛЕСА НЕ ПОСТАВИЛИ", 620, "поставили")],
                 "cam": cam((1.0, 1.06), (1250, 520))}
SC["e_bad1"] = {"els": BLD5 + MAKESHIFT + [dict(w, hide="ограждают") for w in ROOFW] + [X(1430, 230, "нет", hide="ограждают"),
                {"t": "rail", "x": 960, "y": RF - 14, "w": 560, "color": "green", "m": 120, "word": "ограждают"}] +
                [dict(w, word="ограждают", harness=True) for w in ROOFW] + [V(1430, 200, "ограждают"),
                T("НЕТ ОГРАЖДЕНИЯ", 400, "нет"), T("ОГРАЖДЕНИЕ ИЛИ СТРАХОВКА", 510, "страховкой", color="green", size=42)],
                "cam": cam((1.0, 1.05), (1250, 500))}
SC["e_bad2"] = {"els": BLD5 + ROOFW + [dict(m, hide="лестницам") for m in MAKESHIFT] + [X(1060, 250, "Самодельная", hide="лестницам"),
                {"t": "ladder", "x": 920, "y1": RF - 60, "y2": 860, "w": 70, "word": "лестницам"}, V(1060, 250, "лестницам"),
                T("ДОСКА НА СТРЕМЯНКЕ", 400, "Самодельная"), T("МАРШ ИЛИ ЛЕСТНИЦА", 510, "лестницам", color="green")],
                "cam": cam((1.0, 1.05), (1150, 520))}
SCAF = {"t": "scaffold", "x": 820, "base": 860, "w": 130, "levels": [860, 620, RF], "guard": [False, True, True]}
SC["e_ok"] = {"els": BLD5 + [SCAF, {"t": "rail", "x": 960, "y": RF - 14, "w": 560, "color": "green", "m": 120}] + ROOFW + [V(1430, 200, "Леса"),
              T("ЛЕСА И ОГРАЖДЕНИЕ", 400, "Леса", color="green"), T("ШТРАФЫ КОМПАНИИ И ДИРЕКТОРУ", 510, "оштрафовали", color="yel", size=40),
              T("НИКТО НЕ УПАЛ — ПОВЕЗЛО", 620, "Повезло", size=44)], "cam": cam((1.0, 1.05), (1250, 500))}

# ---------- 6. 18:00 Мачта у проводов ----------
ROAD = [SKY, G(), R(0, 846, 1920, 14, "concrete2"), {"t": "poly", "pts": [[700, 860], [760, 700], [900, 660], [1000, 720], [1040, 860]], "color": [40, 110, 50]},
        {"t": "pole", "x": 880, "y": 860, "h": 640}, {"t": "pole", "x": 1820, "y": 860, "h": 640}, {"t": "powerline", "y": 228, "x1": 880, "x2": 1820},
        {"t": "night", "a": 150}]
MAST = {"t": "mast", "x": 1300, "y": 860, "h": 360}
PUSH = W(1530, 860, flip=True)
SC["f_story"] = {"els": ROAD + [dict(MAST, word="мачту"), dict(PUSH, word="Рабочий"), RING(1300, 330, 110, "провода"),
                 T("ТЕМНЕЕТ", 400, "Темнеет", color="yel"), T("МАЧТА ПОДНЯТА", 510, "поднятыми"), T("НАД НЕЙ ПРОВОДА", 620, "провода")],
                 "cam": cam((1.0, 1.05), (1300, 480))}
SC["f_q"] = Qs(ROAD + [MAST, PUSH], (1300, 480))
SC["f_case1"] = {"els": ROAD + [MAST, PUSH, T("НОЧЬЮ У ТРАССЫ", 400, "Ночью", color="yel"), T("ТОЛКАЛ МАЧТУ", 510, "толкал")],
                 "cam": cam((1.0, 1.05), (1300, 480))}
SC["f_case2"] = {"els": ROAD + [dict(MAST, move={"word": "задевает", "to": [1240, 860], "dur": 0.5}), dict(PUSH, move={"word": "Ожоги", "to": [1560, 860], "dur": 0.6, "rot": 80}),
                 {"t": "spark", "x": 1240, "y": 300, "r": 90, "word": "задевает"}, T("11 000 ВОЛЬТ", 400, "одиннадцать", color="yel"), T("ОЖОГИ ДО КОСТИ", 510, "Ожоги")],
                 "cam": cam((1.04, 1.1), (1300, 480), shake={"word": "задевает", "dur": 0.8})}
SC["f_bad1"] = {"els": ROAD + [MAST, PUSH, {"t": "plan", "x": 1640, "y": 620, "s": 0.8, "word": "оценили"}, X(1700, 520, "оценили"),
                T("ПРОВОДА НЕ ОЦЕНИЛИ", 400, "оценили"), T("ПО НАРЯДУ-ДОПУСКУ", 510, "наряду", color="green")], "cam": cam((1.0, 1.05), (1300, 480))}
LOW = dict(MAST, h=120)
SC["f_bad2"] = {"els": ROAD + [dict(MAST, hide="двух"), PUSH, X(1450, 330, "поднятой", hide="двух"), dict(LOW, word="двух"),
                {"t": "dim", "x1": 1420, "y1": 318, "x2": 1420, "y2": 600, "label": "≥ 2 М", "word": "двух", "dx": 100, "size": 46, "color": "green"},
                V(1450, 330, "двух"), T("ВЕЗЛИ ПОДНЯТОЙ", 400, "поднятой"), T("СНЯТЬ НАПРЯЖЕНИЕ", 510, "напряжение", color="green"), T("ИЛИ НЕ БЛИЖЕ 2 М", 620, "двух", color="green")],
                "cam": cam((1.0, 1.05), (1300, 480))}
SC["f_ok"] = {"els": ROAD + [dict(LOW, lit=False), PUSH, V(1300, 480, "опустить"), T("ОПУСТИТЬ — ПЕРЕВЕЗТИ", 400, "опустить", color="green", size=44),
              T("ПОДНЯТЬ ВДАЛИ ОТ ЛИНИИ", 510, "вдали", color="green", size=44), T("ШТРАФ £60 000", 620, "штраф", color="yel")],
              "cam": cam((1.0, 1.05), (1300, 480))}

# ---------- служебные ----------
BASES = {1: TRK + SLABS + [ONB], 2: ROOM + [BOARDS, WALL, SWEEP], 3: HALL3 + [STEP, TOPW, GUN], 4: HOUSE + FOAM + [ROOFER],
         5: BLD5 + MAKESHIFT + ROOFW, 6: ROAD + [MAST, PUSH]}
for n, b in BASES.items(): SC[f"ch{n}"] = {"els": b, "cam": cam((1.12, 1.22), (1300, 520))}
SC["hook"] = {"els": BLD5 + MAKESHIFT + ROOFW + [big("6", "шесть", "red", 420, 380, 320), T("СИТУАЦИЙ ЗА СМЕНУ", 610, "шесть", color="yel"),
              T("НАЙДИ ОШИБКИ", 720, "Найди"), T("СЮЖЕТ УСЛОВНЫЙ • СЛУЧАИ РЕАЛЬНЫЕ", 820, "Сюжет", color="yel", size=34)],
              "cam": cam((1.0, 1.06), (1250, 500))}
SC["cover"] = {"els": BLD5 + MAKESHIFT + ROOFW + [PHONE, {"t": "ring", "x": 1430, "y": RF - 90, "r": 130}], "cam": cam()}
SC["memo"] = {"els": BLD5 + [SCAF, {"t": "rail", "x": 960, "y": RF - 14, "w": 560, "color": "green", "m": 120}] + ROOFW + [{"t": "night", "a": 90}],
              "cam": cam((1.0, 1.04), (1250, 500))}
SC["outro"] = {"els": TRK + SLABS + GPOSTS + [W(780, 860), W(890, 860, flip=True)], "cam": cam((1.0, 1.05), (1150, 560))}

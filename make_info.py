"""Инфографика «Каска и Правила»: плоские схемы, нарисованные кодом, с анимацией по словам голоса.
Сцена = {"els": [элементы...], "cam": {...}}. Холст 1080x1920.
Главное держать в зоне y=480..1150 (сверху заголовок, с y=1180 идут субтитры).

Статичные элементы ("t"):
  sky | ground{y} | building{x,y,w,h,floors} | slab{x,y,w} | hole{x,y,w}
  scaffold{x,base,w,levels:[y..], guard:[bool..], toe:bool, loose:[номер яруса]}
  worker{x,y,s,harness,pose:"stand|fall|crouch",flip,civil}  (x,y — точка ног; civil — прохожий без каски и жилета)
  trench{x,y,w,d,shoring} | spoil{x,y,w,h} | powerline{y,x1,x2} | pole{x,y,h}
  excavator{x,y,s,flip} | truck{x,y,s,flip} | crane{x,y,h,reach,flip} | roof{x,y,w,fragile:[x1,x2]}
  telehandler{x,y,s,flip,lift} (телескопический погрузчик, вилы справа) | phone{x,y,s} (значок телефона)
  zone{x,y,w,h,color} | rail{x,y,w,color,m} | box{x,y,w,h,color,outline} | rect{x,y,w,h,color} (сплошная заливка, напр. помещение в разрезе)
  col{x,y1,y2,w} (колонна/стена в разрезе) | plank{x,y,w,rot} (доска/щит) или plank{x,y,w,bow} (доска-мостик с прогибом) | stairs{x1,y1,x2,y2,n} (лестничный марш, 1 — низ, 2 — верх)
  stepladder{x,y,h,broken} | tower{x,base,w,h,sheet,outrig} | tipper{x,y,s,raise,flip} | bucket{x,y,s}
  water{x,y,w,h} | plank{x,y,w,bow} | lamp{x,y} | panels{x,y,n,w,h} | lift{x,y,h} | line{x1,y1,x2,y2,color,w} | night{a}
  mill{x,y,s,guard,drum_dx} (дорожная фреза, guard — кожух барабана) | forklift{x,y,s,h,bucket,flip} (вилочный погрузчик, h — подъём, bucket — ковш)
  sign{x,y,s,kind:"warn|arrow"} (дорожный знак на стойке)
  truck_rear{x,y,s,rot} (самосвал сзади: x — середина, y — низ колёс, rot — крен влево в градусах вокруг левого колеса)
  poly{pts:[[x,y]..],color} (произвольный многоугольник: насыпь, откос, конус)
  breaker{x,y,s} (отбойный молоток, y — остриё) | cable{x1,x2,y,w} (кабель в грунте) | spark{x,y,r} (вспышка тока)
  shovel{x,y,s} | locator{x,y,s} (трассоискатель) | flag{x,y,s} (метка трассы) | fence{x,y,w,h} (металлический забор)
  flame{x,y,s} (пламя, мерцает само) | smoke{x,y,s} (дым) | extinguisher{x,y,s} (огнетушитель) | weld{x,y,s} (искры сварки, мерцают)
  foam{x,y,w,h} (плиты горючего утеплителя, y — верх) | hvac{x,y,s} (наружный блок теплового насоса) | ladder{x,y1,y2,w} (лестница в разрезе) | lean{x,y,h,ang,w} (приставная лестница под углом) | horn{x,y,s} (сирена тревоги)
  flatbed{x,y,s,posts} (бортовая машина с манипулятором, стойки на платформе) | mast{x,y,h,lit} (передвижная осветительная мачта)
  mewp{x,y,h} (ножничный подъёмник с люлькой: x — середина, y — низ, h — высота пола люльки)
  blocks{x,y,nx,ny,bw,bh} (штабель бетонных блоков на поддоне: x — середина, y — низ) | plan{x,y,s} (лист чертежа/проекта, x,y — центр)
  worker.mask: true — сварочная маска
  move.rot у любого элемента: поворот вокруг move.pivot (опрокидывание)
Отметки: x{x,y,r} | check{x,y,r} | dim{x1,y1,x2,y2,label} | ring{x,y,r} | tag{x,y,text,color} | big{y,text,color}
Любой элемент: "word": появляется на этом слове (с «выпрыгиванием»), "hide": исчезает на этом слове,
  "move": {"word","to":[x,y],"dur","rot"} — движение (например падение рабочего).
Камера: "cam": {"zoom":[1.0,1.08], "focus":[x,y], "shake":{"word","dur"}}
"""
import math, random, subprocess
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30
FT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
C = {"sky1": (196, 214, 224), "sky2": (236, 241, 244), "ground": (122, 92, 70), "ground2": (98, 72, 54),
     "brick": (178, 98, 62), "brick2": (150, 80, 50), "win": (70, 90, 105), "steel": (150, 160, 168), "steel2": (95, 105, 112),
     "wood": (205, 160, 95), "wood2": (160, 120, 65), "yel": (255, 212, 0), "red": (230, 38, 47), "green": (40, 190, 80),
     "blk": (20, 20, 20), "wht": (255, 255, 255), "skin": (225, 180, 140), "vest": (255, 120, 20), "suit": (60, 66, 75),
     "concrete": (170, 170, 165), "concrete2": (135, 135, 130), "soil": (140, 100, 65), "soil2": (110, 78, 50), "room": (88, 84, 80)}

def font(p, s): return ImageFont.truetype(p, s)

def set_size(w, h):
    """Размер кадра: 1080x1920 (Shorts, по умолчанию) или 1920x1080 (длинный ролик)."""
    global W, H; W, H = w, h

# ---------- рисование ----------
def d_sky(d, e):
    for y in range(H):
        k = y / H; d.line([(0, y), (W, y)], fill=tuple(int(C["sky1"][i] * (1 - k) + C["sky2"][i] * k) for i in range(3)))

def d_ground(d, e):
    y = e.get("y", 1500); d.rectangle([0, y, W, H], fill=C["ground"]); d.rectangle([0, y, W, y + 14], fill=C["ground2"])

def d_building(d, e):
    x, y, w, h, fl = e["x"], e["y"], e["w"], e["h"], e.get("floors", 2)
    d.rectangle([x, y, x + w, y + h], fill=C["brick"])
    for yy in range(int(y), int(y + h), 28): d.line([(x, yy), (x + w, yy)], fill=C["brick2"], width=2)
    fh = h / fl
    for f in range(fl):
        for i in range(3):
            wx = x + w * (0.12 + 0.3 * i); wy = y + f * fh + fh * 0.25
            d.rectangle([wx, wy, wx + w * 0.16, wy + fh * 0.4], fill=C["win"], outline=C["blk"], width=4)
    d.polygon([(x - 20, y), (x + w / 2, y - h * 0.22), (x + w + 20, y)], fill=C["brick2"])

def d_stepladder(d, e):
    """Стремянка: x,y — низ середины, h — высота; broken — подломившаяся нога."""
    x, y, h = e["x"], e["y"], e.get("h", 300); col = C["steel"]
    top = (x, y - h); a = (x - h * 0.28, y); b = (x + h * 0.28, y) if not e.get("broken") else (x + h * 0.45, y - h * 0.08)
    d.line([top, a], fill=col, width=14); d.line([top, b], fill=col, width=14)
    for k in range(1, 6):
        yy = y - h * k / 6; dx = h * 0.28 * (1 - k / 6); d.line([(x - dx, yy), (x - dx + 40, yy)], fill=C["steel2"], width=8)
    d.rectangle([x - 30, y - h - 12, x + 30, y - h + 6], fill=C["steel2"])

def d_tower(d, e):
    """Передвижная вышка-тура: x — левый край, base — низ, w, h; sheet — сетка/плёнка, outrig — аутригеры (опоры)."""
    x, b, w, h = e["x"], e["base"], e.get("w", 200), e.get("h", 520)
    for sx in (x, x + w): d.rectangle([sx - 8, b - h, sx + 8, b], fill=C["steel"], outline=C["steel2"], width=2)
    for k in range(int(h // 130) + 1):
        yy = b - 30 - k * 130; d.line([(x, yy), (x + w, yy - 100)], fill=C["steel2"], width=6); d.line([(x, yy), (x + w, yy)], fill=C["steel2"], width=6)
    d.rectangle([x - 10, b - h, x + w + 10, b - h + 18], fill=C["wood"], outline=C["wood2"])
    rails(d, x, b - h, w, True, C["steel"], 100)
    for cx in (x, x + w): d.ellipse([cx - 16, b - 6, cx + 16, b + 26], fill=C["blk"])
    if e.get("outrig"):
        for cx, sg in ((x, -1), (x + w, 1)): d.line([(cx, b - 120), (cx + sg * 120, b)], fill=C["green"], width=12)
    if e.get("sheet"): d.rectangle([x - 6, b - h - 110, x + w + 6, b - 20], fill=(70, 130, 200, 200), outline=(40, 90, 160, 255), width=4)

def d_tipper(d, e, canvas):
    """Самосвал с поднятым кузовом: x,y — середина низа, s, raise — угол подъёма кузова."""
    s = e.get("s", 1.0); W2, H2 = int(620 * s), int(520 * s); im = Image.new("RGBA", (W2, H2), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    base = H2 - 20 * s
    g.rectangle([420 * s, base - 190 * s, 590 * s, base - 70 * s], fill=C["yel"], outline=C["blk"], width=int(4 * s))
    g.rectangle([450 * s, base - 175 * s, 570 * s, base - 125 * s], fill=C["win"]); g.rectangle([30 * s, base - 80 * s, 420 * s, base - 60 * s], fill=C["blk"])
    for cx in (100, 280, 510): g.ellipse([(cx - 42) * s, base - 84 * s, (cx + 42) * s, base], fill=C["blk"])
    body = Image.new("RGBA", (W2, H2), (0, 0, 0, 0)); bg = ImageDraw.Draw(body)
    bg.polygon([(30 * s, base - 230 * s), (400 * s, base - 230 * s), (400 * s, base - 80 * s), (40 * s, base - 80 * s)], fill=C["vest"], outline=C["blk"])
    body = body.rotate(e.get("raise", 0), center=(40 * s, base - 80 * s), resample=Image.BICUBIC); im.alpha_composite(body)
    if e.get("flip"): im = im.transpose(Image.FLIP_LEFT_RIGHT)
    canvas.alpha_composite(im, (int(e["x"] - im.width / 2), int(e["y"] - im.height)))

def d_bucket(d, e):
    """Ковш экскаватора (подпорка): x,y — низ, s."""
    x, y, s = e["x"], e["y"], e.get("s", 1.0)
    d.polygon([(x - 70 * s, y), (x + 70 * s, y), (x + 90 * s, y - 150 * s), (x - 60 * s, y - 170 * s)], fill=C["yel"], outline=C["blk"])
    for k in range(5): d.polygon([(x - 60 * s + k * 30 * s, y), (x - 45 * s + k * 30 * s, y + 18 * s), (x - 30 * s + k * 30 * s, y)], fill=C["steel2"])

def d_water(d, e):
    x, y, w, h = e["x"], e["y"], e["w"], e["h"]
    d.rectangle([x, y, x + w, y + h], fill=(55, 95, 140))
    for k in range(3):
        yy = y + 20 + k * 40; d.line([(xx, yy + 8 * math.sin(xx / 25)) for xx in range(int(x) + 10, int(x + w) - 10, 6)], fill=(150, 190, 230), width=4)

def d_rect(d, e):
    c = e.get("color", "room"); d.rectangle([e["x"], e["y"], e["x"] + e["w"], e["y"] + e["h"]], fill=C.get(c) if isinstance(c, str) else tuple(c))

def d_col(d, e):
    x, w = e["x"], e.get("w", 40); d.rectangle([x - w / 2, e["y1"], x + w / 2, e["y2"]], fill=C["concrete"], outline=C["concrete2"], width=4)

def d_plank(d, e):
    """Доска: с "bow" — мостик с прогибом (широкие ролики), иначе прямая доска/щит под углом "rot"."""
    if "bow" in e:
        x, y, w, bow = e["x"], e["y"], e["w"], e["bow"]
        pts = [(x + w * t / 20, y + bow * math.sin(math.pi * t / 20)) for t in range(21)]
        d.line(pts, fill=C["wood2"], width=26); d.line(pts, fill=C["wood"], width=18); return
    x, y, w, a = e["x"], e["y"], e["w"], math.radians(e.get("rot", 0)); h = e.get("h", 18)
    ca, sa = math.cos(a), math.sin(a)
    pts = [(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in ((0, 0), (w, 0), (w, h), (0, h))]
    d.polygon(pts, fill=C.get(e.get("color", "wood")), outline=C["wood2"])

def d_stairs(d, e):
    x1, y1, x2, y2, n = e["x1"], e["y1"], e["x2"], e["y2"], e.get("n", 9)
    d.polygon([(x1, y1), (x2, y2), (x2, y2 + 40), (x1 + 40, y1)], fill=C["concrete2"])
    sx, sy = (x2 - x1) / n, (y2 - y1) / n; pts = [(x1, y1)]
    for k in range(n): pts += [(x1 + k * sx, y1 + (k + 1) * sy), (x1 + (k + 1) * sx, y1 + (k + 1) * sy)]
    pts += [(x2, y2 + 40), (x1 + 40, y1)]; d.polygon(pts, fill=C["concrete"], outline=C["concrete2"])

def d_lamp(d, e):
    x, y = e["x"], e["y"]; d.ellipse([x - 40, y - 40, x + 40, y + 40], fill=(255, 220, 60, 90)); d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=C["yel"], outline=C["blk"], width=3)
    d.rectangle([x - 4, y + 16, x + 4, y + 90], fill=C["blk"])

def d_panels(d, e):
    """Ряд стеновых панелей (сэндвич): x,y — верх слева, n, w, h."""
    for k in range(e.get("n", 4)):
        x = e["x"] + k * e.get("w", 110); d.rectangle([x, e["y"], x + e.get("w", 110) - 6, e["y"] + e["h"]], fill=(232, 236, 238), outline=C["steel2"], width=4)

def d_lift(d, e):
    """Ножничный подъёмник: x — центр, y — низ, h — высота платформы."""
    x, y, h = e["x"], e["y"], e.get("h", 400); w = 220
    d.rectangle([x - w / 2, y - 60, x + w / 2, y - 10], fill=C["vest"], outline=C["blk"], width=3)
    for cx in (x - 80, x + 80): d.ellipse([cx - 22, y - 34, cx + 22, y + 10], fill=C["blk"])
    n = 3; seg = (h - 80) / n
    for k in range(n):
        y0 = y - 60 - k * seg; d.line([(x - 90, y0), (x + 90, y0 - seg)], fill=C["steel2"], width=10); d.line([(x + 90, y0), (x - 90, y0 - seg)], fill=C["steel2"], width=10)
    d.rectangle([x - w / 2, y - h - 20, x + w / 2, y - h], fill=C["vest"], outline=C["blk"], width=3)
    rails(d, x - w / 2, y - h - 20, w, False, C["yel"], 100)

def d_line(d, e):
    d.line([(e["x1"], e["y1"]), (e["x2"], e["y2"])], fill=C.get(e.get("color", "green")), width=e.get("w", 14))

def d_night(d, e, canvas):  # ночь: полупрозрачное затемнение всего кадра
    lay = Image.new("RGBA", canvas.size, (10, 15, 40, e.get("a", 150))); canvas.alpha_composite(lay)

def d_box(d, e):
    """Прямоугольник: оконный проём, щит, трап. color — имя цвета из C."""
    d.rectangle([e["x"], e["y"], e["x"] + e["w"], e["y"] + e["h"]], fill=C.get(e.get("color", "blk")), outline=C.get(e.get("outline", "blk")), width=e.get("lw", 4))

def d_slab(d, e):
    d.rectangle([e["x"], e["y"], e["x"] + e["w"], e["y"] + 40], fill=C["concrete"], outline=C["concrete2"], width=4)

def d_hole(d, e):
    d.rectangle([e["x"], e["y"] - 2, e["x"] + e["w"], e["y"] + 42], fill=C["blk"])

def d_scaffold(d, e):
    x, base, w, lv = e["x"], e["base"], e["w"], e["levels"]; top = min(lv) - 120
    for sx in (x, x + w):
        d.rectangle([sx - 9, top, sx + 9, base], fill=C["steel"], outline=C["steel2"], width=3)
    for i in range(len(lv) - 1):  # диагонали
        d.line([(x, lv[i]), (x + w, lv[i + 1])], fill=C["steel2"], width=8)
    guard = e.get("guard", [True] * len(lv)); loose = e.get("loose", [])
    for i, y in enumerate(lv):
        if i == 0: continue
        if i in loose:
            d.polygon([(x - 5, y), (x + w * 0.55, y - 4), (x + w * 0.55, y + 18), (x - 5, y + 22)], fill=C["wood"], outline=C["wood2"])
            d.polygon([(x + w * 0.55, y + 2), (x + w + 40, y + 40), (x + w + 36, y + 62), (x + w * 0.55, y + 24)], fill=C["wood"], outline=C["wood2"])
        else:
            d.rectangle([x - 5, y, x + w + 5, y + 22], fill=C["wood"], outline=C["wood2"], width=3)
        if i < len(guard) and guard[i]: rails(d, x, y, w, e.get("toe", True), C["steel"], e.get("m", 140))

def rails(d, x, y, w, toe, col, m=140):
    """Ограждение: перила 1,1 м, промежуточная 0,55 м, бортовая доска 0,15 м (m — пикселей на метр)."""
    for hh in (1.1 * m, 0.55 * m):
        d.rectangle([x - 5, y - hh - 7, x + w + 5, y - hh + 7], fill=col, outline=C["steel2"], width=2)
    if toe: d.rectangle([x - 5, y - 0.15 * m, x + w + 5, y], fill=C["yel"], outline=C["blk"], width=2)
    for px in (x, x + w): d.rectangle([px - 8, y - 1.1 * m - 7, px + 8, y], fill=col)

def d_rail(d, e): rails(d, e["x"], e["y"], e["w"], e.get("toe", True), C.get(e.get("color", "steel"), C["steel"]), e.get("m", 140))

def worker_sprite(e):
    s = e.get("s", 1.0); pose = e.get("pose", "stand"); Wd, Hd = int(260 * s), int(330 * s)
    im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = Wd / 2
    def L(p, q, col, wdt): d.line([p, q], fill=col, width=int(wdt * s));
    def cap(p, r, col): d.ellipse([p[0] - r * s, p[1] - r * s, p[0] + r * s, p[1] + r * s], fill=col)
    foot = Hd - 6 * s; hip = (cx, foot - 95 * s); neck = (cx, hip[1] - 95 * s); head = (cx, neck[1] - 30 * s)
    if pose == "crouch": hip = (cx, foot - 60 * s); neck = (cx + 15 * s, hip[1] - 90 * s); head = (neck[0], neck[1] - 30 * s)
    arm = [(-45, 70), (45, 70)] if pose != "fall" else [(-80, -40), (80, -40)]
    leg = [(-30, 0), (30, 0)] if pose != "fall" else [(-60, -10), (55, 10)]
    for lx, ly in leg:
        L(hip, (cx + lx * s, foot + ly * s), C["suit"], 30); cap((cx + lx * s, foot + ly * s), 16, C["blk"])
    civil = e.get("civil")
    L(hip, neck, (70, 110, 170) if civil else C["vest"], 62)
    if not civil: d.rectangle([cx - 31 * s, hip[1] - 70 * s, cx + 31 * s, hip[1] - 58 * s], fill=(235, 235, 235))  # светоотражающая полоса
    for ax, ay in arm:
        L((neck[0], neck[1] + 12 * s), (neck[0] + ax * s, neck[1] + ay * s), C["suit"], 24); cap((neck[0] + ax * s, neck[1] + ay * s), 13, C["skin"])
    cap(head, 27, C["skin"])
    if civil:
        d.pieslice([head[0] - 28 * s, head[1] - 30 * s, head[0] + 28 * s, head[1] + 14 * s], 180, 360, fill=(70, 50, 35))  # волосы
        if e.get("flip"): im = im.transpose(Image.FLIP_LEFT_RIGHT)
        return im
    d.pieslice([head[0] - 33 * s, head[1] - 40 * s, head[0] + 33 * s, head[1] + 22 * s], 180, 360, fill=C["yel"])
    d.rectangle([head[0] - 40 * s, head[1] - 12 * s, head[0] + 40 * s, head[1] - 4 * s], fill=C["yel"])
    if e.get("mask"): d.rounded_rectangle([head[0] - 27 * s, head[1] - 10 * s, head[0] + 29 * s, head[1] + 32 * s], 8 * s, fill=(35, 40, 48)); d.rectangle([head[0] - 16 * s, head[1] + 1 * s, head[0] + 20 * s, head[1] + 12 * s], fill=(70, 160, 90))
    if e.get("harness"):
        L((cx - 28 * s, neck[1] + 8 * s), (cx + 28 * s, hip[1] - 10 * s), C["red"], 9)
        L((cx + 28 * s, neck[1] + 8 * s), (cx - 28 * s, hip[1] - 10 * s), C["red"], 9)
    if e.get("flip"): im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im

def d_worker(d, e, canvas):
    sp = worker_sprite(e); canvas.alpha_composite(sp, (int(e["x"] - sp.width / 2), int(e["y"] - sp.height)))

def d_trench(d, e):
    x, y, w, dp = e["x"], e["y"], e["w"], e["d"]
    d.rectangle([x, y, x + w, y + dp], fill=C["soil2"])
    for i in range(0, int(dp), 24): d.line([(x, y + i), (x + 16, y + i + 10)], fill=C["soil"], width=3)
    if e.get("shoring"):
        for sx in (x + 8, x + w - 30): d.rectangle([sx, y - 15, sx + 22, y + dp], fill=C["wood"], outline=C["wood2"], width=3)
        for k in range(1, 4): d.rectangle([x + 30, y + dp * k / 4 - 9, x + w - 30, y + dp * k / 4 + 9], fill=C["steel"], outline=C["steel2"])

def d_spoil(d, e):
    x, y, w, h = e["x"], e["y"], e["w"], e["h"]
    d.polygon([(x, y), (x + w * 0.2, y - h * 0.8), (x + w * 0.5, y - h), (x + w * 0.8, y - h * 0.7), (x + w, y)], fill=C["soil"], outline=C["soil2"])

def d_powerline(d, e):
    for k in range(3):
        yy = e["y"] + k * 40; pts = [(xx, yy + 25 * math.sin(math.pi * (xx - e.get("x1", 0)) / (e.get("x2", W) - e.get("x1", 0)))) for xx in range(e.get("x1", 0), e.get("x2", W) + 1, 20)]
        d.line(pts, fill=C["blk"], width=6)

def d_pole(d, e):
    x, y, h = e["x"], e["y"], e["h"]
    d.polygon([(x - 30, y), (x - 8, y - h), (x + 8, y - h), (x + 30, y)], fill=C["concrete2"])
    d.rectangle([x - 90, y - h, x + 90, y - h + 18], fill=C["concrete2"])

def d_excavator(d, e, canvas):
    s = e.get("s", 1.0); im = Image.new("RGBA", (int(520 * s), int(420 * s)), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.rounded_rectangle([20 * s, 330 * s, 330 * s, 410 * s], 35 * s, fill=C["blk"])
    for cx in range(60, 320, 60): g.ellipse([(cx - 22) * s, 348 * s, (cx + 22) * s, 392 * s], fill=C["steel2"])
    g.rectangle([40 * s, 210 * s, 320 * s, 330 * s], fill=C["yel"], outline=C["blk"], width=int(4 * s))
    g.rectangle([60 * s, 120 * s, 180 * s, 215 * s], fill=C["yel"], outline=C["blk"], width=int(4 * s))
    g.rectangle([75 * s, 135 * s, 165 * s, 190 * s], fill=C["win"])
    g.line([(300 * s, 230 * s), (430 * s, 60 * s), (500 * s, 250 * s)], fill=C["yel"], width=int(30 * s))
    g.polygon([(470 * s, 240 * s), (520 * s, 250 * s), (505 * s, 320 * s), (455 * s, 300 * s)], fill=C["steel2"])
    if e.get("flip"): im = im.transpose(Image.FLIP_LEFT_RIGHT)
    canvas.alpha_composite(im, (int(e["x"] - im.width / 2), int(e["y"] - im.height)))

def d_truck(d, e, canvas):
    s = e.get("s", 1.0); im = Image.new("RGBA", (int(560 * s), int(300 * s)), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.polygon([(20 * s, 80 * s), (360 * s, 60 * s), (380 * s, 210 * s), (30 * s, 210 * s)], fill=C["vest"], outline=C["blk"])
    g.rectangle([380 * s, 100 * s, 540 * s, 220 * s], fill=C["yel"], outline=C["blk"], width=int(4 * s))
    g.rectangle([420 * s, 115 * s, 520 * s, 165 * s], fill=C["win"])
    for cx in (90, 260, 470): g.ellipse([(cx - 42) * s, 200 * s, (cx + 42) * s, 284 * s], fill=C["blk"]); g.ellipse([(cx - 16) * s, 226 * s, (cx + 16) * s, 258 * s], fill=C["steel"])
    if e.get("flip"): im = im.transpose(Image.FLIP_LEFT_RIGHT)
    canvas.alpha_composite(im, (int(e["x"] - im.width / 2), int(e["y"] - im.height)))

def d_telehandler(d, e, canvas):
    """Телескопический погрузчик (вид сбоку, вилы справа): x,y — середина низа, s; flip — вилы слева; lift — подъём стрелы в градусах."""
    s = e.get("s", 1.0); W2, H2 = int(640 * s), int(680 * s); im = Image.new("RGBA", (W2, H2), (0, 0, 0, 0)); g = ImageDraw.Draw(im)  # запас сверху: поднятая стрела не обрезается
    base = H2 - 10 * s
    g.rounded_rectangle([40 * s, base - 170 * s, 500 * s, base - 70 * s], 18 * s, fill=C["yel"], outline=C["blk"], width=int(4 * s))
    g.rectangle([150 * s, base - 300 * s, 290 * s, base - 160 * s], fill=C["yel"], outline=C["blk"], width=int(4 * s))
    g.rectangle([168 * s, base - 285 * s, 275 * s, base - 200 * s], fill=C["win"])
    boom = Image.new("RGBA", (W2, H2), (0, 0, 0, 0)); bg = ImageDraw.Draw(boom)
    piv = (60 * s, base - 190 * s)
    bg.polygon([(piv[0], piv[1] - 26 * s), (540 * s, base - 200 * s), (540 * s, base - 160 * s), (piv[0], piv[1] + 26 * s)], fill=C["yel"], outline=C["blk"])
    bg.rectangle([530 * s, base - 215 * s, 556 * s, base - 60 * s], fill=C["steel2"])
    bg.rectangle([556 * s, base - 76 * s, 636 * s, base - 62 * s], fill=C["steel2"])
    boom = boom.rotate(e.get("lift", 0), center=piv, resample=Image.BICUBIC); im.alpha_composite(boom)
    g = ImageDraw.Draw(im)
    for cx in (130, 410): g.ellipse([(cx - 62) * s, base - 124 * s, (cx + 62) * s, base], fill=C["blk"]); g.ellipse([(cx - 24) * s, base - 86 * s, (cx + 24) * s, base - 38 * s], fill=C["steel"])
    g.ellipse([60 * s, base - 320 * s, 90 * s, base - 290 * s], fill=C["vest"])  # маячок
    g.rectangle([71 * s, base - 292 * s, 79 * s, base - 170 * s], fill=C["blk"])
    if e.get("flip"): im = im.transpose(Image.FLIP_LEFT_RIGHT)
    canvas.alpha_composite(im, (int(e["x"] - im.width / 2), int(e["y"] - im.height)))

def d_phone(d, e):
    """Мобильный телефон (значок): x,y — центр, s."""
    x, y, s = e["x"], e["y"], e.get("s", 1.0); w, h = 70 * s, 120 * s
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], 14 * s, fill=C["blk"], outline=C["wht"], width=int(4 * s))
    d.rectangle([x - w / 2 + 8 * s, y - h / 2 + 16 * s, x + w / 2 - 8 * s, y + h / 2 - 22 * s], fill=(90, 170, 240))
    d.ellipse([x - 6 * s, y + h / 2 - 17 * s, x + 6 * s, y + h / 2 - 5 * s], fill=C["wht"])

def d_crane(d, e):
    x, y, h, r = e["x"], e["y"], e["h"], e.get("reach", 500); sg = -1 if e.get("flip") else 1
    d.rectangle([x - 110, y - 110, x + 110, y], fill=C["yel"], outline=C["blk"], width=4)
    for cx in (x - 70, x + 70): d.ellipse([cx - 40, y - 40, cx + 40, y + 40], fill=C["blk"])
    tip = (x + sg * r, y - h); d.line([(x, y - 100), tip], fill=C["yel"], width=34); d.line([(x, y - 100), tip], fill=C["blk"], width=4)
    d.line([tip, (tip[0], tip[1] + 260)], fill=C["blk"], width=4); d.rectangle([tip[0] - 40, tip[1] + 260, tip[0] + 40, tip[1] + 320], fill=C["steel2"])

def d_roof(d, e):
    x, y, w = e["x"], e["y"], e["w"]
    d.polygon([(x, y), (x + w, y), (x + w - 40, y + 70), (x + 40, y + 70)], fill=C["concrete2"])
    for i in range(int(x), int(x + w), 40): d.line([(i, y), (i, y + 8)], fill=C["blk"], width=2)
    if e.get("fragile"):
        a, b = e["fragile"]; d.rectangle([a, y - 6, b, y + 10], fill=(200, 230, 240), outline=C["blk"], width=3)

def hatch(d, box, col, alpha):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=col + (int(alpha * 0.35),), outline=col + (alpha,), width=6)
    for k in range(int(x0) - int(y1 - y0), int(x1), 40):
        d.line([(max(k, x0), y0 + max(0, x0 - k)), (min(k + (y1 - y0), x1), y0 + min(y1 - y0, x1 - k))], fill=col + (int(alpha * 0.6),), width=6)

def d_zone(d, e, canvas):  # полупрозрачная штриховка: рисуем на отдельном слое, иначе на непрозрачном холсте закрасится сплошь
    lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    hatch(ImageDraw.Draw(lay), (e["x"], e["y"], e["x"] + e["w"], e["y"] + e["h"]), C[e.get("color", "red")], 255); canvas.alpha_composite(lay)

def d_x(d, e):
    x, y, r = e["x"], e["y"], e.get("r", 70)
    d.ellipse([x - r, y - r, x + r, y + r], fill=C["red"], outline=C["wht"], width=8)
    k = r * 0.45; d.line([(x - k, y - k), (x + k, y + k)], fill=C["wht"], width=int(r * 0.28)); d.line([(x - k, y + k), (x + k, y - k)], fill=C["wht"], width=int(r * 0.28))

def d_check(d, e):
    x, y, r = e["x"], e["y"], e.get("r", 70)
    d.ellipse([x - r, y - r, x + r, y + r], fill=C["green"], outline=C["wht"], width=8)
    d.line([(x - r * 0.45, y), (x - r * 0.1, y + r * 0.38), (x + r * 0.5, y - r * 0.35)], fill=C["wht"], width=int(r * 0.26), joint="curve")

def d_dim(d, e):
    x1, y1, x2, y2 = e["x1"], e["y1"], e["x2"], e["y2"]; col = C.get(e.get("color", "yel"))
    d.line([(x1, y1), (x2, y2)], fill=C["blk"], width=14); d.line([(x1, y1), (x2, y2)], fill=col, width=8)
    ang = math.atan2(y2 - y1, x2 - x1)
    for (px, py), a in (((x1, y1), ang), ((x2, y2), ang + math.pi)):
        pts = [(px, py), (px + 40 * math.cos(a + 0.45), py + 40 * math.sin(a + 0.45)), (px + 40 * math.cos(a - 0.45), py + 40 * math.sin(a - 0.45))]
        d.polygon(pts, fill=col, outline=C["blk"])
    lab = e.get("label")
    if lab:
        f = font(FT, e.get("size", 64)); mx, my = (x1 + x2) / 2 + e.get("dx", 0), (y1 + y2) / 2 + e.get("dy", 0)
        tw = d.textlength(lab, font=f); d.rounded_rectangle([mx - tw / 2 - 22, my - 46, mx + tw / 2 + 22, my + 46], 20, fill=C["blk"])
        d.text((mx, my), lab, font=f, fill=col, anchor="mm")

def d_ring(d, e):
    x, y, r = e["x"], e["y"], e.get("r", 90); d.ellipse([x - r, y - r, x + r, y + r], outline=C.get(e.get("color", "red")), width=12)

def d_tag(d, e):
    f = font(FT, e.get("size", 52)); t = e["text"]; tw = d.textlength(t, font=f); y = e["y"]
    x = min(max(e["x"], tw / 2 + 50), W - tw / 2 - 50)  # не выходить за край кадра
    col = C.get(e.get("color", "red")); fg = C["blk"] if e.get("color") == "yel" else C["wht"]
    d.rounded_rectangle([x - tw / 2 - 26, y - 44, x + tw / 2 + 26, y + 44], 22, fill=col, outline=C["wht"], width=5)
    d.text((x, y), t, font=f, fill=fg, anchor="mm")

def d_big(d, e):
    f = font(FT, e.get("size", 230)); col = C.get(e.get("color", "yel"))
    d.text((e.get("x", W // 2), e["y"]), e["text"], font=f, fill=col, anchor="mm", stroke_width=14, stroke_fill=C["blk"])

def d_mill(d, e):
    """Дорожная фреза (вид сбоку): x,y — середина низа, s; guard — защитный кожух барабана; drum_dx — смещение барабана."""
    x, y, s = e["x"], e["y"], e.get("s", 1.0); L = x - 340 * s; R = x + 340 * s
    d.rounded_rectangle([L, y - 250 * s, R, y - 90 * s], 16 * s, fill=C["yel"], outline=C["blk"], width=int(4 * s))
    d.rectangle([L + 20 * s, y - 230 * s, R - 20 * s, y - 214 * s], fill=C["blk"])
    d.rectangle([x - 60 * s, y - 330 * s, x + 120 * s, y - 250 * s], fill=C["steel2"])  # пульт
    rails(d, x - 140 * s, y - 250 * s, 300 * s, False, C["steel"], 90 * s)
    d.line([(R - 10 * s, y - 150 * s), (R + 300 * s, y - 330 * s)], fill=C["blk"], width=int(34 * s))  # конвейер
    d.line([(R - 10 * s, y - 150 * s), (R + 300 * s, y - 330 * s)], fill=C["steel2"], width=int(22 * s))
    for cx in (L + 80 * s, R - 80 * s):
        d.rounded_rectangle([cx - 70 * s, y - 70 * s, cx + 70 * s, y], 30 * s, fill=C["blk"])
        d.rectangle([cx - 8 * s, y - 92 * s, cx + 8 * s, y - 66 * s], fill=C["steel2"])
    cx = x + e.get("drum_dx", 0) * s; cy = y - 52 * s; r = 50 * s
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=C["steel2"], outline=C["blk"], width=int(4 * s))
    for k in range(10):
        a = 2 * math.pi * k / 10; d.line([(cx + r * 0.6 * math.cos(a), cy + r * 0.6 * math.sin(a)), (cx + (r + 12 * s) * math.cos(a), cy + (r + 12 * s) * math.sin(a))], fill=C["blk"], width=int(8 * s))
    if e.get("guard"):
        d.rectangle([cx - r - 30 * s, cy - r - 30 * s, cx + r + 30 * s, cy + r - 4 * s], fill=C["green"], outline=C["blk"], width=int(5 * s))
        for k in range(4): d.line([(cx - r - 20 * s + k * 40 * s, cy + r - 8 * s), (cx - r + 5 * s + k * 40 * s, cy - r - 26 * s)], fill=C["wht"], width=int(6 * s))

def d_forklift(d, e):
    """Вилочный погрузчик (вилы справа): x,y — середина низа, s; h — высота подъёма каретки (px); bucket — опрокидной ковш на вилах."""
    x, y, s, h = e["x"], e["y"], e.get("s", 1.0), e.get("h", 0); sg = -1 if e.get("flip") else 1
    X = lambda v: x + sg * v * s
    d.polygon([(X(-170), y - 60 * s), (X(120), y - 60 * s), (X(120), y - 170 * s), (X(-170), y - 200 * s)], fill=C["vest"], outline=C["blk"])
    d.rectangle([min(X(-200), X(-150)), y - 200 * s, max(X(-200), X(-150)), y - 70 * s], fill=C["steel2"])  # противовес
    for a, b in ((-120, -110), (60, 70)): d.rectangle([min(X(a), X(b)), y - 380 * s, max(X(a), X(b)), y - 170 * s], fill=C["blk"])
    d.rectangle([min(X(-130), X(80)), y - 390 * s, max(X(-130), X(80)), y - 372 * s], fill=C["blk"])  # защита кабины
    top = min(y - 560 * s, y - h - 200 * s)
    d.rectangle([min(X(130), X(160)), top, max(X(130), X(160)), y - 20 * s], fill=C["steel2"], outline=C["blk"], width=3)  # мачта
    cy = y - 30 * s - h
    d.rectangle([min(X(160), X(175)), cy - 120 * s, max(X(160), X(175)), cy], fill=C["steel"])
    d.rectangle([min(X(160), X(330)), cy - 10 * s, max(X(160), X(330)), cy + 4 * s], fill=C["steel"])  # вилы
    if e.get("bucket"):
        d.polygon([(X(165), cy - 10 * s), (X(345), cy - 10 * s), (X(370), cy - 130 * s), (X(165), cy - 130 * s)], fill=(90, 140, 200), outline=C["blk"])
    for cx, r in ((-110, 52), (80, 46)): d.ellipse([X(cx) - r * s, y - 2 * r * s, X(cx) + r * s, y], fill=C["blk"]); d.ellipse([X(cx) - 18 * s, y - r * s - 18 * s, X(cx) + 18 * s, y - r * s + 18 * s], fill=C["steel"])

def d_sign(d, e):
    """Дорожный знак на стойке: x,y — низ стойки, s; kind: warn (треугольник «!») | arrow (синий круг со стрелкой)."""
    x, y, s = e["x"], e["y"], e.get("s", 1.0); top = y - 220 * s
    d.rectangle([x - 6 * s, top, x + 6 * s, y], fill=C["steel2"])
    if e.get("kind", "warn") == "warn":
        d.polygon([(x, top - 110 * s), (x - 66 * s, top + 6 * s), (x + 66 * s, top + 6 * s)], fill=C["wht"], outline=C["red"], width=int(14 * s))
        d.text((x, top - 30 * s), "!", font=font(FT, int(64 * s)), fill=C["blk"], anchor="mm")
    else:
        d.ellipse([x - 58 * s, top - 116 * s, x + 58 * s, top], fill=(30, 90, 200), outline=C["wht"], width=int(6 * s))
        d.line([(x - 30 * s, top - 58 * s), (x + 24 * s, top - 58 * s)], fill=C["wht"], width=int(14 * s))
        d.polygon([(x + 34 * s, top - 58 * s), (x + 8 * s, top - 84 * s), (x + 8 * s, top - 32 * s)], fill=C["wht"])

def d_truck_rear(d, e, canvas):
    """Самосвал, вид сзади (ширина 300*s, высота 370*s); rot — крен влево вокруг левого колеса."""
    s, x, y = e.get("s", 1.0), e["x"], e["y"]; lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    R = lambda a, b, c, dd, **k: g.rectangle([x + a * s, y - b * s, x + c * s, y - dd * s], **k)
    lw = max(2, int(5 * s))
    R(-110, 365, 110, 300, fill=C["yel"], outline=C["blk"], width=lw)  # кабина выше борта
    g.polygon([(x - 110 * s, y - 300 * s), (x - 60 * s, y - 335 * s), (x + 50 * s, y - 340 * s), (x + 115 * s, y - 300 * s)], fill=C["concrete2"], outline=C["blk"])  # щебень
    R(-130, 85, 130, 60, fill=C["blk"])
    for a, b in ((-150, -80), (80, 150)): g.rounded_rectangle([x + a * s, y - 100 * s, x + b * s, y], 14 * s, fill=C["blk"]); R(a + 32, 95, a + 38, 5, fill=C["steel2"])
    R(-150, 300, 150, 100, fill=C["vest"], outline=C["blk"], width=lw)  # задний борт
    for a in (-90, 0, 90): R(a - 6, 292, a + 6, 108, fill=(205, 90, 10))
    for a in (-135, 105): R(a, 130, a + 30, 112, fill=C["red"], outline=C["blk"], width=2)
    if e.get("rot"): lay = lay.rotate(e["rot"], center=(x - 150 * s, y), resample=Image.BICUBIC)
    canvas.alpha_composite(lay)

def d_poly(d, e):
    c = e.get("color", "ground"); d.polygon([tuple(q) for q in e["pts"]], fill=C.get(c) if isinstance(c, str) else tuple(c))

def d_breaker(d, e):
    """Отбойный молоток: x,y — остриё пики, s (высота ~150*s)."""
    x, y, s = e["x"], e["y"], e.get("s", 1.0)
    d.polygon([(x - 7 * s, y - 50 * s), (x + 7 * s, y - 50 * s), (x + 5 * s, y - 14 * s), (x, y), (x - 5 * s, y - 14 * s)], fill=C["steel2"], outline=C["blk"])
    d.rectangle([x - 20 * s, y - 130 * s, x + 20 * s, y - 46 * s], fill=C["yel"], outline=C["blk"], width=max(2, int(4 * s)))
    d.rectangle([x - 20 * s, y - 100 * s, x + 20 * s, y - 88 * s], fill=C["blk"])
    d.rounded_rectangle([x - 50 * s, y - 146 * s, x + 50 * s, y - 128 * s], 8 * s, fill=C["blk"])

def d_cable(d, e):
    """Подземный кабель в разрезе грунта: y, x1, x2, w — толщина."""
    a, b, y, w = e.get("x1", 0), e.get("x2", W), e["y"], e.get("w", 30)
    d.rectangle([a, y - w / 2, b, y + w / 2], fill=C["blk"], outline=C["wht"], width=2); d.rectangle([a, y - w / 9, b, y + w / 9], fill=C["red"])

def d_spark(d, e):
    """Электрическая вспышка: x,y — центр, r."""
    x, y, r = e["x"], e["y"], e.get("r", 110)
    for k, c in ((1.0, "red"), (0.78, "yel"), (0.45, "wht")):
        pts = [(x + r * k * (1 if i % 2 == 0 else 0.5) * math.cos(math.pi * i / 11), y + r * k * (1 if i % 2 == 0 else 0.5) * math.sin(math.pi * i / 11)) for i in range(22)]
        d.polygon(pts, fill=C[c])

def d_shovel(d, e):
    """Лопата вертикально: x,y — остриё, s (высота ~260*s)."""
    x, y, s = e["x"], e["y"], e.get("s", 1.0)
    d.rectangle([x - 6 * s, y - 250 * s, x + 6 * s, y - 70 * s], fill=C["wood"], outline=C["wood2"], width=2)
    d.rounded_rectangle([x - 28 * s, y - 262 * s, x + 28 * s, y - 246 * s], 6 * s, fill=C["wood2"])
    d.polygon([(x - 30 * s, y - 80 * s), (x + 30 * s, y - 80 * s), (x + 28 * s, y - 28 * s), (x, y), (x - 28 * s, y - 28 * s)], fill=C["steel"], outline=C["steel2"])

def d_locator(d, e):
    """Трассоискатель (прибор для поиска кабеля): x,y — низ, s; волны уходят в грунт."""
    x, y, s = e["x"], e["y"], e.get("s", 1.0)
    d.rectangle([x - 9 * s, y - 170 * s, x + 9 * s, y - 20 * s], fill=C["steel2"])
    d.rounded_rectangle([x - 34 * s, y - 34 * s, x + 34 * s, y - 6 * s], 8 * s, fill=C["yel"], outline=C["blk"], width=3)
    d.rounded_rectangle([x - 32 * s, y - 200 * s, x + 32 * s, y - 150 * s], 8 * s, fill=C["yel"], outline=C["blk"], width=3); d.rectangle([x - 20 * s, y - 190 * s, x + 20 * s, y - 166 * s], fill=C["green"])
    for r in (30, 55, 80): d.arc([x - r * s, y - r * s, x + r * s, y + r * s], 40, 140, fill=C["green"], width=max(3, int(7 * s)))

def d_flag(d, e):
    """Флажок-метка трассы: x,y — низ, s."""
    x, y, s = e["x"], e["y"], e.get("s", 1.0)
    d.rectangle([x - 4 * s, y - 110 * s, x + 4 * s, y], fill=C["wht"], outline=C["blk"], width=1); d.polygon([(x + 4 * s, y - 110 * s), (x + 64 * s, y - 86 * s), (x + 4 * s, y - 62 * s)], fill=C["red"], outline=C["blk"])

def d_fence(d, e):
    """Металлический забор: x,y — низ слева, w, h."""
    x, y, w, h = e["x"], e["y"], e["w"], e.get("h", 260); n = max(1, round(w / 30))
    for yy in (y - h * 0.85, y - h * 0.15): d.rectangle([x, yy - 7, x + w, yy + 7], fill=C["steel2"])
    for k in range(n + 1):
        px = x + w * k / n; big = k in (0, n); q = 10 if big else 5
        d.rectangle([px - q, y - h - (14 if big else 0), px + q, y + (60 if big else 0)], fill=C["steel2"])

def d_flame(d, e):
    """Пламя: x,y — низ середины, s (высота ~230*s); alt — второй кадр мерцания."""
    x, y, s = e["x"], e["y"], e.get("s", 1.0); m = -1 if e.get("alt") else 1; g = 1.08 if e.get("alt") else 1.0
    P = [(-70, 0), (-88, -60), (-62, -120), (-48, -80), (-30, -165), (8, -230), (18, -150), (44, -175), (62, -105), (84, -60), (70, 0)]
    for k, c in ((1.0, (226, 60, 25)), (0.7, (255, 140, 20)), (0.4, (255, 225, 80))):
        d.polygon([(x + m * a * k * s, y + b * k * s * g) for a, b in P], fill=c)
        d.ellipse([x - 80 * k * s, y - 34 * k * s, x + 80 * k * s, y + 14 * k * s], fill=c)

def d_smoke(d, e):
    """Дым: x,y — низ, s."""
    x, y, s = e["x"], e["y"], e.get("s", 1.0)
    for a, b, r, c in ((60, -260, 100, 95), (110, -170, 85, 85), (-10, -160, 80, 75), (30, -70, 65, 65)):
        d.ellipse([x + (a - r) * s, y + (b - r) * s, x + (a + r) * s, y + (b + r) * s], fill=(c, c, c + 4))

def d_weld(d, e):
    """Искры сварки: x,y — точка дуги, s."""
    x, y, s = e["x"], e["y"], e.get("s", 1.0); rnd = random.Random(5 if e.get("alt") else 3)
    for _ in range(16):
        a = rnd.uniform(-0.2, math.pi + 0.2); r = rnd.uniform(40, 120) * s; px, py = x + r * math.cos(a), y + r * 0.6 * math.sin(a)
        d.line([(x + (px - x) * 0.45, y + (py - y) * 0.45), (px, py)], fill=C["yel"] if _ % 2 else (255, 130, 20), width=max(3, int(5 * s)))
    d.ellipse([x - 22 * s, y - 22 * s, x + 22 * s, y + 22 * s], fill=(190, 225, 255)); d.ellipse([x - 12 * s, y - 12 * s, x + 12 * s, y + 12 * s], fill=C["wht"])

def d_extinguisher(d, e):
    """Огнетушитель: x,y — низ середины, s (высота ~150*s)."""
    x, y, s = e["x"], e["y"], e.get("s", 1.0)
    d.arc([x - 2 * s, y - 140 * s, x + 62 * s, y - 30 * s], 190, 60, fill=C["blk"], width=max(3, int(9 * s)))
    d.rounded_rectangle([x - 32 * s, y - 112 * s, x + 32 * s, y], 16 * s, fill=C["red"], outline=C["blk"], width=max(2, int(4 * s)))
    d.rectangle([x - 30 * s, y - 72 * s, x + 30 * s, y - 38 * s], fill=C["wht"]); d.rectangle([x - 11 * s, y - 130 * s, x + 11 * s, y - 110 * s], fill=C["blk"])
    d.line([(x - 26 * s, y - 148 * s), (x + 24 * s, y - 132 * s)], fill=C["blk"], width=max(3, int(11 * s)))

def d_foam(d, e):
    """Плиты горючего утеплителя: x,y — верх слева, w, h."""
    x, y, w, h = e["x"], e["y"], e["w"], e.get("h", 34); n = max(1, round(w / 110))
    for k in range(n): d.rectangle([x + w * k / n, y, x + w * (k + 1) / n, y + h], fill=(245, 200, 110), outline=(190, 135, 50), width=3)

def d_hvac(d, e):
    """Наружный блок теплового насоса: x,y — низ середины, s (190x170)."""
    x, y, s = e["x"], e["y"], e.get("s", 1.0)
    d.rectangle([x - 95 * s, y - 170 * s, x + 95 * s, y - 12 * s], fill=(228, 232, 235), outline=C["steel2"], width=max(2, int(5 * s)))
    for cx in (-70, 70): d.rectangle([x + (cx - 12) * s, y - 12 * s, x + (cx + 12) * s, y], fill=C["blk"])
    cx, cy, r = x - 20 * s, y - 91 * s, 58 * s; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(70, 80, 90), outline=C["steel2"], width=3)
    for k in range(3):
        a = k * 2 * math.pi / 3; d.pieslice([cx - r * .85, cy - r * .85, cx + r * .85, cy + r * .85], math.degrees(a), math.degrees(a) + 45, fill=C["steel"])

def d_ladder(d, e):
    """Лестница вертикальная: x — середина, y1 — верх, y2 — низ, w."""
    x, a, b, w = e["x"], e["y1"], e["y2"], e.get("w", 70)
    for k in range(int(a) + 25, int(b), 38): d.rectangle([x - w / 2, k - 4, x + w / 2, k + 4], fill=C["steel2"])
    for px in (x - w / 2, x + w / 2): d.rectangle([px - 6, a, px + 6, b], fill=C["steel"], outline=C["steel2"], width=2)

def d_lean(d, e):
    """Приставная лестница под углом: x,y — низ (опора), h — длина, ang — наклон от вертикали в градусах (+ вправо), w — ширина."""
    x, y, h, w = e["x"], e["y"], e.get("h", 400), e.get("w", 60); a = math.radians(e.get("ang", 15))
    ux, uy = math.sin(a), -math.cos(a); px, py = math.cos(a) * w / 2, math.sin(a) * w / 2
    for sx in (-1, 1): d.line([(x + sx * px, y + sx * py), (x + sx * px + ux * h, y + sx * py + uy * h)], fill=C["steel"], width=12)
    for k in range(1, int(h / 38)):
        cx, cy = x + ux * 38 * k, y + uy * 38 * k; d.line([(cx - px, cy - py), (cx + px, cy + py)], fill=C["steel2"], width=7)

def d_flatbed(d, e):
    """Бортовая машина с манипулятором (кабина справа): x — середина платформы, y — низ колёс, s; posts — стойки на платформе (True/False)."""
    x, y, s = e["x"], e["y"], e.get("s", 1.0); bw = 640 * s; x0 = x - bw / 2; top = y - 110 * s
    d.rectangle([x0, top, x0 + bw, top + 34 * s], fill=C["steel2"], outline=C["blk"], width=4)
    d.rectangle([x0 + bw, top - 170 * s, x0 + bw + 70 * s, top + 34 * s], fill=C["yel"], outline=C["blk"], width=4)  # кран-манипулятор
    d.line([(x0 + bw + 35 * s, top - 160 * s), (x0 + bw - 120 * s, top - 300 * s)], fill=C["yel"], width=int(26 * s))
    d.rectangle([x0 + bw + 70 * s, top - 150 * s, x0 + bw + 260 * s, top + 34 * s], fill=C["vest"], outline=C["blk"], width=4)  # кабина
    d.rectangle([x0 + bw + 130 * s, top - 125 * s, x0 + bw + 240 * s, top - 50 * s], fill=C["win"])
    for cx in (x0 + 110 * s, x0 + 250 * s, x0 + bw + 170 * s):
        d.ellipse([cx - 48 * s, y - 96 * s, cx + 48 * s, y], fill=C["blk"]); d.ellipse([cx - 18 * s, y - 66 * s, cx + 18 * s, y - 30 * s], fill=C["steel"])
    if e.get("posts", True):
        for px in (x0 + 140 * s, x0 + 500 * s): d.rectangle([px - 9 * s, top - 260 * s, px + 9 * s, top], fill=C["red"], outline=C["blk"], width=3)

def d_mast(d, e):
    """Передвижная осветительная мачта: x — середина тележки, y — низ колёс, h — высота мачты, lit — фонари горят."""
    x, y, h = e["x"], e["y"], e.get("h", 420)
    d.rectangle([x - 90, y - 110, x + 90, y - 40], fill=C["yel"], outline=C["blk"], width=4)
    for cx in (x - 50, x + 50): d.ellipse([cx - 34, y - 68, cx + 34, y], fill=C["blk"])
    d.line([(x + 90, y - 60), (x + 170, y - 40)], fill=C["blk"], width=8)  # дышло
    d.rectangle([x - 8, y - 110 - h, x + 8, y - 110], fill=C["steel"], outline=C["steel2"], width=2)
    hy = y - 110 - h
    if e.get("lit", True): d.ellipse([x - 120, hy - 70, x + 120, hy + 60], fill=(255, 235, 120, 110))
    d.rectangle([x - 70, hy - 26, x + 70, hy + 14], fill=C["blk"])
    for k in (-45, 0, 45): d.rectangle([x + k - 18, hy - 18, x + k + 18, hy + 6], fill=C["yel"] if e.get("lit", True) else C["steel"])

def d_mewp(d, e):
    """Подъёмник с люлькой (ножничный): x — середина, y — низ колёс, h — высота пола люльки над землёй."""
    x, y, h = e["x"], e["y"], e.get("h", 420); bw = 240
    d.rectangle([x - bw / 2 + 10, y - 80, x + bw / 2 - 10, y - 30], fill=C["yel"], outline=C["blk"], width=4)
    for cx in (x - 75, x + 75): d.ellipse([cx - 30, y - 60, cx + 30, y], fill=C["blk"])
    top = y - h; n = 4; st = (h - 90) / n
    for k in range(n):
        a, b = y - 80 - k * st, y - 80 - (k + 1) * st
        d.line([(x - 90, a), (x + 90, b)], fill=C["steel2"], width=10); d.line([(x + 90, a), (x - 90, b)], fill=C["steel2"], width=10)
    d.rectangle([x - bw / 2, top - 10, x + bw / 2, top + 10], fill=C["yel"], outline=C["blk"], width=4)
    for hh in (110, 55): d.rectangle([x - bw / 2, top - hh - 5, x + bw / 2, top - hh + 5], fill=C["yel"], outline=C["blk"], width=2)
    for px in (x - bw / 2, x + bw / 2): d.rectangle([px - 6, top - 110, px + 6, top], fill=C["yel"])

def d_horn(d, e):
    """Сирена тревоги: x,y — центр, s."""
    x, y, s = e["x"], e["y"], e.get("s", 1.0)
    d.rounded_rectangle([x - 40 * s, y - 14 * s, x + 40 * s, y + 24 * s], 6 * s, fill=C["blk"]); d.pieslice([x - 32 * s, y - 52 * s, x + 32 * s, y + 24 * s], 180, 360, fill=C["red"])
    for r in (56, 80):
        for q in ((195, 235), (305, 345)): d.arc([x - r * s, y - (r + 10) * s, x + r * s, y + (r - 10) * s], *q, fill=C["red"], width=max(3, int(8 * s)))

def d_blocks(d, e):
    """Штабель блоков на поддоне: x — середина, y — низ, nx, ny — рядов, bw, bh — размер блока."""
    nx, ny, bw, bh = e.get("nx", 4), e.get("ny", 4), e.get("bw", 42), e.get("bh", 32); x = e["x"] - nx * bw / 2; y = e["y"]
    d.rectangle([x - 4, y - 14, x + nx * bw + 4, y - 8], fill=C["wood"], outline=C["wood2"])
    for k in range(3): cx = x + 12 + k * (nx * bw - 24) / 2; d.rectangle([cx - 10, y - 8, cx + 10, y], fill=C["wood2"])
    for r in range(ny):
        for c in range(nx):
            a, b = x + c * bw, y - 14 - (r + 1) * bh
            d.rectangle([a, b, a + bw, b + bh], fill=(176, 180, 184) if (r + c) % 2 else (158, 163, 168), outline=(90, 95, 100), width=3)

def d_plan(d, e):
    """Лист проекта (чертёж): x,y — центр, s (190x230)."""
    x, y, s = e["x"], e["y"], e.get("s", 1.0); w = max(2, int(5 * s)); b = (30, 90, 170)
    d.rectangle([x - 95 * s, y - 115 * s, x + 95 * s, y + 115 * s], fill=C["wht"], outline=b, width=w)
    d.text((x, y - 85 * s), "ПРОЕКТ", font=font(FT, int(36 * s)), fill=b, anchor="mm")
    d.rectangle([x - 65 * s, y - 50 * s, x + 65 * s, y + 50 * s], outline=b, width=w); d.line([(x - 65 * s, y), (x + 65 * s, y)], fill=b, width=w)
    for k in (70, 90): d.line([(x - 65 * s, y + k * s), (x + 65 * s, y + k * s)], fill=C["steel"], width=w)

DRAW = {k[2:]: v for k, v in globals().items() if k.startswith("d_")}
NEEDS_CANVAS = {"worker", "excavator", "truck", "zone", "tipper", "night", "telehandler", "truck_rear"}
FLICKER = {"flame", "weld"}  # мерцают: два кадра рисунка по очереди
SCREEN = {"tag", "big"}  # рисуются поверх кадра после камеры: всегда видны целиком

def draw_el(canvas, e):
    d = ImageDraw.Draw(canvas, "RGBA"); f = DRAW[e["t"]]
    if e["t"] in NEEDS_CANVAS: f(d, e, canvas)
    else: f(d, e)

def layer(e):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw_el(im, e); return im

def anchor(e):
    for a, b in (("x", "y"), ("x1", "y1")):
        if a in e: return (e[a], e.get(b, H / 2))
    return (W / 2, e.get("y", H / 2))

# ---------- анимация ----------
def ease(t): return 1 - (1 - t) ** 3
def pop(t):  # 0..1 -> масштаб с «пружиной»
    if t >= 1: return 1.0
    return 1 + 0.25 * math.sin(math.pi * t) * (1 - t) + (t - 1) * 0.0 if t > 0.35 else 0.3 + 2.2 * t

def render(scene, out, dur, wt=lambda w: None, still_path=None):
    """wt(word) -> секунда от начала этой сцены (или None)."""
    els = scene["els"]; base = Image.new("RGBA", (W, H), (0, 0, 0, 255)); dyn = []
    if still_path:  # кадр для обложки: итоговое состояние (скрытые убраны, появившиеся показаны)
        for e in els:
            if not e.get("hide"): draw_el(base, {k: v for k, v in e.items() if k != "move"})
        base.convert("RGB").save(still_path); return
    for e in els:
        t_on = wt(e["word"]) if e.get("word") else None; t_off = wt(e["hide"]) if e.get("hide") else None
        mv = e.get("move"); t_mv = wt(mv["word"]) if mv and mv.get("word") else (mv.get("at", 0) if mv else None)
        scr = e["t"] in SCREEN
        if t_on is None and t_off is None and not mv and not e.get("blink") and not scr and e["t"] not in FLICKER: draw_el(base, e); continue
        dyn.append(dict(e=e, scr=scr, on=t_on if t_on is not None else (-1 if not e.get("word") else 1e9), off=t_off if t_off is not None else 1e9,
                        mv=mv, t_mv=t_mv, lay=None if mv else layer(e), lay2=layer(dict(e, alt=True)) if e["t"] in FLICKER and not mv else None))
    if still_path:  # кадр для обложки: всё видно
        im = base.copy()
        for x in dyn:
            if x["off"] < 1e9: continue
            if x["mv"]: continue
            im.alpha_composite(x["lay"])
        im.convert("RGB").save(still_path); return
    cam = scene.get("cam", {}); z0, z1 = cam.get("zoom", [1.0, 1.07]); fx, fy = cam.get("focus", [W / 2, 820])
    sh = cam.get("shake"); t_sh = wt(sh["word"]) if sh and sh.get("word") else (sh.get("at") if sh else None); sh_d = sh.get("dur", 0.5) if sh else 0
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    rnd = random.Random(7); n = max(1, int(round(dur * FPS)))
    for i in range(n):
        t = i / FPS; im = base.copy(); top = []
        for x in dyn:
            e = x["e"]
            if t < x["on"] or t >= x["off"]: continue
            if x["mv"]:
                mv = x["mv"]; k = 0 if x["t_mv"] is None or t < x["t_mv"] else ease(min(1, (t - x["t_mv"]) / mv.get("dur", 0.7)))
                if k >= 1 and "fin" in x: im.alpha_composite(x["fin"]); continue  # движение закончено: готовый слой
                dst = im
                if k >= 1: im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                e2 = dict(e); e2["x"] = e["x"] + (mv["to"][0] - e["x"]) * k
                if "y" in e: e2["y"] = e["y"] + (mv["to"][1] - e["y"]) * k  # у вышки/ЛЭП нет y — двигаем только x
                if k > 0 and mv.get("pose"): e2["pose"] = mv["pose"]
                if e["t"] == "worker":
                    sp = worker_sprite(e2).rotate(-mv.get("rot", 0) * k, expand=True, resample=Image.BICUBIC)
                    im.alpha_composite(sp, (int(e2["x"] - sp.width / 2), int(e2["y"] - sp.height)))
                elif mv.get("rot"):  # поворот любого элемента вокруг точки "pivot" (по умолчанию x,y): опрокидывание, падение
                    lay = layer(e2); px, py = mv.get("pivot", [e2["x"], e2.get("y", e2.get("base", 0))])
                    im.alpha_composite(lay.rotate(mv["rot"] * k, center=(px, py), resample=Image.BICUBIC))
                else: draw_el(im, e2)
                if k >= 1: x["fin"] = im; im = dst; im.alpha_composite(x["fin"])
                continue
            lay = x["lay2"] if x["lay2"] is not None and int(t * 8) % 2 else x["lay"]; a = 1.0
            if e.get("blink"): a = 0.55 + 0.45 * abs(math.sin(math.pi * t * 1.6))
            el = t - x["on"] if x["on"] >= 0 else 9
            dy = 0
            if el < 0.28:  # появление: проявление + «выпрыгивание» снизу с отскоком
                k = el / 0.28; a *= min(1, k * 2); dy = int(60 * (1 - ease(k)) - 14 * math.sin(math.pi * k))
            if a < 1: lay = lay.copy(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
            if x["scr"]: top.append((lay, dy)); continue
            if dy: im.alpha_composite(lay.crop((0, -dy, W, H - dy)) if dy < 0 else lay.crop((0, 0, W, H - dy)), (0, dy) if dy > 0 else (0, 0))
            else: im.alpha_composite(lay)
        z = z0 + (z1 - z0) * (t / max(dur, 0.01)); cw, ch = W / z, H / z
        ox = min(max(fx - cw / 2, 0), W - cw); oy = min(max(fy - ch / 2, 0), H - ch)
        if t_sh is not None and t_sh <= t < t_sh + sh_d:
            amp = 22 * (1 - (t - t_sh) / sh_d); ox = min(max(ox + rnd.uniform(-amp, amp), 0), W - cw); oy = min(max(oy + rnd.uniform(-amp, amp), 0), H - ch)
        fr = im.crop((int(ox), int(oy), int(ox + cw), int(oy + ch))).resize((W, H), Image.BILINEAR)
        for lay, dy in top:
            fr.alpha_composite(lay.crop((0, 0, W, H - dy)) if dy > 0 else lay, (0, dy) if dy > 0 else (0, 0))
        fr = fr.convert("RGB")
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    if p.returncode: raise RuntimeError("ffmpeg не собрал сцену " + out)

if __name__ == "__main__":  # быстрый предпросмотр: python3 make_info.py scene.json out.png
    import json, sys
    if len(sys.argv) > 3 and sys.argv[3] == "wide": set_size(1920, 1080)
    render(json.load(open(sys.argv[1], encoding="utf-8")), None, 0, still_path=sys.argv[2])

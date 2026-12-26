"""Обложка Shorts 1080x1920: python3 make_cover.py кадр.png out.png "СТРОКА1" "СТРОКА2" "ПЛАШКА" """
import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
from make_pro import W, H, FT, FC, YEL, BLK, WHT, RED2, logo
src, out, l1, l2, badge = sys.argv[1:6]
label = sys.argv[6] if len(sys.argv) > 6 else "РЕКОНСТРУКЦИЯ (ИИ)"
im = Image.open(src).convert("RGB").resize((W, H))
im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.25)).enhance(1.12).convert("RGBA")
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
for y in range(620): d.line([(0, y), (W, y)], fill=(0, 0, 0, int(200 * (1 - y / 620))))
for y in range(1300, H): d.line([(0, y), (W, y)], fill=(0, 0, 0, int(210 * (y - 1300) / (H - 1300))))
im.alpha_composite(sh); d = ImageDraw.Draw(im)
def fit(text, size, maxw):
    while ImageFont.truetype(FT, size).getlength(text) > maxw: size -= 4
    return ImageFont.truetype(FT, size)
f1 = fit(l1, 120, W - 100); d.text((W // 2, 150), l1, font=f1, fill=WHT, anchor="mt", stroke_width=10, stroke_fill=BLK)
f2 = fit(l2, 150, W - 80); d.text((W // 2, 300), l2, font=f2, fill=YEL, anchor="mt", stroke_width=12, stroke_fill=BLK)
fb = fit(badge, 120, W - 200); tw = fb.getlength(badge)
d.rounded_rectangle([W//2 - tw/2 - 50, 1420, W//2 + tw/2 + 50, 1580], 30, fill=RED2, outline=WHT, width=6)
d.text((W // 2, 1500), badge, font=fb, fill=WHT, anchor="mm", stroke_width=4, stroke_fill=BLK)
im.alpha_composite(logo(170), (W // 2 - 85, 1650))
fl = ImageFont.truetype(FC, 30); t = label; tw = d.textlength(t, font=fl)
if label: d.rounded_rectangle([W - tw - 70, 40, W - 30, 92], 26, fill=(0, 0, 0, 170))
if label: d.text((W - 50 - tw / 2, 66), t, font=fl, fill=(230, 230, 230), anchor="mm")
im.convert("RGB").save(out, quality=95); print(out)

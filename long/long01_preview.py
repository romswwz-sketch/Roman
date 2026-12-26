import sys; import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, ".")
import make_info; make_info.set_size(1920, 1080)
from scenes import SC
from PIL import Image
names = sys.argv[1:] or list(SC)
ims = []
for n in names:
    p = f"prev/{n}.png"; make_info.render(SC[n], None, 0, still_path=p); ims.append(Image.open(p).resize((480, 270)))
cols = 4; rows = (len(ims) + cols - 1) // cols; sheet = Image.new("RGB", (cols * 480, rows * 270), "white")
for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * 480, (i // cols) * 270))
sheet.save("prev/sheet.jpg"); print(names)

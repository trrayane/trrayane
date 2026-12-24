"""Image ASCII animée : l'image apparaît ligne par ligne, une écharpe rouge flotte au vent.

GitHub affiche les SVG via <img> : pas de JavaScript, mais les animations SMIL marchent.
Usage : python scripts/make_hero.py chemin/vers/image.jpg   ->   hero.svg
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageStat

random.seed(3)
COLS, CW, CH, PAD = 150, 5.6, 9.4, 12
BG = "#0d1117"
RAMP = " .:-=+*#%@"
RED = ["#7a1d22", "#b4232c", "#e5484d", "#ff7b80"]

img = Image.open(sys.argv[1]).convert("L")
# la bulle « FREE-DOM. » de la case est effacée : on la remplit avec la teinte du ciel autour, puis on fond les bords
BUBBLE = (36, 16, 172, 242)  # x0, y0, x1, y1 dans l'image source
ring = Image.new("L", img.size, 0)
ImageDraw.Draw(ring).ellipse((BUBBLE[0] - 25, BUBBLE[1] - 25, BUBBLE[2] + 25, BUBBLE[3] + 25), fill=255)
ImageDraw.Draw(ring).ellipse(BUBBLE, fill=0)
sky = int(ImageStat.Stat(img, ring).median[0])
mask = Image.new("L", img.size, 0)
ImageDraw.Draw(mask).ellipse(BUBBLE, fill=255)
ImageDraw.Draw(mask).polygon([(160, 140), (185, 165), (160, 175)], fill=255)  # la pointe
img.paste(Image.new("L", img.size, sky), mask=mask.filter(ImageFilter.GaussianBlur(6)))
img = ImageOps.autocontrast(img, cutoff=1).filter(ImageFilter.UnsharpMask(2, 160, 2))
SW, SH = img.size
ROWS = round(COLS * CW * SH / SW / CH)
small = img.resize((COLS, ROWS), Image.LANCZOS)
W, H = COLS * CW + 2 * PAD, ROWS * CH + 2 * PAD
sx, sy = SW / COLS, SH / ROWS  # px de l'image source par cellule

def shade(b):
    """Gris bleuté, du sombre au clair."""
    lo, hi = (0x2b, 0x33, 0x42), (0xe6, 0xed, 0xf3)
    return "#%02x%02x%02x" % tuple(int(l + (h - l) * b) for l, h in zip(lo, hi))


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text_row(cells, y, extra=""):
    """cells : liste (colonne, caractère, couleur). Chaque caractère a sa position x exacte."""
    segs = []
    for c, ch, col in cells:
        if segs and segs[-1][0] == col and segs[-1][1][-1] == c - 1:
            segs[-1][1].append(c); segs[-1][2] += ch
        else:
            segs.append([col, [c], ch])
    body = "".join(f'<tspan fill="{col}" x="{" ".join(f"{PAD + c * CW:.1f}" for c in cs)}">{esc(t)}</tspan>' for col, cs, t in segs)
    return f'<text y="{y:.1f}"{extra}>{body}</text>'


parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.0f} {H:.0f}" '
         f'font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="9.3">',
         f'<rect width="100%" height="100%" rx="14" fill="{BG}"/>']

# --- l'image : les lignes apparaissent de haut en bas ---
for r in range(ROWS):
    cells = []
    for c in range(COLS):
        b = 1 - small.getpixel((c, r)) / 255  # l'encre noire du manga devient lumineuse
        if b < 0.16:
            continue
        cells.append((c, RAMP[min(len(RAMP) - 1, int(b * len(RAMP)))], shade(b)))
    if cells:
        y = PAD + r * CH + CH * .8
        parts.append(text_row(cells, y, f' opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{.2 + r * .04:.2f}s" dur=".35s" fill="freeze"/'))

t0 = .2 + ROWS * .04  # fin de l'apparition de l'image

# --- écharpe rouge qui flotte au vent : 8 images qui se succèdent ---
NX, NY = 598 / sx, 262 / sy      # point d'attache au cou (en cellules)
LEN, FRAMES, DUR = 40, 8, 1.6     # longueur en colonnes
t_on = t0 + .2
for f in range(FRAMES):
    ph = f / FRAMES
    pts = []
    for i in range(160):
        t = i / 159
        amp = 1 + 6 * t
        pts.append((NX + t * LEN, NY - t * 9 + amp * math.sin(2 * math.pi * (1.3 * t - ph)), 2.4 - 1.4 * t, t))
    grid = {}
    for x, y, w, t in pts:
        for c in range(int(x - 3), int(x + 4)):
            for r in range(int(y - w - 1), int(y + w + 2)):
                if 0 <= c < COLS and 0 <= r < ROWS and abs(r + .5 - y) < w and abs(c + .5 - x) < 1:
                    fold = math.cos(2 * math.pi * (1.3 * t - ph))  # pli du tissu : plus clair ou plus sombre
                    lvl = max(0, min(3, int(1.5 + 1.5 * fold * (0.4 + t))))
                    grid[(r, c)] = ("X%x"[(r + c) % 3], RED[lvl])
    vals = ";".join("1" if i == f else "0" for i in range(FRAMES))
    rows = {}
    for (r, c), (ch, col) in grid.items():
        rows.setdefault(r, []).append((c, ch, col))
    body = "".join(text_row(sorted(cs), PAD + r * CH + CH * .8) for r, cs in sorted(rows.items()))
    # le contour sombre masque les caractères de l'image en dessous
    parts.append(f'<g opacity="0" stroke="{BG}" stroke-width="3.5" paint-order="stroke" font-weight="700">'
                 f'<animate attributeName="opacity" values="{vals}" calcMode="discrete" dur="{DUR}s" begin="{t_on:.2f}s" repeatCount="indefinite"/>{body}</g>')

# --- traînées de vent ---
for i in range(10):
    y = random.uniform(PAD + 20, H * .55)
    x0 = random.uniform(-80, W * .4)
    dur, beg = random.uniform(5, 9), random.uniform(t0, t0 + 8)
    s = random.choice(["~ ~", "- ~ -", "~~", "-  ~"])
    parts.append(f'<text x="{x0:.0f}" y="{y:.0f}" fill="#9aa4b2" font-size="11" opacity="0">{s}'
                 f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{W * .7:.0f} -20" dur="{dur:.1f}s" begin="{beg:.1f}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="0;.8;.8;0" dur="{dur:.1f}s" begin="{beg:.1f}s" repeatCount="indefinite"/></text>')

parts.append("</svg>")
out = Path(__file__).resolve().parent.parent / "hero.svg"
out.write_text("\n".join(parts), encoding="utf-8")
print(f"{out.name} : {COLS}x{ROWS} caractères, {out.stat().st_size / 1024:.0f} Ko")

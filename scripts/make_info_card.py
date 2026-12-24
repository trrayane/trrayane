"""Carte « whoami » façon neofetch : monogramme RT + infos qui s'affichent ligne par ligne.

Usage : python scripts/make_info_card.py   ->   info-card.svg
"""
from pathlib import Path

BG, INK, SOFT, KEY = "#0d1117", "#e6edf3", "#7d8590", "#6ea8fe"
GRAD = ["#3b82f6", "#5b7cf7", "#7c6cf6", "#9b5cf0", "#b84ee6", "#e5484d"]
# monogramme RT en pixels (5 x 7 chacun)
LOGO = ["11110 11111", "10001 00100", "10001 00100", "11110 00100", "10100 00100", "10010 00100", "10001 00100"]
INFOS = [
    ("Nom", "Rayane Terki"),
    ("Études", "M1 Informatique Visuelle · USTHB"),
    ("Domaines", "Vision par ordinateur · IA · Web"),
    ("Langages", "Python · JavaScript · TypeScript · C"),
    ("Outils", "React · Vite · OpenCV · Git · Vercel"),
    ("Projets", "Focus · DevLeaderboard · Anicord · JutsuHandSigns"),
    ("Aussi", "Healy · JusticePath · SummarAI · 2048-SDL"),
]
W, LH = 860, 26
H = 64 + (len(INFOS) + 3) * LH
CW = 8.4  # largeur d'un caractère du logo


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">',
       f'<rect width="100%" height="100%" rx="14" fill="{BG}"/>']

# monogramme : des carrés qui apparaissent un par un, en dégradé bleu -> rouge
P, G = 14, 3
ly = (H - len(LOGO) * (P + G)) / 2
for i, row in enumerate(LOGO):
    for k, bit in enumerate(row):
        if bit == "1":
            out.append(f'<rect x="{30 + k * (P + G)}" y="{ly + i * (P + G):.0f}" width="{P}" height="{P}" rx="3" fill="{GRAD[min(5, i * 6 // 7)]}" opacity="0">'
                       f'<animate attributeName="opacity" from="0" to="1" begin="{0.2 + (i + k) * 0.05:.2f}s" dur="0.3s" fill="freeze"/></rect>')

X = 230
lines = [f'<tspan fill="{KEY}" font-weight="600">rayane</tspan><tspan fill="{SOFT}">@</tspan><tspan fill="{KEY}" font-weight="600">github</tspan>',
         f'<tspan fill="{SOFT}">{"─" * 34}</tspan>']
lines += [f'<tspan fill="{KEY}" font-weight="600">{esc(k)}</tspan><tspan fill="{SOFT}"> {"." * (11 - len(k))} </tspan><tspan fill="{INK}">{esc(v)}</tspan>' for k, v in INFOS]
for i, l in enumerate(lines):
    out.append(f'<text x="{X}" y="{48 + i * LH}" font-size="14" opacity="0">{l}'
               f'<animate attributeName="opacity" from="0" to="1" begin="{0.9 + i * 0.25:.2f}s" dur="0.3s" fill="freeze"/></text>')

# pastilles de couleur et curseur qui clignote
yb = 48 + len(lines) * LH - 4
for i, c in enumerate(["#e5484d", "#f5a524", "#3b82f6", "#7c6cf6", "#2fb3c4", "#e6edf3"]):
    out.append(f'<rect x="{X + i * 30}" y="{yb}" width="24" height="14" rx="3" fill="{c}" opacity="0">'
               f'<animate attributeName="opacity" from="0" to="1" begin="{0.9 + len(lines) * 0.25 + i * 0.08:.2f}s" dur="0.3s" fill="freeze"/></rect>')
out.append(f'<rect x="{X + 6 * 30 + 6}" y="{yb}" width="9" height="15" fill="{INK}">'
           f'<animate attributeName="opacity" values="1;1;0;0" dur="1.1s" repeatCount="indefinite"/></rect>')
out.append("</svg>")
(Path(__file__).resolve().parent.parent / "info-card.svg").write_text("\n".join(out), encoding="utf-8")
print("info-card.svg")

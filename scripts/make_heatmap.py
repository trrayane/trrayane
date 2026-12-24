"""Graphe de contributions animé (vraies données GitHub).

Jeton : variable GITHUB_TOKEN (fournie par la GitHub Action), sinon `gh auth token` en local.
Usage : python scripts/make_heatmap.py   ->   data/contributions.json + contrib-heatmap.svg
"""
import json
import os
import subprocess
import urllib.request
from datetime import date
from pathlib import Path

USER = os.environ.get("GH_PROFILE_USER", "trrayane")
ROOT = Path(__file__).resolve().parent.parent
QUERY = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
  totalContributions weeks{contributionDays{date contributionCount weekday}}}}}}"""

token = os.environ.get("GITHUB_TOKEN") or subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()
req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
                             {"Authorization": f"bearer {token}", "Content-Type": "application/json"})
cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
(ROOT / "data").mkdir(exist_ok=True)
(ROOT / "data" / "contributions.json").write_text(json.dumps(cal, indent=1), encoding="utf-8")

BG, INK, SOFT = "#0d1117", "#e6edf3", "#7d8590"
LEVELS = ["#161b22", "#0e2a5c", "#1d4ed8", "#3b82f6", "#93c5fd"]  # bleus, du vide au plus actif
CELL, GAP = 12, 3
X0, Y0 = 52, 70
weeks = cal["weeks"]
W = X0 + len(weeks) * (CELL + GAP) + 24
H = Y0 + 7 * (CELL + GAP) + 58
counts = sorted(d["contributionCount"] for w in weeks for d in w["contributionDays"] if d["contributionCount"])
q = [counts[int(len(counts) * f)] for f in (0.25, 0.5, 0.75)] if counts else [1, 2, 3]


def level(n):
    return 0 if n == 0 else 1 + sum(n > t for t in q)


MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">',
       f'<rect width="100%" height="100%" rx="14" fill="{BG}"/>',
       f'<text x="{X0}" y="34" fill="{INK}" font-size="15" font-weight="600">{cal["totalContributions"]} contributions '
       f'<tspan fill="{SOFT}" font-weight="400">sur les 12 derniers mois</tspan></text>']
for i, lab in ((1, "lun"), (3, "mer"), (5, "ven")):
    out.append(f'<text x="{X0 - 10}" y="{Y0 + i * (CELL + GAP) + 10}" fill="{SOFT}" font-size="10" text-anchor="end">{lab}</text>')
prev = None
for wi, w in enumerate(weeks):
    m = date.fromisoformat(w["contributionDays"][0]["date"]).month
    if m != prev and wi < len(weeks) - 2:
        out.append(f'<text x="{X0 + wi * (CELL + GAP)}" y="{Y0 - 10}" fill="{SOFT}" font-size="10">{MOIS[m - 1]}</text>')
    prev = m
    for d in w["contributionDays"]:
        x, y = X0 + wi * (CELL + GAP), Y0 + d["weekday"] * (CELL + GAP)
        n, beg = d["contributionCount"], 0.3 + wi * 0.035 + d["weekday"] * 0.01
        out.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="3" fill="{LEVELS[level(n)]}" opacity="0">'
                   f'<title>{n} contribution{"s" if n > 1 else ""} le {d["date"]}</title>'
                   f'<animate attributeName="opacity" from="0" to="1" begin="{beg:.2f}s" dur="0.3s" fill="freeze"/></rect>')
ly = Y0 + 7 * (CELL + GAP) + 22
lx = W - 24 - 5 * (CELL + GAP) - 40
out.append(f'<text x="{lx - 8}" y="{ly + 10}" fill="{SOFT}" font-size="10" text-anchor="end">Moins</text>')
for i, c in enumerate(LEVELS):
    out.append(f'<rect x="{lx + i * (CELL + GAP)}" y="{ly}" width="{CELL}" height="{CELL}" rx="3" fill="{c}"/>')
out.append(f'<text x="{lx + 5 * (CELL + GAP) + 4}" y="{ly + 10}" fill="{SOFT}" font-size="10">Plus</text>')
out.append(f'<text x="{X0}" y="{ly + 10}" fill="{SOFT}" font-size="10">mis à jour le {date.today():%d/%m/%Y}</text>')
out.append("</svg>")
(ROOT / "contrib-heatmap.svg").write_text("\n".join(out), encoding="utf-8")
print(f"contrib-heatmap.svg : {cal['totalContributions']} contributions, {len(weeks)} semaines")

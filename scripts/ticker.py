"""Draw assets/ticker.svg from contribution data (gh api graphql JSON on stdin)."""
import base64, json, pathlib, sys

assets = pathlib.Path(sys.argv[1]).parent
face = base64.b64encode((assets / "avatar.jpg").read_bytes()).decode()
lang = json.loads((assets / "languages.json").read_text())

cal = json.load(sys.stdin)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
days = [d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]]
roll = [sum(days[max(0, i - 29):i + 1]) for i in range(len(days))]  # price: 30-day total
N = 26
weeks = []
for k in range(N, 0, -1):
    end = len(days) - 7 * (k - 1)
    p = roll[end - 7:end]
    weeks.append((roll[end - 8], max(p + [roll[end - 8]]), min(p + [roll[end - 8]]), p[-1], sum(days[end - 7:end])))

price, before = roll[-1], roll[-29]
chg = (price - before) / before * 100 if before else 0
up, down = "#3fb950", "#f85149"
hi, lo = max(w[1] for w in weeks), min(w[2] for w in weeks)
y = lambda v: 300 - (v - lo) / ((hi - lo) or 1) * 190
vmax = max(w[4] for w in weeks) or 1

o = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="610" viewBox="0 0 900 610" font-family="Consolas, Menlo, monospace" role="img" aria-label="MAULIK ticker: contributions in the last 30 days">',
     '<rect width="900" height="610" rx="14" fill="#0d1117" stroke="#30363d"/>',
     '<style>.c{animation:in .5s ease-out both}.b{transform-origin:left;transform-box:fill-box;animation:grow 1.2s ease-out both}@keyframes in{from{opacity:0;transform:translateY(14px)}}@keyframes grow{from{transform:scaleX(0)}}</style>',
     '<clipPath id="a"><circle cx="54" cy="52" r="26"/></clipPath>',
     f'<image x="28" y="26" width="52" height="52" clip-path="url(#a)" href="data:image/jpeg;base64,{face}"/>',
     '<circle cx="54" cy="52" r="27" fill="none" stroke="#3fb950" stroke-width="2"/>',
     '<text x="94" y="48" font-size="30" font-weight="700" fill="#f0f6fc">$MAULIK</text>',
     '<text x="94" y="72" font-size="13" fill="#8b949e">Maulik Panchal · signals in, software out</text>',
     f'<text x="870" y="48" text-anchor="end" font-size="30" font-weight="700" fill="#f0f6fc">{price}</text>',
     f'<text x="870" y="72" text-anchor="end" font-size="13" fill="{up if chg >= 0 else down}">{"▲" if chg >= 0 else "▼"} {abs(chg):.1f}% in 4 weeks</text>']
for g in (110, 173, 237, 300):
    o.append(f'<path d="M30 {g}H870" stroke="#21262d"/>')
for i, (op, h, l, c, vol) in enumerate(weeks):
    x = 46 + i * 32.3
    col = up if c >= op else down
    bh = vol / vmax * 44
    o.append(f'<g class="c" style="animation-delay:{i * 0.06:.2f}s">'
             f'<path d="M{x:.1f} {y(h):.1f}V{y(l):.1f}" stroke="{col}" stroke-width="2"/>'
             f'<rect x="{x - 8:.1f}" y="{y(max(op, c)):.1f}" width="16" height="{max(abs(y(op) - y(c)), 2):.1f}" fill="{col}"/>'
             f'<rect x="{x - 10:.1f}" y="{362 - bh:.1f}" width="20" height="{bh:.1f}" fill="#30363d"/></g>')
o.append('<text x="30" y="382" font-size="11" fill="#6e7681">price: contributions in the last 30 days · bars: contributions per week · 26 weeks</text>')
tape = "".join(f'<tspan fill="#58a6ff">{n}</tspan><tspan fill="{up}"> ▲ </tspan><tspan fill="#8b949e">{t}     </tspan>' for n, t in
               [("DUOWALL", "on Play"), ("KIRO-AI", "voice"), ("SCANFLOW", "POS"), ("AUDIOCAST", "audio"), ("STOCKMIRROR", "MMM"), ("EPICFREE", "MMM")])
o.append('<path d="M0 440H900" stroke="#30363d"/>'
         f'<text x="30" y="468" font-size="13" fill="{up}">▲ WHAT I WRITE</text>'
         f'<text x="870" y="468" text-anchor="end" font-size="11" fill="#6e7681">average share across {lang["repos"]} of my repos</text>')
colors = {"JavaScript": "#f1e05a", "Python": "#3572A5", "Kotlin": "#A97BFF", "CSS": "#663399", "TypeScript": "#3178c6", "Dart": "#00B4AB"}
for i, (name, pct) in enumerate(lang["top"]):
    ly = 494 + i * 23
    o.append(f'<text x="30" y="{ly + 8}" font-size="13" fill="#c9d1d9">{name}</text><rect x="160" y="{ly}" width="650" height="8" rx="4" fill="#21262d"/>'
             f'<rect class="b" x="160" y="{ly}" width="{650 * pct / lang["top"][0][1]:.0f}" height="8" rx="4" fill="{colors.get(name, "#8b949e")}"/>'
             f'<text x="870" y="{ly + 8}" text-anchor="end" font-size="12" fill="#8b949e">{pct}%</text>')
o.append('<path d="M0 396H900" stroke="#30363d"/><svg x="1" y="397" width="898" height="42"><text y="26" font-size="14" xml:space="preserve">'
         f'{tape}{tape}<animate attributeName="x" from="0" to="-900" dur="30s" repeatCount="indefinite"/></text></svg></svg>')
open(sys.argv[1], "w", encoding="utf-8").write("\n".join(o))
print(price, round(chg, 1))

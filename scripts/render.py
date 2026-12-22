"""Render the profile README images.

assets/hero.svg      poster with name, a panel cycling through roles, and a moving ticker
assets/almanac.svg   live GitHub activity (redrawn daily by .github/workflows/refresh.yml)
assets/work-NN.svg   one card per project
assets/footer.svg    closing quote

Standard library only. Fonts (SIL OFL) live in assets/ and are embedded,
because GitHub shows SVGs as images and an image cannot load outside files.
"""
import base64
import datetime as dt
import html
import json
import os
import re
import urllib.request
from pathlib import Path

USER = os.environ.get("PROFILE_USER", "moazzam71005")
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

LIGHT, DARK, BLUE = "#e8eaed", "#15171b", "#2457ff"
RULE, GREY, GREY_ON_DARK = "#b9bec6", "#565c66", "#9aa1ac"
BLUE_ON_DARK = "#7c9bff"


def b64(path):
    return base64.b64encode((OUT / path).read_bytes()).decode()


def fonts(*names):
    faces = {
        "display": ("AR", "normal", "display.woff"),
        "display-mid": ("AM", "normal", "display-mid.woff"),
        "mono": ("JB", "normal", "mono.woff"),
        "sans": ("IN", "normal", "sans.woff"),
        "sans-semibold": ("INB", "normal", "sans-semibold.woff"),
    }
    css = []
    for n in names:
        fam, style, file = faces[n]
        css.append(f"@font-face{{font-family:{fam};font-style:{style};src:url(data:font/woff;base64,{b64('fonts/' + file)}) format('woff')}}")
    css.append(".s{font-family:AR,'Arial Black',Arial,sans-serif;font-weight:400}.sm{font-family:AM,Arial,sans-serif}.m{font-family:JB,ui-monospace,Consolas,monospace}"
               ".t{font-family:IN,-apple-system,'Segoe UI',sans-serif}.tb{font-family:INB,IN,-apple-system,'Segoe UI',sans-serif}")
    return "".join(css)


def paper(w, h, color=LIGHT, rx=10):
    edge = "#2c3037" if color == DARK else color
    return f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx}" fill="{color}" stroke="{edge}" stroke-width="1.5"/>'


def esc(s):
    return html.escape(s, quote=False)


# ------------------------------------------------------------------ data


def get(url, raw=False):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-readme-renderer"})
    token = os.environ.get("GITHUB_TOKEN")
    if token and "api.github.com" in url:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    return data if raw else data.decode("utf8")


def contributions():
    """Daily public contribution counts for the last year, from the profile calendar."""
    page = get(f"https://github.com/users/{USER}/contributions")
    ids = {cid: d for d, cid in re.findall(r'data-date="(\d{4}-\d\d-\d\d)" id="([^"]+)"', page)}
    days = {}
    for cid, text in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', page):
        if cid in ids:
            m = re.match(r"(\d+) contribution", text)
            days[ids[cid]] = int(m.group(1)) if m else 0
    return dict(sorted(days.items()))


def stats(days):
    dates = [dt.date.fromisoformat(d) for d in days]
    counts = list(days.values())
    i = len(counts) - 1
    if counts[i] == 0:  # today is not over yet
        i -= 1
    current = 0
    while i >= 0 and counts[i] > 0:
        current, i = current + 1, i - 1
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    return {"today": dates[-1], "year": sum(counts), "week": sum(counts[-7:]), "current": current,
            "longest": longest, "active": sum(1 for c in counts if c), "n": len(counts)}


def user_info():
    try:
        return json.loads(get(f"https://api.github.com/users/{USER}"))
    except Exception:
        return {}


# ------------------------------------------------------------------ hero


ROLES = [("Software", "Engineer"), ("AI", "Researcher"), ("Agent", "Builder"), ("Published", "Author")]
ROLE_SECONDS = 3


def role_art():
    """One moving line drawing per role, in a 354 x 230 area."""
    w = 'fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"'
    code = (f'<path class="lt" d="M112,78 L62,128 L112,178" {w}/><path class="gt" d="M242,78 L292,128 L242,178" {w}/>'
            f'<path d="M198,66 L156,190" {w}/>')
    cols = [(70, (78, 128, 178)), (177, (58, 105, 151, 198)), (284, (100, 156))]
    edges = [(x1, y1, x2, y2) for (x1, a), (x2, b) in zip(cols, cols[1:]) for y1 in a for y2 in b]
    net = "".join(f'<path d="M{x1},{y1} L{x2},{y2}" stroke="#fff" stroke-width="2" opacity=".4"/>' for x1, y1, x2, y2 in edges)
    net += "".join(f'<path class="flow" pathLength="100" style="animation-delay:{(k * 7 % 12) * -.13:.2f}s" d="M{x1},{y1} L{x2},{y2}" stroke="#fff" stroke-width="5" stroke-linecap="round"/>'
                   for k, (x1, y1, x2, y2) in enumerate(edges) if k % 2 == 0)
    net += "".join(f'<circle cx="{x}" cy="{y}" r="13" fill="{DARK}" stroke="#fff" stroke-width="5"/>' for x, ys in cols for y in ys)
    tools = "".join(f'<g transform="rotate({k * 120} 177 128)"><path d="M177,98 V66" stroke="#fff" stroke-width="5"/><rect x="162" y="36" width="30" height="30" rx="6" fill="#fff"/></g>' for k in range(3))
    agent = (f'<circle cx="177" cy="128" r="77" fill="none" stroke="#fff" stroke-width="3" stroke-dasharray="4 12" stroke-linecap="round" opacity=".7"/>'
             f'<g class="orbit">{tools}</g><circle cx="177" cy="128" r="32" fill="{DARK}" stroke="#fff" stroke-width="7"/><circle class="beat" cx="177" cy="128" r="10" fill="#fff"/>')
    rows = "".join(f'<path class="write" pathLength="100" style="animation-delay:{k * .3:.1f}s" d="M140,{98 + k * 24} H{x}" {w}/>' for k, x in enumerate((214, 200, 214, 176)))
    page = f'<path d="M116,48 H204 L238,82 V204 H116 Z" {w}/><path d="M204,48 V82 H238" {w}/>{rows}'
    return [code, net, agent, page]


def hero():
    W, H = 1200, 540
    px, py, pw, ph = 790, 80, 354, 376
    n, cycle = len(ROLES), len(ROLES) * ROLE_SECONDS
    seg = (pw - 56 - 8 * (n - 1)) / n
    panel = "".join(
        f'<rect x="{28 + k * (seg + 8):.1f}" y="24" width="{seg:.1f}" height="5" fill="#fff" opacity=".3"/>'
        f'<rect class="bar" style="animation-delay:{k * ROLE_SECONDS}s" x="{28 + k * (seg + 8):.1f}" y="24" width="{seg:.1f}" height="5" fill="#fff"/>'
        f'<g class="role{" first" if k == 0 else ""}" style="animation-delay:{k * ROLE_SECONDS}s"><g transform="translate(0 20)">{art}</g>'
        f'<text class="s" x="26" y="302" font-size="44" fill="#fff">{a}</text><text class="s" x="26" y="346" font-size="44" fill="#fff">{b}</text></g>'
        for k, ((a, b), art) in enumerate(zip(ROLES, role_art())))
    on = 100 / n
    ticker = "DEEP LEARNING / AGENTIC AI / COMPUTER VISION / EXPLAINABLE MODELS / IEEE FIT 2026 / NUST ’27 / "
    tw = len(ticker) * 15 * 0.6
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">Muhammad Moazzam Imran</title>
<desc id="d">Software engineer, AI researcher, agent builder, published author. I design deep learning and agentic AI systems that can explain themselves. Software Engineering at NUST, TUKL Deep Learning Lab. Paper accepted at IEEE FIT 2026.</desc>
<style>{fonts("display", "mono", "sans")}
@keyframes tick{{to{{transform:translateX(-{tw:.1f}px)}}}}.tick{{animation:tick 38s linear infinite}}
@keyframes up{{from{{transform:translateY(100%)}}to{{transform:none}}}}.u{{transform-box:fill-box;animation:up .8s cubic-bezier(.2,.8,.2,1) both}}.u2{{animation-delay:.12s}}
@keyframes grow{{from{{transform:scaleY(0)}}to{{transform:none}}}}.sl{{transform-box:fill-box;transform-origin:bottom;animation:grow .8s cubic-bezier(.2,.8,.2,1) both}}
@keyframes role{{0%{{opacity:0;transform:translateY(16px)}}{on*.12:.2f}%,{on*.9:.2f}%{{opacity:1;transform:none}}{on:.2f}%,100%{{opacity:0;transform:translateY(-12px)}}}}.role{{animation:role {cycle}s ease-out infinite both}}
@keyframes bar{{0%{{transform:scaleX(0)}}{on:.2f}%,99.9%{{transform:none}}100%{{transform:scaleX(0)}}}}.bar{{transform-box:fill-box;transform-origin:left;animation:bar {cycle}s linear infinite both}}
@keyframes lt{{50%{{transform:translateX(-12px)}}}}.lt{{animation:lt 1.5s ease-in-out infinite}}@keyframes gt{{50%{{transform:translateX(12px)}}}}.gt{{animation:gt 1.5s ease-in-out infinite}}
@keyframes flow{{from{{stroke-dashoffset:20}}to{{stroke-dashoffset:-120}}}}.flow{{stroke-dasharray:16 200;animation:flow 1.5s linear infinite}}
@keyframes orbit{{to{{transform:rotate(360deg)}}}}.orbit{{transform-origin:177px 128px;animation:orbit 9s linear infinite}}
@keyframes beat{{50%{{transform:scale(1.5)}}}}.beat{{transform-origin:177px 128px;animation:beat 1.5s ease-in-out infinite}}
@keyframes write{{0%{{stroke-dashoffset:101;opacity:0}}1%{{opacity:1}}22%,85%{{stroke-dashoffset:0;opacity:1}}100%{{stroke-dashoffset:0;opacity:0}}}}.write{{stroke-dasharray:101;animation:write 3s linear infinite both}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.role{{opacity:0}}.first{{opacity:1}}.flow{{opacity:0}}}}
</style>
<defs>
<clipPath id="card"><rect width="{W}" height="{H}" rx="10"/></clipPath>
<clipPath id="l1"><rect x="40" y="96" width="740" height="138"/></clipPath>
<clipPath id="l2"><rect x="40" y="234" width="740" height="130"/></clipPath>
</defs>
<g clip-path="url(#card)">
{paper(W, H, DARK)}
<text class="m" x="56" y="46" font-size="14" fill="{GREY_ON_DARK}">Muhammad Moazzam Imran</text>
<text class="m" x="{W-56}" y="46" font-size="14" fill="{GREY_ON_DARK}" text-anchor="end">Islamabad, Pakistan</text>
<g clip-path="url(#l1)"><text class="s u" x="50" y="220" font-size="109" fill="{LIGHT}">MOAZZAM</text></g>
<g clip-path="url(#l2)"><text class="s u u2" x="50" y="344" font-size="109" fill="{LIGHT}">IMRAN</text></g>
<text class="t" x="56" y="412" font-size="22" fill="{LIGHT}">I design deep learning and agentic AI systems</text>
<text class="t" x="56" y="442" font-size="22" fill="{LIGHT}">that can explain themselves.</text>
<rect class="sl" x="{px}" y="{py}" width="{pw}" height="{ph}" rx="8" fill="{BLUE}"/>
<g transform="translate({px} {py})">{panel}</g>
<rect x="0" y="{H-52}" width="{W}" height="52" fill="{BLUE}"/>
<g class="tick"><text class="m" x="24" y="{H-20}" font-size="15" fill="#fff" xml:space="preserve">{esc(ticker * 4)}</text></g>
</g>
</svg>'''


# ------------------------------------------------------------------ almanac


def smooth(points):
    """Catmull-Rom through the points, as an SVG cubic path."""
    d = f"M{points[0][0]:.1f},{points[0][1]:.1f}"
    for i in range(len(points) - 1):
        p0 = points[max(i - 1, 0)]
        p1, p2 = points[i], points[i + 1]
        p3 = points[min(i + 2, len(points) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d


def almanac(days, s, info):
    W, H = 1200, 650
    counts = list(days.values())
    # weekly sums for the last 26 weeks, drawn as one ribbon
    weeks = [sum(counts[max(0, len(counts) - 7 * (k + 1)):len(counts) - 7 * k]) for k in range(26)][::-1]
    x0, x1, base, height = 560, 1110, 250, 150
    top = max(weeks) or 1
    pts = [(x0 + (x1 - x0) * k / (len(weeks) - 1), base - height * w / top) for k, w in enumerate(weeks)]
    line = smooth(pts)
    area = line + f" L{x1},{base} L{x0},{base} Z"
    ex, ey = pts[-1]

    first = dt.date.fromisoformat(next(iter(days)))
    cols = {}
    for d, c in days.items():
        day = dt.date.fromisoformat(d)
        idx = (day - first).days + (first.weekday() + 1) % 7
        wk, wd = divmod(idx, 7)
        cols.setdefault(wk, []).append((wd, c, day))
    gx, gy, step = 72, 488, 20.4
    dots, months, last = [], [], None
    for wk in sorted(cols):
        g = []
        for wd, c, day in cols[wk]:
            r = 2 if c == 0 else 3.6 if c <= 2 else 5.2 if c <= 5 else 6.6 if c <= 9 else 8
            fill = RULE if c == 0 else BLUE
            g.append(f'<rect x="{gx + wk*step - r:.1f}" y="{gy + wd*step*0.8 - r:.1f}" width="{2*r}" height="{2*r}" fill="{fill}"/>')
            if wd == 0 and day.day <= 7 and day.month != last:
                months.append(f'<text class="m" x="{gx + wk*step - 4:.1f}" y="{gy - 20}" font-size="11" fill="{GREY}">{day:%b}</text>')
                last = day.month
        dots.append(f'<g class="w" style="animation-delay:{wk*0.07:.2f}s">{"".join(g)}</g>')

    def stat(x, label, value, unit=""):
        return (f'<text class="m" x="{x}" y="0" font-size="14" fill="{GREY}">{label}</text>'
                f'<text class="s" x="{x - 2}" y="58" font-size="50" fill="{DARK}">{value}<tspan class="sm" font-size="20" fill="{GREY}">{unit}</tspan></text>')

    repos = info.get("public_repos", "—")
    upd = s["today"].strftime("%d.%m.%Y")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">The year in commits</title>
<desc id="d">{s["year"]} contributions in the last twelve months, {s["week"]} this week, current streak {s["current"]} days, longest {s["longest"]} days, {s["active"]} active days. Updated {upd}.</desc>
<style>{fonts("display", "display-mid", "mono")}
.ln{{stroke-dasharray:2400;stroke-dashoffset:2400;animation:draw 3.2s cubic-bezier(.3,.6,.2,1) forwards}}@keyframes draw{{to{{stroke-dashoffset:0}}}}
.ar{{opacity:0;animation:fade 1.2s 1.8s forwards}}@keyframes fade{{to{{opacity:1}}}}
@keyframes ping{{0%{{r:7;opacity:.7}}100%{{r:26;opacity:0}}}}.ping{{animation:ping 1.8s ease-out infinite}}
@keyframes breathe{{0%,100%{{opacity:.6}}50%{{opacity:1}}}}.w{{animation:breathe 4.2s ease-in-out infinite}}
@media (prefers-reduced-motion:reduce){{.ln{{animation:none;stroke-dashoffset:0}}.ar{{animation:none;opacity:1}}.ping,.w{{animation:none}}}}
</style>
<defs>
<linearGradient id="fill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BLUE}" stop-opacity=".28"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></linearGradient></defs>
{paper(W, H)}
<text class="m" x="56" y="44" font-size="13" fill="{GREY}">The year in commits, live</text>
<text class="m" x="{W-56}" y="44" font-size="13" fill="{GREY}" text-anchor="end">Updated {upd}, redrawn daily</text>
<line x1="56" y1="60" x2="{W-56}" y2="60" stroke="{DARK}" stroke-opacity=".25"/>
<text class="s" x="46" y="250" font-size="170" fill="{DARK}" letter-spacing="-6">{s["year"]}</text>
<text class="sm" x="56" y="294" font-size="21" fill="{DARK}">contributions in the last twelve months</text>
<line x1="{x0}" y1="{base}" x2="{x1}" y2="{base}" stroke="{DARK}" stroke-opacity=".25"/>
<text class="m" x="{x0}" y="{base + 22}" font-size="11" fill="{GREY}">26 weeks ago</text>
<text class="m" x="{x1}" y="{base + 22}" font-size="11" fill="{GREY}" text-anchor="end">This week</text>
<path class="ar" d="{area}" fill="url(#fill)"/>
<path class="ln" d="{line}" fill="none" stroke="{DARK}" stroke-width="4" stroke-linejoin="round"/>
<circle class="ping" cx="{ex:.1f}" cy="{ey:.1f}" r="7" fill="none" stroke="{BLUE}" stroke-width="2"/>
<circle cx="{ex:.1f}" cy="{ey:.1f}" r="6" fill="{BLUE}"/>
<text class="s" x="{ex - 14:.1f}" y="{max(ey - 18, 84):.1f}" font-size="24" fill="{BLUE}" text-anchor="end">{s["week"]} this week</text>
<line x1="56" y1="326" x2="{W-56}" y2="326" stroke="{DARK}" stroke-opacity=".25"/>
<g transform="translate(58 356)">
{stat(0, "Current streak", s["current"], " days")}
{stat(290, "Longest streak", s["longest"], " days")}
{stat(580, "Active days", s["active"], f" of {s['n']}")}
{stat(870, "Public repos", repos)}
</g>
{"".join(months)}
{"".join(dots)}
<text class="m" x="{W-56}" y="{H-22}" font-size="11" fill="{GREY}" text-anchor="end">One square per day, bigger means busier</text>
</svg>'''


# ------------------------------------------------------------------ cards

WORK = [
    ("CineScout", "Final-year project, TUKL", ["Picks the clearest frame of a heart MRI scout", "and explains the pick, sentence by sentence."], "48% exact vs 28% for a fixed guess"),
    ("Skin lesions, explained", "IEEE FIT 2026, first author", ["SAM 2 and a concept bottleneck: 7 lesion types,", "each scored on the dermatologist’s ABCD rule."], "0.980 macro AUC"),
    ("Chest X-ray reports", "Agentic LLM and RAG, TUKL", ["Gathers evidence from the image, reads the", "radiology guidelines, then writes the report."], "BERTScore F1 0.91"),
    ("Alzheimer’s, early", "Multimodal learning, TUKL", ["Fuses brain MRI with clinical notes and shows", "where the model was looking."], "96% across three stages"),
    ("DermSight", "Edge AI, hackathon", ["Skin lesion screening built to run", "on the device itself."], "Grade 1 finalist, Alibaba Cloud"),
    ("ISIC 2024", "Kaggle challenge, Murabbi Lab", ["Image and tabular ensemble for spotting", "melanoma in a heavily imbalanced set."], "40k+ dermoscopic images"),
]


def motif(i, fg, bg, accent):
    """A small looping drawing (88 x 88) that sums up project i. Returns (css, svg)."""
    line = f'fill="none" stroke="{fg}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"'
    hot = f'fill="none" stroke="{accent}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"'
    if i == 1:  # bands sweep over the heart, then the clear frame is picked
        return (
            "@keyframes a{0%{transform:translateX(-62px)}54%,100%{transform:translateX(66px)}}.a{animation:a 5s linear infinite}"
            "@keyframes b{0%,52%{opacity:0;transform:scale(1.18)}60%,94%{opacity:1;transform:none}100%{opacity:0}}"
            ".b{transform-origin:44px 44px;animation:b 5s ease-out infinite}",
            f'<clipPath id="c"><rect x="10" y="10" width="68" height="68"/></clipPath>'
            f'<g clip-path="url(#c)"><path d="M44,71 C20,54 14,43 14,33 C14,23 21,17 29,17 C36,17 41,21 44,27 C47,21 52,17 59,17 C67,17 74,23 74,33 C74,43 68,54 44,71 Z" fill="{fg}"/>'
            f'<g class="a" transform="translate(66 0)"><rect x="24" y="0" width="12" height="88" fill="{bg}"/><rect x="50" y="0" width="12" height="88" fill="{bg}"/></g></g>'
            f'<path class="b" d="M4,20 V4 H20 M68,4 H84 V20 M84,68 V84 H68 M20,84 H4 V68" {hot}/>')
    if i == 2:  # the lesion is outlined, then its four ABCD scores fill in
        bars = "".join(f'<rect x="72" y="{12 + k*18}" width="12" height="12" fill="{fg}" opacity=".2"/>'
                       f'<rect class="b" style="animation-delay:{k*.3:.1f}s" x="72" y="{12 + k*18}" width="12" height="12" fill="{accent}"/>' for k in range(4))
        blob = "M30,16 C42,9 54,18 55,31 C56,41 62,48 54,59 C46,70 31,74 20,65 C9,57 6,45 11,34 C15,25 20,21 30,16 Z"
        return (
            "@keyframes a{0%{stroke-dashoffset:100}40%,92%{stroke-dashoffset:0;opacity:1}100%{stroke-dashoffset:0;opacity:0}}"
            ".a{stroke-dasharray:100;animation:a 5s ease-in-out infinite}"
            "@keyframes b{0%,40%{opacity:0}46%,74%{opacity:1}82%,100%{opacity:0}}.b{animation:b 5s infinite both}",
            f'<path d="{blob}" fill="{fg}" opacity=".3" transform="translate(5 6) scale(.86)"/>'
            f'<path class="a" pathLength="100" d="{blob}" {hot}/>{bars}')
    if i == 3:  # a scan line reads the ribs, then the report is written
        ribs = "".join(f'<path d="M22,{y} C10,{y-5} 3,{y+2} 4,{y+11} M22,{y} C34,{y-5} 41,{y+2} 40,{y+11}" {line}/>' for y in (22, 37, 52))
        rows = "".join(f'<path class="b" pathLength="100" style="animation-delay:{k*.45:.2f}s" d="M54,{18 + k*17} H{x}" {hot}/>' for k, x in enumerate((84, 78, 84, 68)))
        return (
            "@keyframes a{0%{transform:translateY(0);opacity:1}30%{transform:translateY(68px);opacity:1}36%,100%{transform:translateY(68px);opacity:0}}.a{animation:a 5.5s ease-in-out infinite}"
            "@keyframes b{0%,26%{stroke-dashoffset:101;opacity:0}27%{opacity:1}36%,72%{stroke-dashoffset:0;opacity:1}80%,100%{stroke-dashoffset:0;opacity:0}}"
            ".b{stroke-dasharray:101;animation:b 5.5s linear infinite both}",
            f'<path d="M22,10 V74" {line}/>{ribs}<path class="a" d="M2,10 H42" {hot}/>{rows}')
    if i == 4:  # scan and notes flow together, and the region that mattered lights up
        brain = "M22,62 C10,62 4,52 9,43 C3,33 10,22 21,22 C25,10 42,7 49,15 C61,10 74,18 74,30 C84,35 85,50 75,55 C73,64 62,67 55,62 C52,68 50,74 51,81 H42 C42,73 40,67 36,63 C31,66 26,65 22,62 Z"
        return (
            "@keyframes a{0%,100%{transform:scale(.35);opacity:.25}50%{transform:scale(1);opacity:1}}"
            ".a{transform-box:fill-box;transform-origin:center;animation:a 3.2s ease-in-out infinite}"
            "@keyframes b{0%{transform:scale(.6);opacity:.9}100%{transform:scale(2);opacity:0}}"
            ".b{transform-box:fill-box;transform-origin:center;animation:b 3.2s ease-out infinite}",
            f'<path d="{brain}" {line}/><path d="M21,22 C22,30 28,33 34,31 M49,15 C45,21 46,27 51,30 M9,43 C16,41 21,44 22,50 M74,30 C68,31 65,35 66,40" {line}/>'
            f'<circle class="b" cx="46" cy="46" r="10" fill="none" stroke="{accent}" stroke-width="3"/><circle class="a" cx="46" cy="46" r="10" fill="{accent}"/>')
    if i == 5:  # a phone checks a spot on its own
        return (
            "@keyframes a{0%{transform:translateY(0);opacity:1}45%{transform:translateY(46px);opacity:1}50%,100%{transform:translateY(46px);opacity:0}}.a{animation:a 4.5s ease-in-out infinite}"
            "@keyframes spot{0%,48%{opacity:1}54%,94%{opacity:0}100%{opacity:1}}.spot{animation:spot 4.5s infinite}"
            "@keyframes b{0%,52%{stroke-dashoffset:101;opacity:0}53%{opacity:1}66%,92%{stroke-dashoffset:0;opacity:1}100%{stroke-dashoffset:0;opacity:0}}"
            ".b{stroke-dasharray:101;animation:b 4.5s ease-out infinite}",
            f'<rect x="20" y="3" width="48" height="82" rx="8" {line}/><path d="M39,76 H49" {line}/>'
            f'<path class="spot" d="M41,30 C49,26 56,34 53,42 C51,50 40,52 36,45 C32,39 34,33 41,30 Z" fill="{fg}" opacity="0"/>'
            f'<path class="a" d="M26,14 H62" {hot}/><path class="b" pathLength="100" d="M32,40 L41,49 L57,30" {hot} style="stroke-width:6"/>')
    # 6: one malignant case found among many
    dots = "".join(f'<circle cx="{9 + c*14}" cy="{9 + r*14}" r="3.6" fill="{fg}" opacity=".38"/>' for r in range(6) for c in range(6) if (r, c) != (2, 4))
    return (
        "@keyframes a{0%{transform:translate(-42px,-14px)}18%{transform:translate(-14px,28px)}36%{transform:translate(14px,-28px)}54%,100%{transform:none}}"
        ".a{animation:a 5s cubic-bezier(.6,0,.3,1) infinite}"
        "@keyframes b{0%,52%{opacity:.25;transform:scale(.6)}60%,95%{opacity:1;transform:none}100%{opacity:.25;transform:scale(.6)}}"
        ".b{transform-origin:65px 37px;animation:b 5s infinite}",
        f'{dots}<circle class="b" cx="65" cy="37" r="6" fill="{accent}"/><circle class="a" cx="65" cy="37" r="14" fill="none" stroke="{accent}" stroke-width="3.5"/>')


def card(i, title, kicker, lines, stat, dark, linked):
    W, H = 600, 350
    bg, fg, sub, accent = (DARK, LIGHT, GREY_ON_DARK, BLUE_ON_DARK) if dark else (LIGHT, DARK, GREY, BLUE)
    arrow = f'<path class="ar" d="M{W-62},322 L{W-42},302 M{W-58},302 H{W-42} V318" fill="none" stroke="{accent}" stroke-width="4"/>' if linked else ""
    body = "".join(f'<text class="t" x="40" y="{212 + k*28}" font-size="19" fill="{fg}" opacity=".88">{esc(l)}</text>' for k, l in enumerate(lines))
    css, art = motif(i, fg, bg, accent)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)}: {esc(' '.join(lines))} {esc(stat)}">
<style>{fonts("display", "display-mid", "mono", "sans")}
@keyframes nudge{{0%,80%,100%{{transform:none}}88%{{transform:translate(3px,-3px)}}}}.ar{{animation:nudge 5s {i*0.6:.1f}s infinite}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
{paper(W, H, bg)}
<text class="m" x="40" y="52" font-size="14" fill="{sub}">{esc(kicker)}</text>
<g transform="translate({W - 40 - 88} 26)">{art}</g>
<text class="s" x="36" y="158" font-size="40" fill="{fg}" letter-spacing="-.5">{esc(title)}</text>
{body}
<line x1="40" y1="282" x2="{W-40}" y2="282" stroke="{fg}" stroke-opacity=".2"/>
<text class="sm" x="40" y="319" font-size="22" fill="{accent}">{esc(stat)}</text>
{arrow}
</svg>'''


def footer():
    W, H = 1200, 300
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="With intelligence comes responsibility, artificial or not. Open to research internships and graduate positions.">
<style>{fonts("display", "mono")}
@keyframes blink{{0%,55%{{opacity:1}}56%,100%{{opacity:0}}}}.cur{{animation:blink 1.1s steps(1) infinite}}
@media (prefers-reduced-motion:reduce){{.cur{{animation:none}}}}</style>
{paper(W, H, BLUE)}
<text class="s" x="{W/2}" y="122" font-size="48" fill="#fff" text-anchor="middle">“With intelligence comes responsibility,</text>
<text class="s" x="{W/2}" y="184" font-size="48" fill="#fff" text-anchor="middle">artificial or not.”</text>
<text class="m" x="{W/2}" y="254" font-size="17" fill="#fff" text-anchor="middle">Open to research internships and graduate positions<tspan class="cur">_</tspan></text>
</svg>'''


def main():
    days = contributions()
    if len(days) < 300:
        raise SystemExit(f"calendar looks wrong: {len(days)} days parsed")
    s = stats(days)
    (OUT / "almanac.svg").write_text(almanac(days, s, user_info()), encoding="utf8")
    (OUT / "hero.svg").write_text(hero(), encoding="utf8")
    for k, item in enumerate(WORK, 1):
        dark = k in (2, 3, 6)  # checkerboard in a two-column grid
        (OUT / f"work-{k:02d}.svg").write_text(card(k, *item, dark, linked=k in (1, 2)), encoding="utf8")
    (OUT / "footer.svg").write_text(footer(), encoding="utf8")
    print(json.dumps({k: str(v) for k, v in s.items()}))


if __name__ == "__main__":
    main()

"""Render the profile README images.

assets/hero.svg      poster with name, portrait and a moving ticker
assets/almanac.svg   live GitHub activity (redrawn daily by .github/workflows/refresh.yml)
assets/work-NN.svg   one card per project
assets/footer.svg    closing quote

Standard library only. Fonts (SIL OFL) and the photo live in assets/ and are embedded,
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

PAPER, INK, CLAY = "#efe7da", "#17140f", "#c4572f"
SAND, SOFT, PAPER_DIM = "#d6c9b3", "#6f665a", "#b9ad9a"


def b64(path):
    return base64.b64encode((OUT / path).read_bytes()).decode()


def fonts(*names):
    faces = {
        "serif": ("IS", "normal", "serif.woff"),
        "serif-italic": ("IS", "italic", "serif-italic.woff"),
        "mono": ("JB", "normal", "mono.woff"),
        "sans": ("IN", "normal", "sans.woff"),
        "sans-semibold": ("INB", "normal", "sans-semibold.woff"),
    }
    css = []
    for n in names:
        fam, style, file = faces[n]
        css.append(f"@font-face{{font-family:{fam};font-style:{style};src:url(data:font/woff;base64,{b64('fonts/' + file)}) format('woff')}}")
    css.append(".s{font-family:IS,Georgia,serif}.m{font-family:JB,ui-monospace,Consolas,monospace}"
               ".t{font-family:IN,-apple-system,'Segoe UI',sans-serif}.tb{font-family:INB,IN,-apple-system,'Segoe UI',sans-serif}")
    return "".join(css)


GRAIN = ('<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" stitchTiles="stitch"/>'
         '<feColorMatrix values="0 0 0 0 0.09  0 0 0 0 0.08  0 0 0 0 0.06  0 0 0 .55 0"/></filter>')


def paper(w, h, color=PAPER, rx=18):
    return (f'<rect width="{w}" height="{h}" rx="{rx}" fill="{color}"/>'
            f'<rect width="{w}" height="{h}" rx="{rx}" filter="url(#grain)" opacity=".16"/>')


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


def hero():
    W, H = 1200, 540
    ax, aw, top, bottom = 800, 300, 92, 452
    arch = f"M{ax},{bottom} V{top + aw/2} A{aw/2},{aw/2} 0 0 1 {ax + aw},{top + aw/2} V{bottom} Z"
    ticker = "DEEP LEARNING ✦ AGENTIC AI ✦ COMPUTER VISION ✦ EXPLAINABLE MODELS ✦ IEEE FIT 2026 ✦ NUST ’27 ✦ "
    tw = len(ticker) * 15 * 0.6
    badge = "DEEP LEARNING ✦ AGENTIC AI ✦ "
    bx, by = 792, 430
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">Muhammad Moazzam Imran</title>
<desc id="d">I design deep learning and agentic AI systems that can explain themselves. Software Engineering at NUST, TUKL Deep Learning Lab. Paper accepted at IEEE FIT 2026.</desc>
<style>{fonts("serif", "serif-italic", "mono", "sans")}
@keyframes tick{{to{{transform:translateX(-{tw:.1f}px)}}}}.tick{{animation:tick 38s linear infinite}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}.spin{{transform-origin:{bx}px {by}px;animation:spin 22s linear infinite}}
@keyframes rise{{from{{opacity:0;transform:translateY(18px)}}to{{opacity:1;transform:none}}}}
.r1{{animation:rise .9s cubic-bezier(.2,.7,.2,1) both}}.r2{{animation:rise .9s .15s cubic-bezier(.2,.7,.2,1) both}}.r3{{animation:rise .9s .3s cubic-bezier(.2,.7,.2,1) both}}
@media (prefers-reduced-motion:reduce){{.tick,.spin,.r1,.r2,.r3{{animation:none}}}}
</style>
<defs>{GRAIN}
<clipPath id="arch"><path d="{arch}"/></clipPath>
<clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>
<path id="ring" d="M{bx-46},{by} a46,46 0 1 1 92,0 a46,46 0 1 1 -92,0"/>
</defs>
<g clip-path="url(#card)">
{paper(W, H)}
<text class="m" x="56" y="44" font-size="13" fill="{SOFT}" letter-spacing="1">M. MOAZZAM IMRAN — INDEX</text>
<text class="m" x="{W-56}" y="44" font-size="13" fill="{SOFT}" letter-spacing="1" text-anchor="end">ISLAMABAD · 33.68° N 73.04° E</text>
<line x1="56" y1="60" x2="{W-56}" y2="60" stroke="{INK}" stroke-opacity=".25"/>
<g class="r1"><text class="m" x="60" y="118" font-size="14" fill="{CLAY}" letter-spacing="2">MUHAMMAD</text>
<text class="s" x="50" y="252" font-size="172" font-style="italic" fill="{INK}" letter-spacing="-3">Moazzam</text></g>
<text class="s r2" x="50" y="384" font-size="172" fill="{INK}" letter-spacing="-3">Imran<tspan fill="{CLAY}">.</tspan></text>
<g class="r3"><text class="t" x="58" y="430" font-size="20" fill="{INK}">I design deep learning and agentic AI systems</text>
<text class="t" x="58" y="458" font-size="20" fill="{INK}">that can explain themselves.</text></g>
<circle cx="{ax + aw - 6}" cy="{top + 34}" r="78" fill="{CLAY}"/>
<path d="{arch}" fill="none" stroke="{INK}" stroke-opacity=".55" transform="translate(-16 -16)"/>
<g clip-path="url(#arch)"><rect x="{ax}" y="{top}" width="{aw}" height="{bottom-top}" fill="#c98b6e"/>
<image x="{ax}" y="{top - 10}" width="{aw}" height="{aw*1.25:.0f}" preserveAspectRatio="xMidYMid slice" href="data:image/jpeg;base64,{b64('photo.jpg')}"/></g>
<text class="m" x="{ax + aw + 26}" y="{bottom}" font-size="11" fill="{SOFT}" letter-spacing="1.5" transform="rotate(-90 {ax + aw + 26} {bottom})">FIG. 1 — THE AUTHOR, 2026</text>
<circle cx="{bx}" cy="{by}" r="60" fill="{PAPER}" stroke="{INK}"/>
<g class="spin"><text class="m" font-size="11.2" fill="{INK}" letter-spacing="1.2"><textPath href="#ring">{badge}</textPath></text></g>
<text class="s" x="{bx}" y="{by + 13}" font-size="38" font-style="italic" fill="{CLAY}" text-anchor="middle">’27</text>
<rect x="0" y="{H-52}" width="{W}" height="52" fill="{INK}"/>
<g class="tick"><text class="m" x="24" y="{H-20}" font-size="15" fill="{PAPER}">{esc(ticker * 4)}</text></g>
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
            fill = SAND if c == 0 else CLAY
            g.append(f'<circle cx="{gx + wk*step:.1f}" cy="{gy + wd*step*0.8:.1f}" r="{r}" fill="{fill}"><title>{c} on {day:%d %b %Y}</title></circle>')
            if wd == 0 and day.day <= 7 and day.month != last:
                months.append(f'<text class="m" x="{gx + wk*step - 4:.1f}" y="{gy - 20}" font-size="11" fill="{SOFT}">{day:%b}</text>')
                last = day.month
        dots.append(f'<g class="w" style="animation-delay:{wk*0.07:.2f}s">{"".join(g)}</g>')

    def stat(x, label, value, unit=""):
        return (f'<text class="m" x="{x}" y="0" font-size="12" fill="{SOFT}" letter-spacing="1.2">{label}</text>'
                f'<text class="s" x="{x - 2}" y="58" font-size="64" fill="{INK}">{value}<tspan font-size="24" font-style="italic" fill="{SOFT}">{unit}</tspan></text>')

    repos = info.get("public_repos", "—")
    upd = s["today"].strftime("%d.%m.%Y")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">The year in commits</title>
<desc id="d">{s["year"]} contributions in the last twelve months, {s["week"]} this week, current streak {s["current"]} days, longest {s["longest"]} days, {s["active"]} active days. Updated {upd}.</desc>
<style>{fonts("serif", "serif-italic", "mono")}
.ln{{stroke-dasharray:2400;stroke-dashoffset:2400;animation:draw 3.2s cubic-bezier(.3,.6,.2,1) forwards}}@keyframes draw{{to{{stroke-dashoffset:0}}}}
.ar{{opacity:0;animation:fade 1.2s 1.8s forwards}}@keyframes fade{{to{{opacity:1}}}}
@keyframes ping{{0%{{r:7;opacity:.7}}100%{{r:26;opacity:0}}}}.ping{{animation:ping 1.8s ease-out infinite}}
@keyframes breathe{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}.w{{animation:breathe 4.2s ease-in-out infinite}}
@media (prefers-reduced-motion:reduce){{.ln{{animation:none;stroke-dashoffset:0}}.ar{{animation:none;opacity:1}}.ping,.w{{animation:none}}}}
</style>
<defs>{GRAIN}
<linearGradient id="fill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CLAY}" stop-opacity=".28"/><stop offset="1" stop-color="{CLAY}" stop-opacity="0"/></linearGradient></defs>
{paper(W, H)}
<text class="m" x="56" y="44" font-size="13" fill="{SOFT}" letter-spacing="1">THE YEAR IN COMMITS — LIVE</text>
<text class="m" x="{W-56}" y="44" font-size="13" fill="{SOFT}" letter-spacing="1" text-anchor="end">UPDATED {upd} · REDRAWN DAILY</text>
<line x1="56" y1="60" x2="{W-56}" y2="60" stroke="{INK}" stroke-opacity=".25"/>
<text class="s" x="46" y="250" font-size="200" fill="{INK}" letter-spacing="-4">{s["year"]}</text>
<text class="s" x="56" y="292" font-size="28" font-style="italic" fill="{INK}">contributions in the last twelve months</text>
<line x1="{x0}" y1="{base}" x2="{x1}" y2="{base}" stroke="{INK}" stroke-opacity=".25"/>
<text class="m" x="{x0}" y="{base + 22}" font-size="11" fill="{SOFT}">26 WEEKS AGO</text>
<text class="m" x="{x1}" y="{base + 22}" font-size="11" fill="{SOFT}" text-anchor="end">THIS WEEK</text>
<path class="ar" d="{area}" fill="url(#fill)"/>
<path class="ln" d="{line}" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>
<circle class="ping" cx="{ex:.1f}" cy="{ey:.1f}" r="7" fill="none" stroke="{CLAY}" stroke-width="2"/>
<circle cx="{ex:.1f}" cy="{ey:.1f}" r="6" fill="{CLAY}"/>
<text class="s" x="{ex - 14:.1f}" y="{max(ey - 18, 84):.1f}" font-size="30" font-style="italic" fill="{CLAY}" text-anchor="end">{s["week"]} this week</text>
<line x1="56" y1="326" x2="{W-56}" y2="326" stroke="{INK}" stroke-opacity=".25"/>
<g transform="translate(58 356)">
{stat(0, "CURRENT STREAK", s["current"], " days")}
{stat(290, "LONGEST STREAK", s["longest"], " days")}
{stat(580, "ACTIVE DAYS", s["active"], f" of {s['n']}")}
{stat(870, "PUBLIC REPOS", repos)}
</g>
{"".join(months)}
{"".join(dots)}
<text class="m" x="{W-56}" y="{H-22}" font-size="11" fill="{SOFT}" text-anchor="end">ONE DOT PER DAY · BIGGER MEANS BUSIER</text>
</svg>'''


# ------------------------------------------------------------------ cards

WORK = [
    ("CineScout", "FINAL-YEAR PROJECT · TUKL", ["Picks the clearest frame of a heart MRI scout", "and explains the pick, sentence by sentence."], "48% exact vs 28% for a fixed guess"),
    ("Skin lesions, explained", "IEEE FIT 2026 · FIRST AUTHOR", ["SAM 2 and a concept bottleneck: 7 lesion types,", "each scored on the dermatologist’s ABCD rule."], "0.980 macro AUC"),
    ("Chest X-ray reports", "AGENTIC LLM · RAG · TUKL", ["Gathers evidence from the image, reads the", "radiology guidelines, then writes the report."], "BERTScore F1 0.91"),
    ("Alzheimer’s, early", "MULTIMODAL · TUKL", ["Fuses brain MRI with clinical notes and shows", "where the model was looking."], "96% across three stages"),
    ("DermSight", "EDGE AI · HACKATHON", ["Skin lesion screening built to run", "on the device itself."], "Grade 1 finalist, Alibaba Cloud"),
    ("ISIC 2024", "KAGGLE CHALLENGE · MURABBI LAB", ["Image and tabular ensemble for spotting", "melanoma in a heavily imbalanced set."], "40k+ dermoscopic images"),
]


def card(i, title, kicker, lines, stat, dark, linked):
    W, H = 600, 330
    bg, fg, sub = (INK, PAPER, PAPER_DIM) if dark else (PAPER, INK, SOFT)
    arrow = f'<g class="ar"><text class="s" x="{W-40}" y="62" font-size="34" fill="{CLAY}" text-anchor="end">↗</text></g>' if linked else ''
    body = "".join(f'<text class="t" x="40" y="{196 + k*28}" font-size="19" fill="{fg}" opacity=".88">{esc(l)}</text>' for k, l in enumerate(lines))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)}: {esc(' '.join(lines))} {esc(stat)}">
<style>{fonts("serif", "serif-italic", "mono", "sans")}
@keyframes nudge{{0%,80%,100%{{transform:none}}88%{{transform:translate(3px,-3px)}}}}.ar{{animation:nudge 5s {i*0.6:.1f}s infinite}}
@media (prefers-reduced-motion:reduce){{.ar{{animation:none}}}}</style>
<defs>{GRAIN}</defs>
{paper(W, H, bg)}
<text class="m" x="40" y="52" font-size="13" fill="{sub}" letter-spacing="1.4">{i:02d} — {esc(kicker)}</text>
{arrow}
<text class="s" x="36" y="140" font-size="58" fill="{fg}" letter-spacing="-1">{esc(title)}</text>
{body}
<line x1="40" y1="266" x2="{W-40}" y2="266" stroke="{fg}" stroke-opacity=".2"/>
<text class="s" x="40" y="302" font-size="26" font-style="italic" fill="{CLAY}">{esc(stat)}</text>
</svg>'''


def footer():
    W, H = 1200, 300
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="With intelligence comes responsibility, artificial or not. Open to research internships and graduate positions.">
<style>{fonts("serif-italic", "mono")}
@keyframes blink{{0%,55%{{opacity:1}}56%,100%{{opacity:0}}}}.cur{{animation:blink 1.1s steps(1) infinite}}
@media (prefers-reduced-motion:reduce){{.cur{{animation:none}}}}</style>
<defs>{GRAIN}</defs>
{paper(W, H, INK)}
<text class="s" x="{W/2}" y="128" font-size="54" font-style="italic" fill="{PAPER}" text-anchor="middle">“With intelligence comes responsibility,</text>
<text class="s" x="{W/2}" y="190" font-size="54" font-style="italic" fill="{PAPER}" text-anchor="middle">artificial or not.”</text>
<text class="m" x="{W/2}" y="254" font-size="14" fill="{PAPER_DIM}" letter-spacing="1.5" text-anchor="middle">OPEN TO RESEARCH INTERNSHIPS AND GRADUATE POSITIONS<tspan class="cur" fill="{CLAY}"> ▍</tspan></text>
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

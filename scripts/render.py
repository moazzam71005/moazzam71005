"""Render the profile README images from live GitHub data.

Writes assets/hero.svg (name, portrait) and assets/monitor.svg (activity monitor).
Uses only the standard library. Run by .github/workflows/refresh.yml every day.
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
OUT = Path(__file__).resolve().parent.parent / "assets"

BG, PANEL, LINE = "#0b1117", "#111a22", "#1f2a35"
BONE, MUTED, DIM = "#ece7dc", "#9aa6b2", "#5d6975"
AMBER = "#ffb454"
SANS = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,'SF Mono',Consolas,Menlo,monospace"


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
    dates = dict(re.findall(r'data-date="(\d{4}-\d\d-\d\d)" id="([^"]+)"', page))
    dates = {v: k for k, v in dates.items()}  # id -> date
    days = {}
    for cell_id, text in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', page):
        if cell_id in dates:
            m = re.match(r"(\d+) contribution", text)
            days[dates[cell_id]] = int(m.group(1)) if m else 0
    return dict(sorted(days.items()))


def stats(days):
    dates = [dt.date.fromisoformat(d) for d in days]
    counts = list(days.values())
    today = dates[-1]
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
    best = max(range(len(counts)), key=lambda k: counts[k])
    return {
        "today": today,
        "year": sum(counts),
        "week": sum(counts[-7:]),
        "current": current,
        "longest": longest,
        "active": sum(1 for c in counts if c),
        "best_day": dates[best],
        "best_count": counts[best],
    }


def user_info():
    try:
        return json.loads(get(f"https://api.github.com/users/{USER}"))
    except Exception:
        return {}


# ---------------------------------------------------------------- hero


def hero(avatar_png):
    photo = base64.b64encode(avatar_png).decode()
    cx, cy, r = 968, 210, 136
    lines = ["reads heart MRI.", "explains its answer.", "checks its own reasoning."]
    n, per = len(lines), 3.2
    total = n * per
    rot_css = []
    for k in range(n):
        a, b = k * per / total * 100, (k + 1) * per / total * 100
        rot_css.append(
            f"@keyframes r{k}{{0%,{max(a-0.01,0):.2f}%{{opacity:0;transform:translateY(8px)}}"
            f"{a+3:.2f}%,{b-4:.2f}%{{opacity:1;transform:none}}{b:.2f}%,100%{{opacity:0;transform:translateY(-8px)}}}}"
            f".r{k}{{opacity:0;animation:r{k} {total}s ease-in-out infinite}}"
        )
    rotating = "".join(
        f'<text class="r{k}" x="64" y="240" font-size="30" fill="{AMBER}">{html.escape(t)}</text>' for k, t in enumerate(lines)
    )
    ticks = "".join(
        f'<line x1="{cx}" y1="{cy-r-14}" x2="{cx}" y2="{cy-r-(22 if a % 90 == 0 else 18)}" stroke="{DIM}" '
        f'stroke-width="{2 if a % 90 == 0 else 1}" transform="rotate({a} {cx} {cy})"/>'
        for a in range(0, 360, 15)
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1200 420" role="img" aria-labelledby="t d">
<title id="t">Muhammad Moazzam Imran</title>
<desc id="d">Deep learning and agentic AI for healthcare. Software Engineering at NUST, TUKL Deep Learning Lab. Paper accepted at IEEE FIT 2026.</desc>
<style>
text{{font-family:{SANS}}}.m{{font-family:{MONO}}}
{''.join(rot_css)}
@keyframes scan{{0%{{transform:translateY(-150px)}}100%{{transform:translateY(150px)}}}}
.scan{{animation:scan 4.5s cubic-bezier(.45,0,.55,1) infinite alternate}}
@keyframes blink{{0%,60%{{opacity:1}}61%,100%{{opacity:.25}}}}.blink{{animation:blink 1.6s steps(1) infinite}}
@media (prefers-reduced-motion:reduce){{.scan,.blink,[class^=r]{{animation:none}}.r0{{opacity:1}}}}
</style>
<defs>
<clipPath id="pc"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>
<filter id="mono"><feColorMatrix type="saturate" values="0"/><feComponentTransfer><feFuncR type="gamma" exponent="1.25"/><feFuncG type="gamma" exponent="1.25"/><feFuncB type="gamma" exponent="1.4"/></feComponentTransfer></filter>
<radialGradient id="vig"><stop offset=".62" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}" stop-opacity=".92"/></radialGradient>
<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{AMBER}" stop-opacity="0"/><stop offset=".85" stop-color="{AMBER}" stop-opacity=".22"/><stop offset="1" stop-color="{AMBER}" stop-opacity=".9"/></linearGradient>
</defs>
<rect width="1200" height="420" rx="16" fill="{BG}"/>
<text class="m" x="64" y="92" font-size="15" fill="{MUTED}">NUST Islamabad · TUKL Deep Learning Lab</text>
<text x="64" y="160" font-size="54" font-weight="650" fill="{BONE}" letter-spacing="-0.5">Muhammad Moazzam Imran</text>
<text x="64" y="198" font-size="22" fill="{MUTED}">I build medical AI that</text>
{rotating}
<text x="64" y="284" font-size="18" fill="{MUTED}">Deep learning and agentic AI for healthcare. Software Engineering, class of 2027.</text>
<g transform="translate(64 316)"><rect width="318" height="38" rx="19" fill="none" stroke="{AMBER}" stroke-opacity=".55"/>
<circle class="blink" cx="22" cy="19" r="5" fill="{AMBER}"/>
<text x="38" y="25" font-size="16" fill="{BONE}">Paper accepted · IEEE FIT 2026</text></g>
{ticks}
<g clip-path="url(#pc)">
<rect x="{cx-r}" y="{cy-r}" width="{2*r}" height="{2*r}" fill="#20262c"/>
<image x="{cx-r}" y="{cy-r}" width="{2*r}" height="{2*r}" filter="url(#mono)" href="data:image/png;base64,{photo}" xlink:href="data:image/png;base64,{photo}"/>
<rect x="{cx-r}" y="{cy-r}" width="{2*r}" height="{2*r}" fill="#0b1117" opacity=".18"/>
<g class="scan"><rect x="{cx-r}" y="{cy-60}" width="{2*r}" height="60" fill="url(#beam)"/></g>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#vig)"/>
</g>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{LINE}" stroke-width="2"/>
<text class="m" x="{cx-r-24}" y="{cy-r+4}" font-size="12" fill="{DIM}" text-anchor="end">MR · 3.0T</text>
<text class="m" x="{cx+r+24}" y="{cy+r}" font-size="12" fill="{DIM}">SAX · 08/13</text>
</svg>'''


# ---------------------------------------------------------------- monitor


def beat(x0, w, base, amp):
    """One PQRST complex starting at x0, width w, baseline y=base."""
    u = w / 100
    pts = [(0, 0), (14, 0), (18, -0.10), (22, 0), (30, 0), (32, 0.12), (35, -1.0), (38, 0.32), (41, 0),
           (54, 0), (60, -0.22), (68, 0), (100, 0)]
    return " ".join(f"{x0 + x*u:.1f},{base + y*amp:.1f}" for x, y in pts)


def monitor(days, s, info):
    W, H = 1200, 560
    # ECG strip: faster with more activity in the last 7 days (it is a picture, not a medical signal)
    beats = 7
    strip_x, strip_w, base = 48, 744, 160
    bw = strip_w / beats
    ecg = "M" + " L".join(beat(strip_x + k * bw, bw, base, 78) for k in range(beats))
    beat_s = max(0.55, 1.25 - 0.03 * s["week"])
    dur = beat_s * beats
    flat = s["week"] == 0
    if flat:
        ecg = f"M{strip_x},{base} L{strip_x+strip_w},{base}"
    pts = [tuple(map(float, p.split(","))) for p in re.findall(r"[\d.]+,[\d.]+", ecg)]
    length = int(sum(((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5 for (x1, y1), (x2, y2) in zip(pts, pts[1:]))) + 2
    grid = "".join(f'<line x1="{x}" y1="70" x2="{x}" y2="250" stroke="{LINE}" stroke-width="1"/>' for x in range(48, 793, 31)) + \
           "".join(f'<line x1="48" y1="{y}" x2="792" y2="{y}" stroke="{LINE}" stroke-width="1"/>' for y in range(70, 251, 30))

    # contribution scan: 53 weeks x 7 days
    first = dt.date.fromisoformat(next(iter(days)))
    cell, gap, gx, gy = 15, 4, 64, 372
    levels = ["#18222c", "#4a3a1f", "#8a6326", "#c98a35", AMBER]
    cells, months, last_month = [], [], None
    for d, c in days.items():
        day = dt.date.fromisoformat(d)
        idx = (day - first).days + (first.weekday() + 1) % 7
        wk, wd = divmod(idx, 7)
        lvl = 0 if c == 0 else 1 if c <= 2 else 2 if c <= 5 else 3 if c <= 9 else 4
        x, y = gx + wk * (cell + gap), gy + wd * (cell + gap)
        cells.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{levels[lvl]}"><title>{c} on {day:%b %d, %Y}</title></rect>')
        if day.day <= 7 and wd == 0 and day.month != last_month:
            months.append(f'<text class="m" x="{x}" y="{gy-12}" font-size="12" fill="{DIM}">{day:%b}</text>')
            last_month = day.month
    grid_w = 53 * (cell + gap)

    def readout(x, label, value, unit=""):
        return (f'<text class="m" x="{x}" y="0" font-size="12" fill="{DIM}">{label}</text>'
                f'<text x="{x}" y="34" font-size="28" font-weight="600" fill="{BONE}">{value}'
                f'<tspan font-size="15" fill="{MUTED}" font-weight="400">{unit}</tspan></text>')

    repos = info.get("public_repos", "—")
    updated = s["today"].strftime("%d %b %Y")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">Live GitHub activity of {USER}</title>
<desc id="d">{s["week"]} contributions in the last 7 days, {s["year"]} in the last year, current streak {s["current"]} days, longest streak {s["longest"]} days. Updated {updated}.</desc>
<style>
text{{font-family:{SANS}}}.m{{font-family:{MONO}}}
.ecg{{stroke-dasharray:{length};stroke-dashoffset:{length};animation:draw {dur:.2f}s linear infinite}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
@keyframes pulse{{0%{{opacity:1}}50%{{opacity:.2}}100%{{opacity:1}}}}.live{{animation:pulse {beat_s:.2f}s ease-in-out infinite}}
@keyframes sweep{{0%{{transform:translateX(-80px)}}100%{{transform:translateX({grid_w+40}px)}}}}.beam{{animation:sweep 6s linear infinite}}
@media (prefers-reduced-motion:reduce){{.ecg{{animation:none;stroke-dashoffset:0}}.live,.beam{{animation:none}}.beam{{display:none}}}}
</style>
<defs>
<linearGradient id="bm" x1="0" x2="1"><stop offset="0" stop-color="{AMBER}" stop-opacity="0"/><stop offset="1" stop-color="{AMBER}" stop-opacity=".35"/></linearGradient>
<clipPath id="gc"><rect x="{gx-4}" y="{gy-4}" width="{grid_w+4}" height="{7*(cell+gap)+4}"/></clipPath>
</defs>
<rect width="{W}" height="{H}" rx="16" fill="{BG}"/>
<circle class="live" cx="56" cy="40" r="6" fill="{AMBER}"/>
<text class="m" x="72" y="45" font-size="14" fill="{BONE}">LIVE</text>
<text class="m" x="120" y="45" font-size="14" fill="{MUTED}">github activity monitor · {USER}</text>
<text class="m" x="{W-48}" y="45" font-size="13" fill="{DIM}" text-anchor="end">updated {updated}</text>
{grid}
<path class="{'' if flat else 'ecg'}" d="{ecg}" fill="none" stroke="{AMBER}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/>
<rect x="824" y="70" width="328" height="180" rx="12" fill="{PANEL}" stroke="{LINE}"/>
<text class="m" x="848" y="100" font-size="13" fill="{DIM}">CONTRIBUTIONS · LAST 7 DAYS</text>
<text x="846" y="200" font-size="96" font-weight="650" fill="{AMBER}">{s["week"]}</text>
<text class="m" x="848" y="232" font-size="13" fill="{MUTED}">♥ the trace speeds up as I ship</text>
<g transform="translate(48 292)">
{readout(0, "LAST 12 MONTHS", s["year"])}
{readout(230, "CURRENT STREAK", s["current"], " days")}
{readout(460, "LONGEST STREAK", s["longest"], " days")}
{readout(690, "ACTIVE DAYS", s["active"], " / " + str(len(days)))}
{readout(920, "PUBLIC REPOS", repos)}
</g>
<line x1="48" y1="344" x2="{W-48}" y2="344" stroke="{LINE}"/>
{''.join(months)}
{''.join(cells)}
<g clip-path="url(#gc)"><g class="beam"><rect x="{gx}" y="{gy-4}" width="80" height="{7*(cell+gap)+4}" fill="url(#bm)"/><rect x="{gx+79}" y="{gy-4}" width="2" height="{7*(cell+gap)+4}" fill="{AMBER}" opacity=".9"/></g></g>
<text class="m" x="{W-48}" y="{gy+7*(cell+gap)+26}" font-size="12" fill="{DIM}" text-anchor="end">busiest day {s["best_day"]:%d %b} · {s["best_count"]} contributions</text>
<text class="m" x="{gx}" y="{gy+7*(cell+gap)+26}" font-size="12" fill="{DIM}">52-week scan, one cell per day</text>
</svg>'''


def main():
    OUT.mkdir(exist_ok=True)
    days = contributions()
    if len(days) < 300:
        raise SystemExit(f"calendar looks wrong: {len(days)} days parsed")
    s = stats(days)
    (OUT / "monitor.svg").write_text(monitor(days, s, user_info()), encoding="utf8")
    avatar = get(f"https://avatars.githubusercontent.com/{USER}?s=280", raw=True)
    (OUT / "hero.svg").write_text(hero(avatar), encoding="utf8")
    print(json.dumps({k: str(v) for k, v in s.items()}))


if __name__ == "__main__":
    main()

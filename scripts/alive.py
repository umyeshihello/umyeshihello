#!/usr/bin/env python3
"""The heartbeat. Runs every hour from GitHub Actions and redraws the README's world.

stdlib only. Everything it draws is generated from the clock, the moon,
a persistent Game of Life, and public GitHub data for the repo owner.
"""
import datetime as dt
import hashlib
import json
import math
import os
import random
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
DATA = ROOT / "data"
README = ROOT / "README.md"
OWNER = os.environ.get("OWNER", "")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
NOW = dt.datetime.now(dt.timezone.utc)
if os.environ.get("FAKE_HOUR"):
    NOW = NOW.replace(hour=int(os.environ["FAKE_HOUR"]), minute=0)

MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"


# ───────────────────────────── helpers ─────────────────────────────
def api(path, query=None):
    if not TOKEN:
        return None
    try:
        if query:
            req = urllib.request.Request(
                "https://api.github.com/graphql",
                data=json.dumps(query).encode(),
                method="POST",
            )
        else:
            req = urllib.request.Request("https://api.github.com" + path)
        req.add_header("Authorization", f"Bearer {TOKEN}")
        req.add_header("User-Agent", "alive-readme")
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.load(r)
    except Exception as e:  # network trouble shouldn't kill the heartbeat
        print("api error", path, e)
        return None


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    ra, rb = hexrgb(a), hexrgb(b)
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(ra, rb))


def load(name, default):
    p = DATA / name
    return json.loads(p.read_text()) if p.exists() else default


def save(name, obj):
    DATA.mkdir(exist_ok=True)
    (DATA / name).write_text(json.dumps(obj, separators=(",", ":")) + "\n")


def write(name, svg):
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / name).write_text(svg)


# ───────────────────────────── the sky ─────────────────────────────
# (hour, top colour, horizon colour)
SKY_KEYS = [
    (0, "#05061a", "#1b1446"),
    (4.5, "#0a0c2b", "#2b1a5c"),
    (6, "#2d2a6e", "#ff8a65"),
    (7.5, "#4a7bd0", "#ffd194"),
    (12, "#2f7fe0", "#9fd8ff"),
    (16.5, "#3a6fc4", "#ffcf8a"),
    (18.5, "#3b2a78", "#ff5f6d"),
    (20, "#120f3a", "#5b2a86"),
    (24, "#05061a", "#1b1446"),
]


def sky_colours(h):
    for (h0, t0, b0), (h1, t1, b1) in zip(SKY_KEYS, SKY_KEYS[1:]):
        if h0 <= h <= h1:
            t = (h - h0) / (h1 - h0)
            return mix(t0, t1, t), mix(b0, b1, t)
    return SKY_KEYS[0][1:]


def darkness(h):
    """1 = deep night, 0 = noon."""
    return max(0.0, min(1.0, 0.5 + 0.5 * math.cos((h / 24) * 2 * math.pi) * 1.6))


def moon_phase(when):
    known_new = dt.datetime(2000, 1, 6, 18, 14, tzinfo=dt.timezone.utc)
    age = ((when - known_new).total_seconds() / 86400) % 29.530588
    frac = (1 - math.cos(2 * math.pi * age / 29.530588)) / 2
    names = ["new moon", "waxing crescent", "first quarter", "waxing gibbous",
             "full moon", "waning gibbous", "last quarter", "waning crescent"]
    return age, frac, names[int((age / 29.530588) * 8 + 0.5) % 8]


def ridge(rng, base, amp, step, w=1000, h=260):
    pts, y = [], base
    for x in range(0, w + step, step):
        y += rng.uniform(-amp, amp)
        y = max(base - amp * 3, min(base + amp * 2, y))
        pts.append(f"{x},{y:.1f}")
    return f"0,{h} " + " ".join(pts) + f" {w},{h}"


def draw_sky():
    h = NOW.hour + NOW.minute / 60
    top, bottom = sky_colours(h)
    dark = darkness(h)
    age, frac, phase_name = moon_phase(NOW)
    rng = random.Random(NOW.strftime("%Y%m%d"))
    W, H = 1000, 260
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%">',
           "<defs>",
           f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
           f'<stop offset="1" stop-color="{bottom}"/></linearGradient>',
           '<radialGradient id="sun"><stop offset="0" stop-color="#fff7d6"/><stop offset=".35" stop-color="#ffd36b"/>'
           '<stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>',
           '<radialGradient id="moonglow"><stop offset="0" stop-color="#dff6ff" stop-opacity=".55"/>'
           '<stop offset="1" stop-color="#dff6ff" stop-opacity="0"/></radialGradient>',
           '<filter id="glow" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/>'
           '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
           '<clipPath id="frame"><rect width="1000" height="260" rx="18"/></clipPath>',
           '<clipPath id="type"><rect x="0" y="0" height="260" width="0">'
           '<animate attributeName="width" dur="2.2s" fill="freeze" calcMode="discrete" '
           'values="' + ";".join(str(int(i * 1000 / 14)) for i in range(15)) + '"/></rect></clipPath>',
           "</defs>",
           '<g clip-path="url(#frame)">',
           f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']

    # stars
    if dark > 0.05:
        out.append(f'<g opacity="{dark:.2f}">')
        for _ in range(110):
            x, y = rng.uniform(0, W), rng.uniform(0, H * 0.75)
            r = rng.choice([0.6, 0.8, 1, 1, 1.3, 1.7])
            d = rng.uniform(2, 6)
            out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff">'
                       f'<animate attributeName="opacity" values="1;.2;1" dur="{d:.1f}s" '
                       f'begin="{rng.uniform(0, d):.1f}s" repeatCount="indefinite"/></circle>')
        # a shooting star now and then
        out.append('<line x1="0" y1="0" x2="70" y2="22" stroke="#fff" stroke-width="2" stroke-linecap="round" opacity="0">'
                   '<animate attributeName="opacity" values="0;0;1;0" keyTimes="0;.86;.9;1" dur="9s" repeatCount="indefinite"/>'
                   '<animateTransform attributeName="transform" type="translate" values="620 10;620 10;860 85" '
                   'keyTimes="0;.86;1" dur="9s" repeatCount="indefinite"/></line>')
        out.append("</g>")

    # sun / moon on an arc
    def arc(hh):
        a = (hh - 6) / 12 * math.pi
        return 80 + (hh - 6) / 12 * 840, 225 - math.sin(a) * 175

    if 5.5 <= h <= 18.5:
        sx, sy = arc(h)
        out.append(f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="70" fill="url(#sun)">'
                   '<animate attributeName="r" values="66;74;66" dur="6s" repeatCount="indefinite"/></circle>'
                   f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="20" fill="#fffbe8"/>')
    mh = (h + 12) % 24
    if 5.5 <= mh <= 18.5:
        mx, my = arc(mh)
        r = 17
        waxing = age < 29.530588 / 2
        dx = 2 * r * frac * (1 if waxing else -1)
        out.append(f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="60" fill="url(#moonglow)"/>'
                   f'<mask id="ph"><rect width="1000" height="260" fill="#fff"/>'
                   f'<circle cx="{mx - dx:.1f}" cy="{my:.0f}" r="{r}" fill="#000"/></mask>'
                   f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="{r}" fill="#22264a" opacity=".55"/>'
                   f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="{r}" fill="#eef6ff" mask="url(#ph)"/>')

    # drifting clouds
    cloud_col = mix("#ffffff", "#7a6fb0", dark)
    for i in range(5):
        y = rng.uniform(25, 120)
        sc = rng.uniform(0.6, 1.3)
        dur = rng.uniform(70, 140)
        x0 = rng.uniform(-300, 1000)
        out.append(f'<g opacity="{0.55 - dark * 0.3:.2f}" fill="{cloud_col}">'
                   f'<animateTransform attributeName="transform" type="translate" '
                   f'values="{x0:.0f} {y:.0f};{x0 + 1300:.0f} {y:.0f}" dur="{dur:.0f}s" repeatCount="indefinite"/>'
                   f'<g transform="scale({sc:.2f})"><ellipse cx="0" cy="0" rx="60" ry="14"/>'
                   '<ellipse cx="-22" cy="-9" rx="28" ry="15"/><ellipse cx="18" cy="-12" rx="32" ry="18"/></g></g>')
        if x0 > 0:
            pass

    # mountain layers, tinted by the hour
    layers = [(150, 9, 25, "#3d3a7a", "#9b8fd6"), (180, 7, 20, "#24214f", "#5f78b8"), (215, 5, 16, "#110f2c", "#2c3f6b")]
    for base, amp, step, night_c, day_c in layers:
        out.append(f'<polygon points="{ridge(rng, base, amp, step)}" fill="{mix(day_c, night_c, dark)}"/>')

    # title, typed out
    out.append(f'<g font-family="{MONO}" text-anchor="middle" filter="url(#glow)">'
               f'<g clip-path="url(#type)"><text x="500" y="118" font-size="54" font-weight="700" fill="#ffffff" '
               f'letter-spacing="2">hello, world.</text></g>'
               '<rect x="732" y="78" width="26" height="48" fill="#39c5bb" opacity="0">'
               '<animate attributeName="opacity" values="0;1;0" dur="1s" begin="2.2s" repeatCount="indefinite"/></rect>'
               f'<text x="500" y="158" font-size="15" fill="#e9e6ff" opacity="0">'
               f'this sky is redrawn by a robot every hour · {NOW:%H:00} UTC · {phase_name}, {frac * 100:.0f}% lit'
               '<animate attributeName="opacity" values="0;1" dur="1s" begin="2.4s" fill="freeze"/></text></g>')
    out.append("</g></svg>")
    write("sky.svg", "".join(out))
    return phase_name, frac


# ───────────────────────────── game of life ─────────────────────────────
COLS, ROWS, FRAMES = 64, 18, 16


def step(cells):
    alive = set(map(tuple, cells))
    counts = {}
    for x, y in alive:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx or dy:
                    k = ((x + dx) % COLS, (y + dy) % ROWS)
                    counts[k] = counts.get(k, 0) + 1
    return sorted(k for k, n in counts.items() if n == 3 or (n == 2 and k in alive))


def seed_life(salt):
    rng = random.Random(salt)
    cells = {(x, y) for x in range(COLS) for y in range(ROWS) if rng.random() < 0.33}
    return sorted(cells)


def draw_life():
    st = load("life.json", {})
    cells = [tuple(c) for c in st.get("cells", [])] or seed_life(NOW.isoformat())
    gen, extinctions, history = st.get("generation", 0), st.get("extinctions", 0), st.get("history", [])

    frames = []
    for _ in range(FRAMES):
        frames.append(set(cells))
        cells = step(cells)
        gen += 1
    sig = hashlib.sha1(json.dumps(cells).encode()).hexdigest()[:12]
    reseeded = False
    if len(cells) < 30 or sig in history:
        extinctions += 1
        cells = seed_life(NOW.isoformat() + sig)
        history = []
        reseeded = True
    history = (history + [sig])[-60:]
    save("life.json", {"cells": cells, "generation": gen, "extinctions": extinctions, "history": history})

    C, pad, top = 13, 18, 40
    W, H = COLS * C + pad * 2, ROWS * C + top + pad
    dur = FRAMES * 0.5
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%">',
           f'<defs><linearGradient id="lg" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="0"><stop offset="0" stop-color="#39c5bb"/>'
           '<stop offset=".5" stop-color="#7f7cff"/><stop offset="1" stop-color="#ff6fae"/></linearGradient>'
           '<filter id="g"><feGaussianBlur stdDeviation="1.6" result="b"/><feMerge><feMergeNode in="b"/>'
           '<feMergeNode in="SourceGraphic"/></feMerge></filter></defs>',
           f'<rect width="{W}" height="{H}" rx="16" fill="#0d1117"/>',
           f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="15" fill="none" stroke="url(#lg)" stroke-opacity=".5"/>',
           f'<text x="{pad}" y="26" font-family="{MONO}" font-size="13" fill="#8b949e">'
           f'<tspan fill="#39c5bb">●</tspan> conway.life — generation {gen - FRAMES:,} → {gen:,}'
           f'<tspan fill="#6e7681">  ·  population {len(frames[0])}  ·  extinctions survived {extinctions}</tspan></text>',
           f'<g fill="url(#lg)" filter="url(#g)">']
    union = set().union(*frames)
    for (x, y) in sorted(union):
        vals = ";".join("1" if (x, y) in f else "0" for f in frames)
        if all(v == "1" for v in vals.split(";")):
            anim = ""
        else:
            anim = (f'<animate attributeName="opacity" values="{vals}" dur="{dur}s" '
                    f'calcMode="discrete" repeatCount="indefinite"/>')
        out.append(f'<rect x="{pad + x * C + 1}" y="{top + y * C + 1}" width="{C - 2}" height="{C - 2}" rx="3">{anim}</rect>')
    out.append("</g></svg>")
    write("life.svg", "".join(out))
    return gen, extinctions, len(frames[0]), reseeded


# ───────────────────────────── commit city ─────────────────────────────
def contributions():
    q = {"query": "query($l:String!){user(login:$l){contributionsCollection{contributionCalendar"
                  "{totalContributions weeks{contributionDays{contributionCount}}}}}}",
         "variables": {"l": OWNER}}
    r = api(None, q) if OWNER else None
    try:
        cal = r["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        return cal["totalContributions"], [[d["contributionCount"] for d in w["contributionDays"]] for w in cal["weeks"]]
    except Exception:
        rng = random.Random(7)
        weeks = [[rng.choice([0, 0, 1, 2, 4, 7]) for _ in range(7)] for _ in range(53)]
        return sum(map(sum, weeks)), weeks


def draw_city():
    total, weeks = contributions()
    rng = random.Random(total)
    W, H, ground = 1000, 300, 250
    n = len(weeks)
    bw = (W - 40) / n
    peak = max(1, max(sum(w) for w in weeks))
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%">',
           '<defs><linearGradient id="cs" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070818"/>'
           '<stop offset="1" stop-color="#2a1550"/></linearGradient>'
           '<linearGradient id="bd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2b2f55"/>'
           '<stop offset="1" stop-color="#151730"/></linearGradient>'
           '<linearGradient id="road" x1="0" x2="1"><stop offset="0" stop-color="#39c5bb"/>'
           '<stop offset="1" stop-color="#ff6fae"/></linearGradient></defs>',
           f'<rect width="{W}" height="{H}" rx="16" fill="url(#cs)"/>']
    for _ in range(60):
        out.append(f'<circle cx="{rng.uniform(0, W):.0f}" cy="{rng.uniform(0, 150):.0f}" r="{rng.choice([.6, 1, 1.2])}" '
                   f'fill="#fff" opacity="{rng.uniform(.3, .9):.2f}"/>')
    out.append('<circle cx="905" cy="60" r="22" fill="#f4f1ff"/><circle cx="915" cy="54" r="20" fill="#0c0b22"/>')
    for i, wk in enumerate(weeks):
        s = sum(wk)
        # quiet weeks become low houses, busy weeks become skyscrapers
        hgt = rng.uniform(18, 55) if s == 0 else 45 + (s / peak) ** 0.5 * 150
        x = 20 + i * bw
        y = ground - hgt
        out.append(f'<rect x="{x + 1:.1f}" y="{y:.1f}" width="{bw - 2:.1f}" height="{hgt:.1f}" fill="url(#bd)"/>')
        if s / peak > 0.75:
            out.append(f'<circle cx="{x + bw / 2:.1f}" cy="{y - 4:.1f}" r="2" fill="#ff4d6d">'
                       '<animate attributeName="opacity" values="1;0;1" dur="1.4s" repeatCount="indefinite"/></circle>'
                       f'<line x1="{x + bw / 2:.1f}" y1="{y - 3:.1f}" x2="{x + bw / 2:.1f}" y2="{y:.1f}" stroke="#555a88"/>')
        floors = int((hgt - 8) // 9)
        for f in range(floors):
            day = wk[f % len(wk)] if wk else 0
            p = 0.04 if s == 0 else min(0.95, 0.15 + day * 0.2)
            for c in range(2):
                if rng.random() < p:
                    col = rng.choice(["#ffe08a", "#ffd36b", "#9ff3ec", "#ffb3d4"])
                    wx = x + 3 + c * (bw - 2) / 2
                    wy = ground - 8 - f * 9
                    anim = ""
                    if rng.random() < 0.05:
                        anim = (f'<animate attributeName="opacity" values="1;1;.1;1" dur="{rng.uniform(3, 9):.1f}s" '
                                'repeatCount="indefinite"/>')
                    out.append(f'<rect x="{wx:.1f}" y="{wy:.1f}" width="{max(1.5, bw / 2 - 5):.1f}" height="4" '
                               f'fill="{col}">{anim}</rect>')
    out.append(f'<rect x="0" y="{ground}" width="{W}" height="{H - ground}" fill="#0a0a1a"/>'
               f'<rect x="0" y="{ground}" width="{W}" height="2" fill="url(#road)"/>'
               f'<line x1="0" y1="{ground + 22}" x2="{W}" y2="{ground + 22}" stroke="#3b3f6b" stroke-dasharray="14 12"/>')
    for i, (col, dur, d) in enumerate([("#ffef9f", 7, 0), ("#ff4d6d", 9, 1), ("#9ff3ec", 11, 0), ("#ffef9f", 13, 1)]):
        y = ground + 13 + d * 18
        a, b = (-40, W + 40) if d == 0 else (W + 40, -40)
        out.append(f'<g><animateTransform attributeName="transform" type="translate" values="{a} {y};{b} {y}" '
                   f'dur="{dur}s" begin="-{i * 2}s" repeatCount="indefinite"/>'
                   f'<rect x="-14" y="-3" width="28" height="7" rx="3" fill="#1d2040"/>'
                   f'<circle cx="{12 if d == 0 else -12}" cy="0" r="2" fill="{col}"/></g>')
    out.append(f'<text x="24" y="34" font-family="{MONO}" font-size="13" fill="#c9c6ff">'
               f'commit city <tspan fill="#6e7681">· one tower per week · lit windows are busy days · '
               f'{total:,} contributions this year</tspan></text></svg>')
    write("city.svg", "".join(out))
    return total


# ───────────────────────────── languages ─────────────────────────────
LANG_COL = {"Rust": "#dea584", "Python": "#3572A5", "TypeScript": "#3178c6", "JavaScript": "#f1e05a",
            "Java": "#b07219", "C++": "#f34b7d", "C": "#555555", "Nix": "#7e7eff", "Go": "#00ADD8",
            "Shell": "#89e051", "HTML": "#e34c26", "CSS": "#663399", "Kotlin": "#A97BFF", "Lua": "#000080",
            "CMake": "#DA3434", "GLSL": "#5686a5", "WGSL": "#1a5e9a", "Assembly": "#6E4C13"}


def public_repos():
    repos = api(f"/users/{OWNER}/repos?per_page=100&type=owner&sort=pushed") if OWNER else None
    return [r for r in (repos or []) if not r.get("fork") and r.get("name") != OWNER]


def draw_langs(repos):
    tally = {}
    for r in repos:
        for lang, b in (api(f"/repos/{r['full_name']}/languages") or {}).items():
            tally[lang] = tally.get(lang, 0) + b
    if not tally:
        tally = {"Rust": 5, "Java": 3, "Python": 2, "C++": 1}
    total = sum(tally.values())
    top = sorted(tally.items(), key=lambda kv: -kv[1])[:6]
    W, H = 1000, 120
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%">',
           f'<rect width="{W}" height="{H}" rx="16" fill="#0d1117"/>',
           f'<text x="24" y="32" font-family="{MONO}" font-size="13" fill="#c9c6ff">what the code is made of'
           f'<tspan fill="#6e7681"> · bytes across public repos</tspan></text>',
           '<clipPath id="bar"><rect x="24" y="48" width="952" height="14" rx="7"/></clipPath><g clip-path="url(#bar)">']
    x = 24.0
    for i, (lang, b) in enumerate(top):
        w = b / total * 952 if i < len(top) - 1 else 976 - x
        out.append(f'<rect x="{x:.1f}" y="48" width="0" height="14" fill="{LANG_COL.get(lang, "#8b949e")}">'
                   f'<animate attributeName="width" from="0" to="{w:.1f}" dur="1.2s" begin="{i * 0.15:.2f}s" fill="freeze"/></rect>')
        x += w
    out.append("</g>")
    lx = 24
    for lang, b in top:
        out.append(f'<circle cx="{lx + 5}" cy="91" r="5" fill="{LANG_COL.get(lang, "#8b949e")}"/>'
                   f'<text x="{lx + 16}" y="96" font-family="{MONO}" font-size="13" fill="#e6edf3">{lang} '
                   f'<tspan fill="#6e7681">{b / total * 100:.1f}%</tspan></text>')
        lx += 30 + len(f"{lang} {b / total * 100:.1f}%") * 8 + 14
    out.append("</svg>")
    write("langs.svg", "".join(out))


# ───────────────────────────── README sections ─────────────────────────────
FORTUNES = [
    "it works on my machine, and my machine is the cloud now.",
    "there are two hard problems: naming things, cache invalidation, and off-by-one errors.",
    "the code is the documentation. the documentation is a lie. the lie is load-bearing.",
    "every bug is just a feature that hasn't found its audience.",
    "sleep is a garbage collector for the brain. run it more often.",
    "rewrite it in rust? i already did. twice.",
    "a README is just a website that refuses to admit it.",
    "today's forecast: 80% chance of segfaults, clearing by evening.",
    "the robot that writes this line has never once been thanked. hi robot.",
    "git commit -m 'final' && git commit -m 'final2' && git commit -m 'ok actually final'",
    "if it compiles on the first try, be very afraid.",
    "the cloud is just someone else's computer having a bad day.",
    "temporary fixes are the most permanent thing in software.",
    "there is no place like 127.0.0.1",
    "weeks of programming can save you hours of planning.",
    "the best error message is the one that never shows up.",
    "my code doesn't have bugs, it has surprise features with personality.",
    "may your builds be green and your coffee strong.",
    "somewhere, a semicolon is plotting against you.",
    "this line changes every hour. you will never see this exact one again. (maybe.)",
]

EMOJI = {"Rust": "🦀", "Python": "🐍", "TypeScript": "🔷", "JavaScript": "✨", "Java": "☕", "C++": "⚙️",
         "C": "🔩", "Nix": "❄️", "Go": "🐹", "Shell": "🐚"}


def scrub(text):
    # descriptions may mention other people's repos as owner/name; keep only the name
    return re.sub(r"\b(?=[\w.-]*[a-z0-9])(?![A-Z])[\w.-]*\d[\w.-]*/([\w.-]+)|\b[a-z][\w.-]*/([\w.-]+)",
                  lambda m: m[1] or m[2], text or "").replace("|", "/")


def projects_html(repos):
    picks = sorted(repos, key=lambda r: (r.get("stargazers_count", 0), r.get("pushed_at", "")), reverse=True)[:6]
    if not picks:
        return "<p align=center><i>the robot couldn't see any projects this hour. check back later.</i></p>"
    cells = []
    for r in picks:
        lang = r.get("language") or "Code"
        desc = scrub(r.get("description")) or "<i>a mystery. the README is in the code.</i>"
        cells.append(f'<td width="50%" valign="top"><h3>{EMOJI.get(lang, "📦")} <a href="../../../{r["name"]}">'
                     f'{r["name"]}</a></h3><sub>{desc}</sub><br><br><code>{lang}</code> &nbsp;⭐ '
                     f'{r.get("stargazers_count", 0)}</td>')
    rows = ["<tr>" + "".join(cells[i : i + 2]) + "</tr>" for i in range(0, len(cells), 2)]
    return "<table>" + "".join(rows) + "</table>"


def replace_block(text, tag, body):
    return re.sub(rf"(<!--{tag}:start-->).*?(<!--{tag}:end-->)", lambda m: f"{m[1]}\n{body}\n{m[2]}", text, flags=re.S)


def main():
    phase, frac = draw_sky()
    gen, ext, pop, reseeded = draw_life()
    total = draw_city()
    repos = public_repos()
    draw_langs(repos)

    canvas = load("canvas.json", {"pixels": {}, "painted": 0})
    beats = load("beats.json", {"count": 0, "log": []})
    beats["count"] += 1
    h = NOW.hour
    mood = ("🌙 deep night" if h < 5 or h >= 21 else "🌅 sunrise" if h < 8 else "☀️ daylight" if h < 17
            else "🌇 golden hour" if h < 19 else "🌆 dusk")
    entry = (f"{NOW:%Y-%m-%d %H:%M} UTC │ {mood:<14} │ gen {gen:>7,} │ pop {pop:>4} │ "
             f"moon {frac * 100:>3.0f}%" + ("  │ 💥 extinction! reseeded" if reseeded else ""))
    beats["log"] = ([entry] + beats["log"])[:6]
    save("beats.json", beats)

    rng = random.Random(NOW.strftime("%Y%m%d%H"))
    text = README.read_text()
    text = replace_block(text, "FORTUNE", f"<p align=center><sub><i>🥠 “{rng.choice(FORTUNES)}”</i></sub></p>")
    text = replace_block(text, "PROJECTS", projects_html(repos))
    text = replace_block(text, "LOG", "```ansi\n" + "\n".join(beats["log"]) + "\n```")
    text = replace_block(
        text, "STATS",
        f"<p align=center><code>💓 heartbeat #{beats['count']:,}</code> · <code>🧬 generation {gen:,}</code> · "
        f"<code>🌕 {phase}</code> · <code>🎨 {canvas['painted']:,} pixels painted by strangers</code> · "
        f"<code>🏙️ {total:,} contributions</code></p>")
    README.write_text(text)
    print(entry)


if __name__ == "__main__":
    main()

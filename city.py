"""Draws an animated 3D night city from your GitHub contributions -> city.svg

One tower = one day. Taller tower = more contributions that day.
Empty tile = a day with no contributions.
"""
import datetime
import json
import os
import random
import sys
import urllib.request
from xml.sax.saxutils import escape

def fetch(user, token):
    query = """query($login: String!) { user(login: $login) {
      name bio location followers { totalCount }
      contributionsCollection { contributionCalendar { totalContributions weeks { contributionDays { contributionCount } } } }
      repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC,
                   orderBy: {field: PUSHED_AT, direction: DESC}) {
        totalCount
        nodes { name pushedAt stargazerCount languages(first: 10) { edges { size node { name color } } } }
      }
    } }"""
    body = json.dumps({"query": query, "variables": {"login": user}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=body,
        headers={"Authorization": f"bearer {token}", "User-Agent": "night-city"})
    with urllib.request.urlopen(req, timeout=30) as res:
        data = json.load(res)
    if data.get("errors"):
        sys.exit(f"GitHub API error: {data['errors']}")
    me = data["data"]["user"]
    cal = me["contributionsCollection"]["contributionCalendar"]
    weeks = [[d["contributionCount"] for d in w["contributionDays"]] for w in cal["weeks"]]
    return cal["totalContributions"], weeks, profile(user, me)


def profile(user, me):
    repos = me["repositories"]["nodes"]
    own = [r for r in repos if r["name"].lower() != user.lower()]  # skip the README repo
    langs = {}
    for r in own:
        for e in r["languages"]["edges"]:
            name, color = e["node"]["name"], e["node"]["color"] or "#94a3b8"
            size, _ = langs.get(name, (0, color))
            langs[name] = (size + e["size"], color)
    return {
        "name": me["name"] or user,
        "bio": (me["bio"] or "IT student and software builder").strip(),
        "location": me["location"] or "Tunisia",
        "repos": me["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in repos),
        "followers": me["followers"]["totalCount"],
        "langs": sorted(((n, s, c) for n, (s, c) in langs.items()), key=lambda x: -x[1])[:5],
        "recent": [(r["name"], r["pushedAt"][:10]) for r in own[:4]],
    }


def clip(text, n):
    return text if len(text) <= n else text[:n - 1].rstrip() + "…"


def card(h, inner):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{h}" viewBox="0 0 1000 {h}" font-family="Segoe UI, Helvetica, Arial, sans-serif">
<style>
.in{{animation:in .8s ease-out backwards}}
.grow{{animation:grow 1.2s ease-out backwards;transform-box:fill-box;transform-origin:left}}
.star{{animation:twinkle 4s ease-in-out infinite}}
@keyframes in{{from{{opacity:0;transform:translateY(12px)}}}}
@keyframes grow{{from{{transform:scaleX(0)}}}}
@keyframes twinkle{{50%{{opacity:.1}}}}
</style>
<rect x="1" y="1" width="998" height="{h - 2}" rx="18" fill="#071c24" stroke="#2dd4bf" stroke-opacity=".4"/>
{inner}
</svg>
'''


def header(p):
    rng = random.Random(3)
    stars = "".join(
        f'<circle cx="{rng.uniform(40, 960):.0f}" cy="{rng.uniform(25, 195):.0f}" r="{rng.uniform(.35, .85):.1f}" '
        f'fill="#99f6e4" opacity="{rng.uniform(.18, .55):.2f}"/>' for _ in range(38))
    name = p["name"]
    size = min(42, int(1180 / max(len(name), 1)))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="220" viewBox="0 0 1000 220" font-family="Segoe UI, Helvetica, Arial, sans-serif">
<style>
.name-reveal{{animation:name-reveal 1.1s cubic-bezier(.2,.8,.2,1) both}}
.underline{{transform-box:fill-box;transform-origin:center;animation:underline-draw .65s ease-out .75s both}}
@keyframes name-reveal{{from{{opacity:0;clip-path:inset(0 100% 0 0);transform:translateX(-12px)}}to{{opacity:1;clip-path:inset(0);transform:translateX(0)}}}}
@keyframes underline-draw{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
@media (prefers-reduced-motion:reduce){{.name-reveal,.underline{{animation:none}}}}
</style>
<defs>
<linearGradient id="headerBg" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#071a22"/>
<stop offset=".65" stop-color="#0b2a33"/>
<stop offset="1" stop-color="#123a3d"/>
</linearGradient>
<linearGradient id="name" x1="0" y1="0" x2="1" y2="0">
<stop offset="0" stop-color="#f0fdfa"/>
<stop offset=".55" stop-color="#c8fff4"/>
<stop offset="1" stop-color="#5eead4"/>
</linearGradient>
<radialGradient id="ambient" cx=".82" cy=".45" r=".5">
<stop offset="0" stop-color="#2dd4bf" stop-opacity=".16"/>
<stop offset="1" stop-color="#2dd4bf" stop-opacity="0"/>
</radialGradient>
<pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">
<path d="M28 0H0V28" fill="none" stroke="#99f6e4" stroke-opacity=".035"/>
</pattern>
<filter id="shadow" x="-15%" y="-40%" width="130%" height="180%">
<feGaussianBlur in="SourceAlpha" stdDeviation="3" result="blur"/>
<feOffset dy="3" result="offset"/>
<feMerge><feMergeNode in="offset"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
</defs>
<rect x="1" y="1" width="998" height="218" rx="18" fill="url(#headerBg)" stroke="#2dd4bf" stroke-opacity=".45"/>
<rect x="2" y="2" width="996" height="216" rx="17" fill="url(#grid)"/>
<rect x="2" y="2" width="996" height="216" rx="17" fill="url(#ambient)"/>
{stars}
<path d="M58 66V154" fill="none" stroke="#2dd4bf" stroke-width="2" stroke-linecap="round" opacity=".7"/>
<path d="M942 66V154" fill="none" stroke="#2dd4bf" stroke-width="2" stroke-linecap="round" opacity=".7"/>
<circle cx="58" cy="66" r="3" fill="#99f6e4"/>
<circle cx="58" cy="154" r="3" fill="#99f6e4"/>
<circle cx="942" cy="66" r="3" fill="#99f6e4"/>
<circle cx="942" cy="154" r="3" fill="#99f6e4"/>
<g class="name-reveal" filter="url(#shadow)">
<text x="500" y="118" text-anchor="middle" fill="url(#name)" font-size="{size}" font-weight="800" letter-spacing=".2">{escape(name)}</text>
</g>
<rect class="underline" x="400" y="143" width="200" height="2" rx="1" fill="#2dd4bf" opacity=".75"/>
</svg>
'''


def stats(total, p):
    out = []
    for k, (value, label) in enumerate(((total, "contributions this year"), (p["repos"], "public repos"),
                                        (p["stars"], "stars"), (p["followers"], "followers"))):
        x = 125 + 250 * k
        out.append(f'<g class="in" style="animation-delay:{k * .15:.2f}s" text-anchor="middle">'
                   f'<text x="{x}" y="62" fill="#f0fdfa" font-size="34" font-weight="700">{value}</text>'
                   f'<text x="{x}" y="86" fill="#5eead4" font-size="14">{label}</text></g>')
    out.append('<path d="M40 112H960M520 134V300" stroke="#2dd4bf" stroke-opacity=".25"/>'
               '<g fill="#f0fdfa" font-size="16" font-weight="700"><text x="40" y="150">TOP LANGUAGES</text>'
               '<text x="560" y="150">RECENTLY UPDATED</text></g>')
    size = sum(s for _, s, _ in p["langs"]) or 1
    for k, (name, s, color) in enumerate(p["langs"]):
        y = 180 + 27 * k
        pct = 100 * s / size
        out.append(f'<text x="40" y="{y}" fill="#cbd5e1" font-size="14">{escape(clip(name, 16))}</text>'
                   f'<rect x="170" y="{y - 9}" width="260" height="8" rx="4" fill="#123842"/>'
                   f'<rect class="grow" x="170" y="{y - 9}" width="{max(2.6 * pct, 4):.0f}" height="8" rx="4" fill="{escape(color)}"/>'
                   f'<text x="490" y="{y}" fill="#94a3b8" font-size="13" text-anchor="end">{pct:.1f}%</text>')
    for k, (name, day) in enumerate(p["recent"]):
        y = 184 + 33 * k
        out.append(f'<g class="in" style="animation-delay:{.3 + k * .15:.2f}s"><circle cx="566" cy="{y - 5}" r="4" fill="#2dd4bf"/>'
                   f'<text x="584" y="{y}" fill="#cbd5e1" font-size="15">{escape(clip(name, 32))}</text>'
                   f'<text x="960" y="{y}" fill="#94a3b8" font-size="13" text-anchor="end">{day}</text></g>')
    return card(320, "".join(out))


def demo():
    rng = random.Random(7)
    weeks = []
    for i in range(53):
        busy = 0.8 if i < 8 or i > 42 or 24 < i < 34 else 0.15
        weeks.append([rng.randint(1, 7) if rng.random() < busy else 0 for _ in range(7)])
    return sum(map(sum, weeks)), weeks


def draw(user, total, weeks):
    rng = random.Random(42)  # same sky every day, only the city changes
    W, H = 1000, 620
    a, b = 15, 7.5                 # half width / half height of one ground tile
    ox, oy = 50 + 7 * a, 150       # screen position of the back corner
    peak = max((c for w in weeks for c in w), default=0) or 1

    def pt(i, j, z=0):             # i = week, j = day, z = height
        return (ox + (i - j) * a, oy + (i + j) * b - z)

    def poly(points, fill, extra=""):
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
        return f'<polygon points="{p}" fill="{fill}"{extra}/>'

    n = len(weeks)
    sky = []
    for _ in range(110):
        sky.append(f'<circle class="star" cx="{rng.uniform(0, W):.0f}" cy="{rng.uniform(5, H - 40):.0f}" '
                   f'r="{rng.uniform(.5, 1.5):.1f}" style="animation-delay:-{rng.uniform(0, 4):.1f}s"/>')

    # thick floating platform
    d = 18
    ground = [
        poly([pt(0, 7), pt(n, 7), pt(n, 7, -d), pt(0, 7, -d)], "#0b2a33"),
        poly([pt(n, 0), pt(n, 7), pt(n, 7, -d), pt(n, 0, -d)], "#071c24"),
        poly([pt(0, 0), pt(n, 0), pt(n, 7), pt(0, 7)], "#10323c"),
    ]

    city, seen_peak = [], False
    cells = [(i, j) for i in range(n) for j in range(len(weeks[i]))]
    for i, j in sorted(cells, key=lambda c: (c[0] + c[1], c[0])):  # back to front
        count = weeks[i][j]
        m = .12
        i0, i1, j0, j1 = i + m, i + 1 - m, j + m, j + 1 - m
        if not count:
            city.append(poly([pt(i0, j0), pt(i1, j0), pt(i1, j1), pt(i0, j1)], "#17444f"))
            continue
        h = 14 + 100 * (count / peak) ** 0.7
        g = [f'<g class="rise" style="animation-delay:{i * .03:.2f}s">',
             poly([pt(i0, j1), pt(i1, j1), pt(i1, j1, h), pt(i0, j1, h)], "#1b5866"),
             poly([pt(i1, j0), pt(i1, j1), pt(i1, j1, h), pt(i1, j0, h)], "#0e3440"),
             poly([pt(i0, j0, h), pt(i1, j0, h), pt(i1, j1, h), pt(i0, j1, h)],
                  "#5eead4" if h > 60 else "#2dd4bf")]
        z = 5
        while z + 7 < h:
            for left in (True, False):
                if rng.random() < .3:
                    continue
                u = rng.choice((.18, .56))
                if left:
                    p, q = (i0 + u * .76, j1), (i0 + (u + .26) * .76, j1)
                else:
                    p, q = (i1, j0 + u * .76), (i1, j0 + (u + .26) * .76)
                blink = (f' class="blink" style="animation-delay:-{rng.uniform(0, 9):.1f}s"'
                         if rng.random() < .2 else "")
                g.append(poly([pt(*p, z), pt(*q, z), pt(*q, z + 4), pt(*p, z + 4)],
                              "#fde68a" if left else "#f5c542", blink))
            z += 10
        if count == peak and not seen_peak:
            seen_peak = True
            x, y = pt(i + .5, j + .5, h)
            g.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{y - 20:.1f}" stroke="#94a3b8"/>'
                     f'<circle class="beacon" cx="{x:.1f}" cy="{y - 21:.1f}" r="3" fill="#fb7185"/>')
        g.append("</g>")
        city.append("".join(g))

    # cars driving along the front edge
    (x0, y0), (x1, y1) = pt(0, 7.25), pt(n, 7.25)
    cars = "".join(
        f'<circle r="3" fill="{c}"><animateMotion dur="{t}s" begin="-{s}s" repeatCount="indefinite" '
        f'path="M{x0:.0f} {y0:.0f}L{x1:.0f} {y1:.0f}"/></circle>'
        for c, t, s in (("#fde68a", 18, 0), ("#fb7185", 25, 8), ("#99f6e4", 21, 15), ("#fde68a", 30, 22)))

    active = sum(1 for w in weeks for c in w if c)
    updated = datetime.date.today().isoformat()

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI, Helvetica, Arial, sans-serif">
<style>
.star{{fill:#e2fdf8;animation:twinkle 4s ease-in-out infinite}}
.blink{{animation:blink 9s steps(1) infinite}}
.beacon{{animation:blink2 1.4s steps(1) infinite}}
.rise{{animation:rise .9s cubic-bezier(.2,.8,.3,1.2) backwards}}
.shoot{{opacity:0;animation:shoot 8s ease-in infinite}}
@keyframes twinkle{{50%{{opacity:.15}}}}
@keyframes blink{{60%{{opacity:.12}}80%{{opacity:1}}}}
@keyframes blink2{{50%{{opacity:.15}}}}
@keyframes rise{{from{{opacity:0;transform:translateY(-40px)}}}}
@keyframes shoot{{0%{{opacity:0;transform:translate(0,0)}}3%{{opacity:1}}14%,100%{{opacity:0;transform:translate(-220px,90px)}}}}
</style>
<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#020b14"/><stop offset="1" stop-color="#0f4c4a"/></linearGradient>
<mask id="crescent"><circle cx="900" cy="80" r="34" fill="#fff"/><circle cx="886" cy="71" r="30" fill="#000"/></mask>
</defs>
<rect width="{W}" height="{H}" rx="18" fill="url(#sky)"/>
{"".join(sky)}
<circle cx="900" cy="80" r="34" fill="#fef3c7" mask="url(#crescent)"/>
<line class="shoot" x1="720" y1="50" x2="750" y2="38" stroke="#fff" stroke-width="2" stroke-linecap="round"/>
{"".join(ground)}
{"".join(city)}
{cars}
<text x="32" y="{H - 82}" fill="#ccfbf1" font-size="44" font-weight="700">{total}</text>
<text x="32" y="{H - 56}" fill="#5eead4" font-size="15">contributions in the last year · {active} active days</text>
<text x="32" y="{H - 28}" fill="#5eead4" font-size="12" opacity=".8">@{escape(user)} · updated {updated}</text>
</svg>
'''


if __name__ == "__main__":
    user = os.environ.get("GH_USER", "dali-code1")
    if "--demo" in sys.argv:  # sample numbers, only for trying it on your computer
        total, weeks = demo()
        p = {"name": "Muhammad Ali Maraghni Daoudi", "bio": "IT Student & Software Builder",
             "location": "El Haouaria, Nabeul, Tunisia", "repos": 14, "stars": 6, "followers": 11,
             "langs": [("TypeScript", 60, "#3178c6"), ("HTML", 18, "#e34c26"), ("CSS", 12, "#663399"), ("PLpgSQL", 10, "#336790")],
             "recent": [("WeFlix", "2026-12-21"), ("StageLink", "2026-12-14"), ("api-gateway-kong-keycloak", "2026-09-20")]}
    else:
        total, weeks, p = fetch(user, os.environ["GITHUB_TOKEN"])
    for name, svg in (("header.svg", header(p)), ("stats.svg", stats(total, p)), ("city.svg", draw(user, total, weeks))):
        with open(name, "w", encoding="utf-8") as f:
            f.write(svg)
    print(f"done: {total} contributions")

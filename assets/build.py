"""Generate every SVG in this folder: python assets/build.py (needs network once, for the tech icons)."""
import math, os, random, re, urllib.request

OUT = os.path.dirname(os.path.abspath(__file__))
FONT = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
THEMES = {
    "light": dict(card="#f6f8fa", line="#d1d9e0", fg="#1f2328", sub="#59636e", dot=1.0),
    "dark": dict(card="#0f141b", line="#2a313c", fg="#f0f6fc", sub="#9198a1", dot=1.0),
}
N = 480          # dots
SLOT = 6         # seconds per project = one full turn, so every image shows the same angle at the same moment
STEPS = 20       # baked frames per turn


def text(x, y, s, size, fill, weight=400, anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{s}</text>'


def svg(w, h, label, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}" role="img" aria-label="{label}">{body}</svg>'


def save(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


# ---------- 3D line models, y up, roughly -1..1 ----------
def ring(cx, cy, cz, r, axis="z", n=40, a0=0, a1=2 * math.pi):
    pts = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        c, s = r * math.cos(a), r * math.sin(a)
        pts.append({"z": (cx + c, cy + s, cz), "y": (cx + c, cy, cz + s)}[axis])
    return pts


def flat(points, z, close=True):
    p = [(x, y, z) for x, y in points]
    return p + p[:1] if close else p


def rect(x0, y0, x1, y1, z):
    return flat([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z)


def extrude(points, d):
    return [flat(points, d), flat(points, -d)] + [[(x, y, d), (x, y, -d)] for x, y in points]


def drone():
    out = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            for dy in (0, .1):
                out.append([(sx * .2, dy, sz * .2), (sx * .85, dy + .05, sz * .85)])
            out += [ring(sx * .85, .25, sz * .85, r, "y") for r in (.5, .34)]
            out += [[(sx * .85, .05, sz * .85), (sx * .85, .25, sz * .85)], [(sx * .85 - .48, .25, sz * .85), (sx * .85 + .48, .25, sz * .85)]]
            out.append([(sx * .25, 0, sz * .25), (sx * .4, -.5, sz * .4)])
    out += [ring(0, y, 0, .32, "y") for y in (-.08, .05, .18)]
    for sx in (-1, 1):
        out.append([(sx * .4, -.5, -.55), (sx * .4, -.5, .55)])
    return out


def house():
    body = [(-.75, -.9), (.75, -.9), (.75, .15), (-.75, .15)]
    out = extrude(body, .55)
    for z in (.68, -.68):
        out.append([(-1, .1, z), (0, 1, z), (1, .1, z)])
    out += [[(x, y, -.68), (x, y, .68)] for x, y in ((-1, .1), (0, 1), (1, .1), (-.5, .55), (.5, .55))]
    out += [flat([(-.2, -.9), (-.2, -.25), (.2, -.25), (.2, -.9)], .55, False), ring(0, .4, .55, .17)]
    return out


def belt():
    out = []
    for y in (-.4, .4):
        out.append([(1.3 * math.cos(a), y, .92 * math.sin(a))
                    for a in [2 * math.pi * i / 64 for i in range(65)]])
    for i in range(16):
        a = 2 * math.pi * i / 16
        x, z = 1.3 * math.cos(a), .92 * math.sin(a)
        out.append([(x, -.4, z), (x, .4, z)])
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 2
        cx, cz = 1.33 * math.cos(a), .95 * math.sin(a)
        tx, tz = -math.sin(a), math.cos(a)
        for r in (.2, .1):
            out.append([(cx + r * math.cos(t) * tx, r * math.sin(t), cz + r * math.cos(t) * tz)
                        for t in [2 * math.pi * i / 24 for i in range(25)]])
    for z in (.92, 1.08):
        out.append(flat([(-.32, -.42), (.32, -.42), (.32, .42), (-.32, .42)], z))
    for x, y in ((-.32, -.42), (.32, -.42), (.32, .42), (-.32, .42)):
        out.append([(x, y, .92), (x, y, 1.08)])
    return out


def sound():
    out = []
    for i, h in enumerate((.3, .62, .95, .5, .8, .42, .2)):
        x = -1.05 + i * .35
        for k in range(6):
            a = k * math.pi / 3
            out.append([(x + .085 * math.cos(a), -h, .085 * math.sin(a)), (x + .085 * math.cos(a), h, .085 * math.sin(a))])
    return out


def document():
    page = [(-.75, -1), (.6, -1), (.6, .65), (.25, 1), (-.75, 1)]
    out = extrude(page, .08)
    out.append(flat([(.25, 1), (.25, .65), (.6, .65)], .08, False))
    out += [[(-.52, y, .08), (x, y, .08)] for y, x in ((.6, .05), (.35, .36), (.1, .3), (-.15, .0), (-.4, -.1), (-.65, -.1))]
    for z in (.2, .28):
        out += [ring(.45, -.35, z, .38), ring(.45, -.35, z, .33)]
        out.append([(.72, -.62, z), (1.08, -.98, z)])
    out.append([(.28, -.38, .24), (.41, -.5, .24), (.65, -.2, .24)])
    return out


def bus():
    out = extrude([(-1.25, -.5), (1.25, -.5), (1.25, .5), (1.12, .7), (-1.12, .7), (-1.25, .5)], .48)
    for z in (.48, -.48):
        if z > 0:
            out += [rect(x, .02, x + .4, .48, z) for x in (-1.1, -.62, -.14, .34)] + [rect(.84, -.45, 1.12, .48, z)]
        for x in (-.72, .5):
            out += [ring(x, -.55, z, .24), ring(x, -.55, z, .12)]
    for x in (-1.25, 1.25):
        out.append([(x, 0, -.38), (x, 0, .38), (x, .48, .38), (x, .48, -.38), (x, 0, -.38)])
    return out


def shield():
    half = [(0, 1), (.4, .8), (.82, .72), (.82, .1), (.68, -.35), (.4, -.72), (0, -1)]
    edge = half + [(-x, y) for x, y in half[-2:0:-1]]
    out = [flat(edge, z) for z in (.16, -.16)] + [flat([(x * .84, y * .84) for x, y in edge], z) for z in (.16, -.16)]
    for o in (0, .08, .16):
        out += [[(-.4, 0 - o, z), (-.1, -.3 - o, z), (.42, .34 - o, z)] for z in (.1, -.1)]
    return out


def candles():
    out = []
    for i, (lo, b0, b1, hi) in enumerate([(-.95, -.8, -.4, -.25), (-.75, -.6, -.1, .05), (-.6, -.5, -.22, 0), (-.45, -.3, .3, .45), (-.1, .0, .4, .6), (.1, .3, .85, 1)]):
        x = -1.1 + i * .44
        w = .14
        out += extrude([(x - w, b0), (x + w, b0), (x + w, b1), (x - w, b1)], .14)
        out += [[(x, lo, 0), (x, b0, 0)], [(x, b1, 0), (x, hi, 0)]]
    return out


def dna():
    out, turns = [], 1.6
    for ph in (0, math.pi):
        for dr in (0, .06):
            out.append([((.55 + dr) * math.cos(a), -1.1 + 2.2 * i / 120, (.55 + dr) * math.sin(a)) for i in range(121) for a in [ph + turns * 2 * math.pi * i / 120]])
    for i in range(17):
        y, a = -1.03 + 2.06 * i / 16, turns * 2 * math.pi * (.032 + .936 * i / 16)
        out.append([(.55 * math.cos(a), y, .55 * math.sin(a)), (-.55 * math.cos(a), y, -.55 * math.sin(a))])
    return out


def loop():
    # Closed loop: CAPA -> FMEA -> control plan -> approval, back to CAPA.
    out = []
    for r in (1.0, .88):
        out.append([(r * math.cos(a), r * math.sin(a), 0)
                    for a in [2 * math.pi * i / 72 for i in range(73)]])
    # Arrowhead at the top, pointing along the loop
    out.append([(-.18, 1.18, 0), (.22, .94, 0), (-.1, .78, 0)])
    out.append([(-.18, 1.18, 0), (.05, .94, 0)])
    # Four stage nodes on the ring
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        cx, cy = .94 * math.cos(a), .94 * math.sin(a)
        out.append(ring(cx, cy, 0, .16))
        out.append(ring(cx, cy, 0, .07))
    # Checkmark in the centre: closure approved
    out.append([(-.38, -.02, 0), (-.1, -.34, 0), (.42, .38, 0)])
    out.append([(-.38, .1, 0), (-.1, -.22, 0), (.42, .5, 0)])
    return out


# name, model, camera pitch (degrees), scale, color
SHAPES = [
    ("Multi-Drone Formation Control", drone, 28, 105, "#2f81f7"),
    ("Come Back Home", belt, 20, 118, "#e8871e"),
    ("Tokk", sound, 10, 125, "#f2603c"),
    ("Loop Closer", loop, 14, 118, "#8957e5"),
    ("Stopcast", bus, 9, 118, "#1f9e8f"),
]


def sample(lines, n):
    seg = [(a, b, math.dist(a, b)) for l in lines for a, b in zip(l, l[1:])]
    total, out, k, acc = sum(s[2] for s in seg), [], 0, 0.0
    for i in range(n):
        d = (i + .5) * total / n
        while k < len(seg) - 1 and acc + seg[k][2] < d:
            acc += seg[k][2]; k += 1
        a, b, l = seg[k]
        t = (d - acc) / l if l else 0
        out.append(tuple(p + (q - p) * t for p, q in zip(a, b)))
    return out


def project(p, theta, pitch, cx, cy, scale):
    x, y, z = p
    x, z = x * math.cos(theta) + z * math.sin(theta), z * math.cos(theta) - x * math.sin(theta)
    f = math.radians(pitch)
    y, z = y * math.cos(f) - z * math.sin(f), y * math.sin(f) + z * math.cos(f)
    k = scale * 5 / (5 - z)
    return cx + x * k, cy - y * k


def path(pts):
    return "".join(f"M{x:.0f} {y:.0f}h0" for x, y in pts)


def ease(t):
    return t * t * (3 - 2 * t)


rnd = random.Random(7)
CLOUDS = []
for _ in SHAPES:
    c = []
    while len(c) < N:
        p = [rnd.uniform(-1, 1) for _ in range(3)]
        if sum(v * v for v in p) <= 1:
            c.append((p[0] * 1.75, p[1] * 1.35, p[2] * 1.2))
    CLOUDS.append(c)
MODELS = []
for _, fn, *_ in SHAPES:
    pts = sample(fn(), N)
    rnd.shuffle(pts)
    MODELS.append(pts)


def banner(th, cx=965, cy=182):
    frames = []
    for k, (_, _, pitch, scale, _) in enumerate(SHAPES):
        prev, nxt, model = CLOUDS[k - 1], CLOUDS[k], MODELS[k]
        for s in range(STEPS):
            u = s / STEPS
            theta = 2 * math.pi * (u - .5)          # shared by all projects: faces front mid-slot
            a = ease(min(1, u / .2)) if u < .2 else 1 - ease(max(0, (u - .78) / .22))
            src = prev if u < .5 else nxt
            # angle, pitch and scale blend toward neutral values in the cloud so slots join without a jump
            pc, sc = 12 + (pitch - 12) * a, 115 + (scale - 115) * a
            frames.append([project(tuple(c + (m - c) * a for c, m in zip(cp, mp)), theta, pc, cx, cy, sc) for cp, mp in zip(src, model)])
    frames.append(frames[0])
    dur = SLOT * len(SHAPES)
    timing = f'dur="{dur}s" begin="-{SLOT * .4:.1f}s" repeatCount="indefinite"'
    colors = [s[4] for s in SHAPES]
    kt, kv = [], []
    for i, c in enumerate(colors):
        kt += [(i + .1) / len(colors), (i + .88) / len(colors)]
        kv += [c, c]
    kt, kv = [0] + kt + [1], [colors[0]] + kv + [colors[0]]
    col = f'<animate attributeName="stroke" values="{";".join(kv)}" keyTimes="{";".join(f"{t:.4f}" for t in kt)}" {timing}/>'
    cut = N * 2 // 3
    moving = ""
    for lo, hi, w, op in ((0, cut, 4.4, 1), (cut, N, 3.2, .65)):
        vals = ";".join(path(f[lo:hi]) for f in frames)
        moving += f'<path fill="none" stroke="{colors[0]}" stroke-width="{w}" stroke-linecap="round" opacity="{op}" d="{path(frames[STEPS // 2][lo:hi])}"><animate attributeName="d" values="{vals}" {timing}/>{col}</path>'
    n = len(SHAPES)
    for i, (name, *_ , c) in enumerate(SHAPES):
        t = [0, (i + .08) / n, (i + .2) / n, (i + .8) / n, (i + .92) / n, 1]
        moving += f'<g opacity="0">{text(cx, 372, name, 21, th["sub"], 600, "middle")}<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{";".join(f"{v:.4f}" for v in t)}" {timing}/></g>'
    still_pts = [project(p, .5, SHAPES[0][2], cx, cy, SHAPES[0][3]) for p in MODELS[0]]
    still = f'<path fill="none" stroke="{colors[0]}" stroke-width="4" stroke-linecap="round" d="{path(still_pts)}"/>' + text(cx, 372, SHAPES[0][0], 21, th["sub"], 600, "middle")
    return svg(1280, 400, "Kim Subin", '<style>.s{display:none}@media (prefers-reduced-motion:reduce){.m{display:none}.s{display:inline}}</style>'
        + f'<rect x=".5" y=".5" width="1279" height="399" rx="24" fill="{th["card"]}" stroke="{th["line"]}"/><g class="m">{moving}</g><g class="s">{still}</g>'
        + text(72, 212, "Kim Subin", 76, th["fg"], 700, "start", ' letter-spacing="-2"')
        + text(76, 258, "Dongguk University · Computer and AI", 22, th["sub"]))


# ---------- highlight tiles ----------
HIGHLIGHTS = [
    ("drone", 0, "6 drones", "Multi-Drone Formation", "Indoor swap, zero collisions in sim"),
    ("belt", 1, "8 motors", "Come Back Home", "Haptic belt that guides rescuers out"),
    ("tokk", 2, "10 / 10", "Tokk", "Real-microphone tests passed"),
    ("loop", 3, "Codegeist", "Loop Closer", "FMEA stays current in Jira"),
]


def tile(th, idx, big, name, desc):
    _, _, pitch, scale, color = SHAPES[idx]
    pts = [project(p, -.5, pitch, 516, 110, scale * .58) for p in MODELS[idx]]
    return svg(640, 220, f"{name}: {big}. {desc}", f'<rect x=".5" y=".5" width="639" height="219" rx="20" fill="{th["card"]}" stroke="{th["line"]}"/>'
        f'<path fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" d="{path(pts)}"/>'
        + text(36, 92, big, 54, th["fg"], 700, "start", ' letter-spacing="-1.5"') + text(38, 142, name, 27, color, 600) + text(38, 180, desc, 23, th["sub"]))


# ---------- timeline: name, start, end (months since 2025-11; None = ongoing), state ----------
TIMELINE = [
    ("Multi-Drone Formation", 10, None, "active"),
    ("Come Back Home", 10, None, "active"),
    ("Tokk", 12, 13, "live"),
    ("Loop Closer", 13, None, "active"),
    ("Stopcast", 13, None, "live"),
]
STATE = {"active": ("#2f81f7", "In progress"), "live": ("#2da44e", "Released"), "done": ("#7d8590", "Completed")}


def timeline(th):
    x0, mw, y0, rh = 290, 67, 108, 34
    h = y0 + rh * len(TIMELINE) + 24
    b = f'<rect x=".5" y=".5" width="1279" height="{h-1}" rx="24" fill="{th["card"]}" stroke="{th["line"]}"/>'
    b += '<defs><linearGradient id="g"><stop offset=".55" stop-color="#2f81f7"/><stop offset="1" stop-color="#2f81f7" stop-opacity=".15"/></linearGradient></defs>'
    x = 40
    for c, label in STATE.values():
        b += f'<circle cx="{x+6}" cy="38" r="6" fill="{c}"/>' + text(x + 20, 44, label, 18, th["sub"])
        x += 140
    for m in range(15):
        gx = x0 + m * mw
        if m < 14:
            lab = "Nov Dec Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[m]
            b += text(gx + mw / 2, 92, lab, 16, th["sub"], 400, "middle")
            if m in (0, 2):
                b += text(gx + mw / 2, 66, "2025" if m == 0 else "2026", 16, th["fg"], 600, "middle")
        b += f'<path d="M{gx} {y0}V{h-20}" stroke="{th["line"]}" opacity=".6"/>'
    for i, (name, s, e, st) in enumerate(TIMELINE):
        y = y0 + i * rh
        b += text(x0 - 22, y + 23, name, 19, th["fg"], 400, "end")
        w = ((e or 14) - s) * mw - 8
        b += f'<rect x="{x0+s*mw+4}" y="{y+8}" width="{w}" height="18" rx="9" fill="{"url(#g)" if e is None else STATE[st][0]}"' + (' opacity=".75"' if st == "done" else "") + '/>'
        if e is None:
            b += f'<circle cx="{x0+s*mw+13}" cy="{y+17}" r="4" fill="#fff"><animate attributeName="opacity" values="1;.25;1" dur="2s" repeatCount="indefinite"/></circle>'
    return svg(1280, h, "Project timeline, November 2025 to December 2026", b)


# ---------- tech stack ----------
STACK = [
    ("Languages", [("Python", "python", "#3776AB"), ("C / C++", "cplusplus", "#00599C"), ("TypeScript", "typescript", "#3178C6"), ("Java", "openjdk", "#E76F00")]),
    ("Backend &amp; app", [("Node.js", "nodedotjs", "#5FA04E"), ("FastAPI", "fastapi", "#009688"), ("Android", "android", "#34A853")]),
    ("Embedded &amp; robotics", [("STM32", "stmicroelectronics", "#2f81f7"), ("ESP32", "espressif", "#E7352C"), ("ArduPilot", None, "#e8871e"), ("Gazebo", None, "#FF6600")]),
    ("AI &amp; tools", [("Claude Code", "claude", "#D97757"), ("Kiro", None, "#8957e5"), ("Git", "git", "#F05032")]),
]


def icon(slug):
    with urllib.request.urlopen(f"https://cdn.jsdelivr.net/npm/simple-icons@15/icons/{slug}.svg") as r:
        return re.search(r' d="([^"]+)"', r.read().decode()).group(1)


ICONS = {s: icon(s) for _, items in STACK for _, s, _ in items if s}


def stack(th):
    h = 40 + 84 * len(STACK)
    b = f'<rect x=".5" y=".5" width="1279" height="{h-1}" rx="24" fill="{th["card"]}" stroke="{th["line"]}"/>'
    for r, (group, items) in enumerate(STACK):
        y = 34 + r * 84
        b += text(44, y + 35, group, 22, th["sub"], 600)
        for c, (name, slug, color) in enumerate(items):
            x = 320 + c * 230
            b += f'<rect x="{x}" y="{y}" width="214" height="56" rx="14" fill="none" stroke="{th["line"]}"/>'
            b += f'<path transform="translate({x+18} {y+16})" fill="{color}" d="{ICONS[slug]}"/>' if slug else f'<circle cx="{x+30}" cy="{y+28}" r="9" fill="{color}"/>'
            b += text(x + 56, y + 35, name, 21, th["fg"], 500)
    return svg(1280, h, "Tech stack", b)


for mode, th in THEMES.items():
    save(f"profile-banner-{mode}.svg", banner(th))
    save(f"project-timeline-{mode}.svg", timeline(th))
    save(f"stack-{mode}.svg", stack(th))
    for f, idx, big, name, desc in HIGHLIGHTS:
        save(f"highlight-{f}-{mode}.svg", tile(th, idx, big, name, desc))
for st, (c, label) in STATE.items():
    w = 34 + len(label) * 8
    save(f"status-{st}.svg", svg(w, 24, label, f'<rect x=".5" y=".5" width="{w-1}" height="23" rx="11.5" fill="{c}" fill-opacity=".14" stroke="{c}" stroke-opacity=".5"/><circle cx="14" cy="12" r="4" fill="{c}"/>' + text(25, 16.5, label, 13, c, 600)))

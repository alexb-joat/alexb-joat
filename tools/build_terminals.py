#!/usr/bin/env python3
"""The pictures in the profile README: three terminals at the top (Linux, macOS, Windows) and
one small terminal at the top of each drop-down section.

Each top window types a short session after the one before. Each ends with someone trying to
erase the system, an angry pixel face, and a face in nerd glasses with the line
"Use the code and agents with caution". Plays once, then holds; the faces keep moving
(the nerd's glasses slip, a glove pushes them back up). Each section picture builds itself
out of blank space, holds about 10 s, goes blank and builds again: browsers start an image's
animation at page load, not when its drop-down opens, so a one-time build would be over unseen.

    python3 tools/build_terminals.py            # versions read live from PyPI and Firefox Add-ons
    python3 tools/build_terminals.py --offline  # versions from the last run (tools/versions.json)

Writes assets/terminals.svg and assets/<section>.svg (animated), each with a -still.svg twin
(the last frame, for people who turn motion off; the animated files also hold their last frame
under prefers-reduced-motion). Same versions in, same bytes out, so the daily workflow
(.github/workflows/versions.yml) commits only when a release changed a version.
Network calls: pypi.org/pypi/<name>/json for three packages and one addons.mozilla.org API
request; nothing else. Standard library only.

The faces are drawn here cell by cell; they are not copies of any emoji artwork.
The route study numbers (205/315, 116/315) come from
https://github.com/alexb-joat/trioditis/blob/main/docs/route-accuracy.md
"""
import html
import json
import math
import re
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
CACHE = HERE / "versions.json"
OUT = HERE.parent / "assets"
VERSION = re.compile(r"\d+(\.\d+){1,3}([.-]?(a|b|rc|dev|post)\d+)?")
SANS = 'system-ui,-apple-system,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif'
MONO = '"DejaVu Sans Mono",Menlo,Consolas,"Liberation Mono",ui-monospace,monospace'
esc = html.escape

W, WIN_W, OFFSETS, OVERLAP = 846, 700, (10, 73, 136), 18
SIZE, LH = 13, 20
CW = .602 * SIZE                      # DejaVu Sans Mono advance; textLength pins it for other fonts
PAD_X, PAD_TOP, PAD_BOTTOM = 18, 12, 24
CELL, GRID = 2, 24
FACE = CELL * GRID                    # 48 px
FACE_ROW = FACE + 8
MAX_COLS = int((WIN_W - 2 * PAD_X) / CW)
CAUTION = "Use the code and agents with caution"
TYPE_S = .03                          # seconds per typed character

OS = {
    "linux": dict(chrome=38, title="alex@novi-sad: ~", bg="#300a24", ink="#f4f1f3", dim="#c2b0bd", err="#ff8a8a",
                  ok="#8ae234", blue="#82aee0", accent="#5ee6e6"),
    "mac": dict(chrome=30, title="alex — -zsh — 80×24", bg="#ffffff", ink="#1d1d1f", dim="#62626a", err="#c4162a",
                accent="#0a64d6", track="#e6e6eb", kw="#8e8e96"),
    "win": dict(chrome=32, title="Windows PowerShell", bg="#012456", ink="#eeedf0", dim="#b3c4de", err="#ff7a7a",
                errbg="#000000", accent="#f9f1a5"),
}
LP = [("alex@novi-sad", "ok", 1), (":", "ink", 0), ("~", "blue", 1), ("$ ", "ink", 0)]
MP = [("alex@mbp ~ % ", "ink", 0)]
WP = [("PS C:\\Users\\alex> ", "ink", 0)]


def fetch(url, read):
    try:
        with urllib.request.urlopen(url, timeout=15) as r:
            value = read(json.load(r))
    except Exception as e:  # network, HTTP status, JSON shape: all mean "no trustworthy version"
        sys.exit(f"build_terminals: could not read a version from {url}: {e}\n"
                 f"Nothing was written. Try again later, or build from the last versions with --offline.")
    if not isinstance(value, str) or not VERSION.fullmatch(value):
        sys.exit(f"build_terminals: {url} returned {value!r}, which doesn't look like a version.\n"
                 f"Nothing was written; check the package page by hand.")
    return value


def versions(offline):
    if offline:
        return json.loads(CACHE.read_text())
    v = {p: fetch(f"https://pypi.org/pypi/{p}/json", lambda d: d["info"]["version"])
         for p in ("trioditis", "lunete", "ninshubur")}
    v["euboulia"] = fetch("https://addons.mozilla.org/api/v5/addons/addon/euboulia/",
                          lambda d: d["current_version"]["version"])
    CACHE.write_text(json.dumps(v, indent=1) + "\n")
    return v


def sessions(v):
    def tool(name, desc, last=False):
        return [(f"{name:<11}", "accent", 1), (f"{v[name]:<7}", "dim", 0), (desc if last else f"{desc:<24}", "ink", 0)]
    return [
        ("linux", [
            ("cmd", LP, "alex --whoami"),
            ("out", [("Alex Bubnov", "ink", 1), (" · AI engineer, LLM evaluation · Novi Sad, Serbia (CET)", "ink", 0)]),
            ("out", [("I build LLM systems and the evals that prove whether they work.", "ink", 0)]),
            ("out", [("start here: ", "dim", 0), ("pipx install trioditis", "accent", 1), ("   # an LLM router", "dim", 0)]),
            ("cmd", LP, "sudo rm -rf / --no-preserve-root"),
            ("angry", [("alex is not in the sudoers file.  This incident will be reported.", "err", 0)]),
            ("nerd", [(CAUTION, "ink", 1)]),
        ]),
        ("mac", [
            ("cmd", MP, "alex --measured"),
            ("out", [("# does the router send each prompt to the right route? 315 held-out prompts", "dim", 0)]),
            ("out", [("router          205/315   65%  ", "ink", 0), ("BAR", 21, 205 / 315, "accent"),
                     ("  95% interval 60–70%", "dim", 0)]),
            ("out", [("keywords only   116/315   37%  ", "ink", 0), ("BAR", 21, 116 / 315, "kw")]),
            ("cmd", MP, "sudo rm -rf /"),
            ("angry", [("rm: /: Operation not permitted", "err", 0)]),
            ("nerd", [(CAUTION, "ink", 1)]),
        ]),
        ("win", [
            ("cmd", WP, "alex --built-in-the-open"),
            ("out", tool("trioditis", "LLM router") + tool("lunete", "live view of agent work", True)),
            ("out", tool("euboulia", "browser model picker") + tool("ninshubur", "policy-first crawler", True)),
            ("cmd", WP, "Remove-Item C:\\Windows\\System32 -Recurse -Force"),
            ("angry", [("Remove-Item : Access to the path 'C:\\Windows\\System32' is denied.", "err", 0)]),
            ("nerd", [(CAUTION, "ink", 1)]),
            ("prompt", WP),
        ]),
    ]


# ------------------------------------------------------------------ pixel faces

def runs(cells):
    """Cells {(x, y)} -> one compact path of horizontal runs, in cell units."""
    out, rows = [], {}
    for x, y in cells:
        rows.setdefault(y, []).append(x)
    for y in sorted(rows):
        xs = sorted(rows[y])
        start = prev = xs[0]
        for x in xs[1:] + [None]:
            if x is not None and x == prev + 1:
                prev = x
                continue
            out.append(f"M{start} {y}h{prev - start + 1}v1h-{prev - start + 1}z")
            if x is not None:
                start = prev = x
    return "".join(out)


def paint(layers):
    """[(colour, cells)] -> paths; later layers win where cells repeat."""
    owner = {}
    for colour, cells in layers:
        for c in cells:
            owner[c] = colour
    by = {}
    for c, colour in owner.items():
        by.setdefault(colour, set()).add(c)
    return "".join(f'<path fill="{col}" d="{runs(cs)}"/>' for col, cs in by.items())


def disc(cx, cy, r, ry=None):
    """Filled ellipse on the grid -> (inside, rim, shade); shade is the lower right, away from the light."""
    ry = ry or r
    inside = {(x, y) for x in range(GRID) for y in range(GRID) if ((x + .5 - cx) / r) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1}
    rim = outline(inside) & inside
    shade = {(x, y) for x, y in inside - rim if ((x + .5 - cx + 2.6) / (r + .2)) ** 2 + ((y + .5 - cy + 2.6) / (ry + .2)) ** 2 > 1}
    return inside, rim, shade


def outline(cells):
    """Cells on the edge of a shape: inside cells next to the outside, plus outside cells next to the shape.
    The ring may leave the grid: the nerd's gloves stick out past the sides and still need their outline."""
    near = lambda x, y: ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
    edge = {c for c in cells if any(n not in cells for n in near(*c))}
    ring = {n for c in cells for n in near(*c) if n not in cells}
    return edge | ring


def ring_of(cells):
    return outline(cells) - set(cells)


def mirror(cells, axis):
    return set(cells) | {(axis - x, y) for x, y in cells}


def stamp(rows, x0, y0, char):
    return {(x0 + i, y0 + j) for j, row in enumerate(rows) for i, ch in enumerate(row) if ch == char}


def angry_face(still):
    # drawn on a 22-cell layout, then moved one cell right and down to sit centred in the 24-cell box
    inside, rim, shade = disc(11, 12.5, 8.6)
    hl = {(6, 7), (7, 7), (6, 8)}
    brows = mirror({(4, 9), (5, 9), (5, 10), (6, 10), (7, 10), (7, 11), (8, 11), (9, 11)}, 21)
    white = mirror({(6, 12), (6, 13)}, 21)
    pupils = mirror({(7, 12), (8, 12), (7, 13), (8, 13)}, 21)
    mouth = mirror({(9, 16), (10, 16), (8, 17), (7, 18)}, 21)
    vein = stamp([".v.v.", "vv.vv", ".....", "vv.vv", ".v.v."], 16, 1, "v")
    inside, rim, shade, hl, brows, white, pupils, mouth, vein = (
        {(x + 1, y + 1) for x, y in s} for s in (inside, rim, shade, hl, brows, white, pupils, mouth, vein))
    base = paint([("#f0532d", inside), ("#c93417", shade), ("#ff9466", hl), ("#5c1408", rim),
                  ("#ffffff", white), ("#1a0b08", brows | pupils | mouth)])
    boil = f'<path class="boil" fill="#b80f24" d="{runs(inside - rim - brows - white - pupils - mouth)}"/>'
    if still:
        boil = ""
    return (f'<g class="shake">{base}{boil}</g>'
            f'<g class="vein"><path fill="#d0102a" d="{runs(vein)}"/></g>')


REST_GLOVE = [      # left glove at rest, arm straight down as if standing at attention: seen edge-on, palm flat
    ".ccc.",        # against him, fingertips curling slightly towards him, thumb on his side; c = cuff
    ".XXX.",
    "XXXXX",
    "XXX.X",
    "XXX.X",
    ".XXX.",
    "..XX.",
]
REST_X, REST_Y = -1, 9   # against the cheeks at mid-height, one cell out past the side of the grid
POINT_GLOVE = [     # the glove that pushes the glasses: index finger up, the rest a fist
    "..X..",
    "..X..",
    ".XXX.",
    "XXXXX",
    "XXXXX",
    ".XXX.",
    ".ccc.",
]


def glove(rows, x0, y0, flip=False):
    """A white cartoon glove: fill, shade on the lower right and in the palm, cuff, dark outline."""
    rows = [r[::-1] for r in rows] if flip else rows
    palm = stamp(rows, x0, y0, "p")
    hand = stamp(rows, x0, y0, "X") | palm
    cuff = stamp(rows, x0, y0, "c")
    shape = hand | cuff
    shade = {(x, y) for x, y in hand if (x + 1, y) not in shape or (x, y + 1) not in shape} | palm
    return paint([("#ffffff", hand), ("#d3d9e4", shade), ("#b9c2d3", cuff), ("#3c4458", ring_of(shape))])


def nerd_face(still):
    # oval face, round glasses, buck teeth, both gloves hanging at his sides at mid-height, fingers down, palms
    # flat against him (the idle pose); in motion the glasses slip a cell and the right glove comes in from the
    # side to push them back up
    inside, rim, shade = disc(12, 8.9, 8.5, 8.6)
    hl = {(7, 2), (8, 2), (6, 3), (7, 3)}
    lens_l = {(x, y) for x in range(GRID) for y in range(GRID) if (x + .5 - 8) ** 2 + (y + .5 - 8.5) ** 2 <= 2.7 ** 2}
    lens = mirror(lens_l, 23)
    frame = ring_of(lens) | mirror({(3, 7), (3, 8), (11, 7), (11, 8)}, 23)
    iris = {(7, 7), (8, 7), (7, 8), (8, 8), (7, 9), (8, 9)}
    iris |= {(x + 8, y) for x, y in iris}
    pupil = {(8, 8), (8, 9), (16, 8), (16, 9)}
    eye_hl = {(7, 7), (15, 7)}
    mouth = mirror({(7, 13), (8, 14), (9, 14), (10, 15), (11, 15)}, 23)
    teeth_l, teeth_r = {(10, 16), (11, 16), (10, 17), (11, 17)}, {(12, 16), (13, 16), (12, 17), (13, 17)}
    teeth_rim = ring_of(teeth_l | teeth_r) - mouth
    base = paint([("#ffcc33", inside), ("#e5a50a", shade), ("#ffe58a", hl), ("#7a4a00", rim),
                  ("#5a3300", mouth | teeth_rim), ("#ffffff", teeth_l), ("#e4e4ea", teeth_r)])
    glasses = paint([("#fffaf0", lens), ("#2d63e0", iris), ("#0d1f5c", pupil), ("#ffffff", eye_hl), ("#17171c", frame)])
    rest_l = glove(REST_GLOVE, REST_X, REST_Y)
    rest_r = glove(REST_GLOVE, 23 - (REST_X + len(REST_GLOVE[0]) - 1), REST_Y, flip=True)
    if still:
        return f'{base}<g>{glasses}</g>{rest_l}{rest_r}'
    point = glove(POINT_GLOVE, 20, REST_Y)   # fingertip at (22, 9); the lift keyframes walk it to the bridge
    spark = paint([("#fff1a0", stamp([".w.", "www", ".w."], 19, 3, "w"))])
    return (f'{base}<g class="slip">{glasses}</g>{rest_l}'
            f'<g class="rest">{rest_r}</g><g class="lift">{point}</g><g class="spark">{spark}</g>')


# ------------------------------------------------------------------ windows

def text(x, y, s, colour, bold=False, family=MONO, size=SIZE, anchor=None, length=True):
    a = ' font-weight="700"' if bold else ""
    a += f' text-anchor="{anchor}"' if anchor else ""
    a += f' textLength="{len(s) * .602 * size:.1f}"' if length and family == MONO else ""
    return (f"<text x=\"{x:.1f}\" y=\"{y:.1f}\" font-family='{family}' font-size=\"{size}\" fill=\"{colour}\""
            f" xml:space=\"preserve\"{a}>{esc(s)}</text>")


def pieces_svg(c, pieces, x0, base, top, col=0):
    out, cols = [], col
    for p in pieces:
        if p[0] == "BAR":
            _, cells, share, key = p
            bx, bw = x0 + cols * CW, cells * CW
            out.append(f'<rect x="{bx:.1f}" y="{top + 5:.1f}" width="{bw:.1f}" height="{LH - 9}" rx="2" fill="{c.get("track", "#ffffff22")}"/>'
                       f'<rect class="bar" x="{bx:.1f}" y="{top + 5:.1f}" width="{bw * share:.1f}" height="{LH - 9}" rx="2" fill="{c[key]}"/>')
            cols += cells
            continue
        s, key, bold = p
        lead = len(s) - len(s.lstrip(" "))
        body = s.strip(" ")
        if body:
            out.append(text(x0 + (cols + lead) * CW, base, body, c[key], bold))
        cols += len(s)
    return "".join(out), cols


def chrome(os_, c, w, h):
    ch = c["chrome"]
    if os_ == "linux":
        r, bar = 12, "#2b2b2b"
        deco = (text(w / 2, 24, c["title"], "#f2f2f2", True, SANS, 13, "middle")
                + f'<circle cx="{w - 22}" cy="19" r="11" fill="#ffffff1f"/>'
                  f'<path d="M{w - 26} 15l8 8m0-8l-8 8M{w - 64} 14h12M{w - 64} 19h12M{w - 64} 24h12" stroke="#f2f2f2" '
                  f'stroke-width="1.6" stroke-linecap="round"/>')
        edge = "#00000080"
    elif os_ == "mac":
        r, bar = 10, "url(#macbar)"
        deco = (f'<path d="M0 {ch + .5}H{w}" stroke="#d1d1d6"/>'
                f'<circle cx="20" cy="15" r="6" fill="#ff5f57" stroke="#e0443e" stroke-width=".6"/>'
                f'<circle cx="40" cy="15" r="6" fill="#febc2e" stroke="#dea123" stroke-width=".6"/>'
                f'<circle cx="60" cy="15" r="6" fill="#28c840" stroke="#1aab29" stroke-width=".6"/>'
                + text(w / 2, 19.5, c["title"], "#4d4d52", True, SANS, 12.5, "middle"))
        edge = "#b8b8bf"
    else:
        r, bar = 8, "#f3f3f3"
        deco = (f'<rect x="12" y="9" width="16" height="14" rx="2.5" fill="#2b5797"/>'
                f'<path d="M15.5 12.5l3.5 3.5-3.5 3.5M20 19.5h4.5" stroke="#fff" stroke-width="1.5" fill="none"/>'
                + text(36, 20.5, c["title"], "#1b1b1b", False, SANS, 12)
                + f'<path d="M{w - 127} 16.5h10M{w - 35} 11.5l10 10m0-10l-10 10" stroke="#1b1b1b" stroke-width="1"/>'
                  f'<rect x="{w - 81}" y="11.5" width="10" height="10" rx="1.5" fill="none" stroke="#1b1b1b"/>')
        edge = "#00000066"
    top = f'<path d="M0 {ch}V{r}A{r} {r} 0 0 1 {r} 0H{w - r}A{r} {r} 0 0 1 {w} {r}V{ch}z" fill="{bar}"/>'
    return (f'<rect width="{w}" height="{h}" rx="{r}" fill="{c["bg"]}" filter="url(#sh)"/>{top}{deco}'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{r}" fill="none" stroke="{edge}"/>')


def row_height(line):
    return line[1] if line[0] == "pic" else FACE_ROW if line[0] in ("angry", "nerd") else LH


# Timing. The top terminals play once (period 0): a part waits for its start with animation-delay.
# The section pictures replay (build_section sets a period): each timed part gets its own keyframes over
# one period, so the whole picture builds, holds, goes blank and builds again, with no script.
REPLAY = {"period": 0.0, "kf": {}}


def _loop(frames, timing):
    """An infinite animation over one replay period, from (seconds, css) keyframes."""
    p = REPLAY["period"]
    body = "".join(f"{100 * s / p:.3f}%{{{css}}}" for s, css in frames)
    name = REPLAY["kf"].setdefault(body, f"rp{len(REPLAY['kf'])}")
    return f"animation:{name} {p:.2f}s {timing} infinite"


def from_t(t):
    """Style for a part hidden until t s (class "ln")."""
    if not REPLAY["period"]:
        return f"animation-delay:{t:.2f}s"
    return _loop([(0, "opacity:0"), (t, "opacity:1"), (REPLAY["period"], "opacity:1")], "steps(1,end)")


def between(t, t_off):
    """Style for a part shown from t to t_off s (a counter's passing number)."""
    if not REPLAY["period"]:
        return f"animation:on 1ms steps(1,end) {t:.2f}s both,off 1ms {t_off:.2f}s both"
    return _loop([(0, "opacity:0"), (t, "opacity:1"), (t_off, "opacity:0"), (REPLAY["period"], "opacity:0")],
                 "steps(1,end)")


def pop_at(t):
    """Style for a part that pops in at t s (class "pop": .3 -> 1.15 -> 1 in .45 s)."""
    if not REPLAY["period"]:
        return f"animation-delay:{t:.2f}s"
    return _loop([(0, "transform:scale(.3)"), (t, "transform:scale(.3)"), (t + .27, "transform:scale(1.15)"),
                  (t + .45, "transform:scale(1)"), (REPLAY["period"], "transform:scale(1)")], "steps(4,end)")


def typing(n, kf, cols, shift, t0, dur, t_enter):
    """Style for the cursor and the cover over a typed command: the cover steps right one column at a time
    from t0, then cursor and cover go at t_enter."""
    if not REPLAY["period"]:
        kf.append(f"@keyframes ty{n}{{to{{transform:translateX({shift:.1f}px)}}}}")
        return f"animation:ty{n} {dur:.2f}s steps({cols},end) {t0:.2f}s both,off 1ms {t_enter:.2f}s both"
    x = f"transform:translateX({shift:.1f}px)"
    return _loop([(0, "transform:none;opacity:1;animation-timing-function:steps(1,end)"),
                  (t0, f"transform:none;opacity:1;animation-timing-function:steps({cols},end)"),
                  (t0 + dur, f"{x};opacity:1;animation-timing-function:steps(1,end)"),
                  (t_enter, f"{x};opacity:0"), (REPLAY["period"], f"{x};opacity:0")], "linear")


def build_window(os_, lines, clock, still, kf):
    c = OS[os_]
    w = WIN_W
    h = c["chrome"] + PAD_TOP + sum(row_height(l) for l in lines) + PAD_BOTTOM
    body, top, x0 = [], c["chrome"] + PAD_TOP, PAD_X
    t = clock + .4
    first = True
    for line in lines:
        kind = line[0]
        rh = row_height(line)
        if kind == "out" and len(line) > 2:
            t += line[2]
        base = top + 14.5 if rh == LH else top + rh / 2 + 4.5
        show = None if first else t
        inner = ""
        if kind == "cmd":
            _, prompt, typed = line
            ptxt, pc = pieces_svg(c, prompt, x0, base, top)
            assert pc + len(typed) <= MAX_COLS, typed
            tx = x0 + pc * CW
            inner = ptxt + text(tx, base, typed, c["ink"])
            t0 = (t if show is not None else clock) + .35
            dur = len(typed) * TYPE_S
            t_enter = t0 + dur + .3
            if not still:
                cover = typing(len(kf), kf, len(typed), len(typed) * CW, t0, dur, t_enter)
                inner += (f'<g clip-path="url(#body-{os_})"><g class="cv" style="{cover}">'
                          f'<rect x="{tx:.1f}" y="{top + 3}" width="{CW:.1f}" height="{LH - 5}" fill="{c["ink"]}"/>'
                          f'<rect x="{tx + CW:.1f}" y="{top}" width="{len(typed) * CW + 6:.1f}" height="{LH}" fill="{c["bg"]}"/></g></g>')
            t = t_enter
            if "rm " in typed or "Remove-Item" in typed:
                t += .55   # the pause before the system answers
        elif kind == "out":
            inner, cols = pieces_svg(c, line[1], x0, base, top)
            assert cols <= MAX_COLS, (cols, line)
            t += .09
        elif kind in ("angry", "nerd"):
            fx, fy = x0, top + (rh - FACE) / 2
            face = angry_face(still) if kind == "angry" else nerd_face(still)
            txt, cols = pieces_svg(c, line[1], x0 + FACE + 12, base, top)
            assert cols * CW + FACE + 12 <= WIN_W - 2 * PAD_X, line
            if os_ == "win" and kind == "angry":
                w_err = cols * CW + 8
                txt = f'<rect x="{x0 + FACE + 8:.1f}" y="{base - 14}" width="{w_err:.1f}" height="19" fill="{c["errbg"]}"/>' + txt
            idle = "" if still else f' style="animation-delay:{t:.2f}s"'   # the faces' own loops start here
            pop = "" if still else f' style="{pop_at(t)}"'
            inner = (f'<g transform="translate({fx:.1f} {fy:.1f})"><g class="pop"{pop}>'
                     f'<g transform="scale({CELL})" shape-rendering="crispEdges" class="idle {kind}"{idle}>'
                     f'{face}</g></g></g>{txt}')
            t += .9 if kind == "angry" else .5
        elif kind == "pic":
            # a drawing under the text lines; it times its own parts from t and says when it is done
            inner, t = line[2](c, x0, top, t, still)
        elif kind == "prompt":
            ptxt, pc = pieces_svg(c, line[1], x0, base, top)
            blink = "" if still else ' class="blink"'
            inner = ptxt + f'<rect{blink} x="{x0 + pc * CW:.1f}" y="{top + 3}" width="{CW:.1f}" height="{LH - 5}" fill="{c["ink"]}"/>'
        if show is not None and not still:
            body.append(f'<g class="ln" style="{from_t(show)}">{inner}</g>')
        else:
            body.append(f"<g>{inner}</g>")
        first = False
        top += rh
    clip = f'<clipPath id="body-{os_}"><rect y="{c["chrome"]}" width="{w}" height="{h - c["chrome"]}"/></clipPath>'
    return h, clip, chrome(os_, c, w, h) + "".join(body), t


# One-shot animations that hold their end (fill both) must not step at the very end:
# Chromium and WebKit can leave a finished animation at progress 0.99999999999989
# (delay + duration in floating point), and steps(n,end) turns that into the step before
# the last, so a line revealed by steps(1,end) stays hidden for good. Firefox lands on 1.
# Hence step-start for the reveal and jump-none for the pop.
CSS = """
.ln{animation:on 1ms steps(1,start) both}
@keyframes on{from{opacity:0}to{opacity:1}}
@keyframes off{to{opacity:0}}
.bar{transform-box:fill-box;transform-origin:0 50%;animation:grow .7s ease-out both;animation-delay:inherit}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
.pop{transform-box:fill-box;transform-origin:50% 50%;animation:pop .45s steps(5,jump-none) both}
@keyframes pop{0%{transform:scale(.3)}60%{transform:scale(1.15)}100%{transform:scale(1)}}
.shake{animation:shake 2.6s steps(1,end) infinite;animation-delay:inherit}
@keyframes shake{0%{transform:none}5%{transform:translateX(1px)}10%{transform:translateX(-1px)}15%{transform:translateX(1px)}20%{transform:translateX(-1px)}25%,100%{transform:none}}
.boil{opacity:0;animation:boil 2.6s ease-in-out infinite;animation-delay:inherit}
@keyframes boil{0%,100%{opacity:0}12%{opacity:.55}40%{opacity:0}}
.vein{transform-box:fill-box;transform-origin:50% 50%;animation:vein 1.3s steps(1,end) infinite;animation-delay:inherit}
@keyframes vein{0%,100%{transform:scale(1)}50%{transform:scale(1.3)}}
.slip{animation:slip 4.8s steps(1,end) infinite;animation-delay:inherit}
@keyframes slip{0%{transform:none}35%{transform:translateY(1px)}66%,100%{transform:none}}
.rest{animation:rest 4.8s steps(1,end) infinite;animation-delay:inherit}
@keyframes rest{0%{opacity:1}50%{opacity:0}86%,100%{opacity:1}}
.lift{opacity:0;animation:lift 4.8s steps(1,end) infinite;animation-delay:inherit}
@keyframes lift{0%{opacity:0;transform:none}50%{opacity:1;transform:none}53%{transform:translate(-3px,1px)}
56%{transform:translate(-6px,2px)}59%{transform:translate(-8px,2px)}62%{transform:translate(-10px,1px)}
66%{transform:translate(-10px,0)}78%{transform:translate(-7px,1px)}82%{opacity:1;transform:translate(-3px,1px)}86%,100%{opacity:0;transform:none}}
.spark{opacity:0;animation:spark 4.8s steps(1,end) infinite;animation-delay:inherit}
@keyframes spark{0%{opacity:0}66%{opacity:1}78%,100%{opacity:0}}
.blink{animation:blink 1.1s steps(1,end) infinite;animation-delay:inherit}
@keyframes blink{50%{opacity:0}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.cv,.boil,.spark,.lift,.tick{display:none}}
"""


def build(v, still):
    kf, clips, wins, y, clock, label = [], [], [], 10, 0.0, []
    for (os_, lines), x in zip(sessions(v), OFFSETS):
        h, clip, g, clock = build_window(os_, lines, clock, still, kf)
        clips.append(clip)
        wins.append(f'<g transform="translate({x} {y})" data-box="{os_}">{g}</g>')
        y += h - OVERLAP
        clock += .3
    H = y + OVERLAP + 12
    label = (f"Alex Bubnov, AI engineer. Three terminals, Linux, macOS and Windows. alex --whoami: I build LLM systems and the evals "
             f"that prove whether they work; start here: pipx install trioditis. alex --measured: the router picks the right route "
             f"for 205 of 315 held-out prompts, 65%, against 116, 37%, with keywords only. alex --built-in-the-open: trioditis "
             f"{v['trioditis']}, lunete {v['lunete']}, euboulia {v['euboulia']}, ninshubur {v['ninshubur']}. In each terminal someone "
             f"tries to erase the system, an angry face refuses, and a smart face says: {CAUTION}.")
    # Faces inherit their start time from the .pop wrapper; children read it through animation-delay:inherit.
    css = "" if still else CSS + "".join(kf)
    return document(W, H, label, css, clips, "".join(wins)), H, clock


def document(w, h, label, css, clips, body):
    defs = ('<defs><filter id="sh" x="-8%" y="-8%" width="116%" height="130%"><feDropShadow dx="0" dy="6" stdDeviation="8" '
            'flood-color="#000" flood-opacity=".32"/></filter><linearGradient id="macbar" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#f0f0f2"/><stop offset="1" stop-color="#e2e2e6"/></linearGradient>'
            + "".join(clips) + "</defs>")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{esc(label)}"><style>{css}</style>{defs}{body}</svg>\n')


# ------------------------------------------------------------------ section pictures
# One small terminal at the top of each README drop-down. Browsers start an image's animation at page
# load, not when its drop-down opens (measured in Chromium, Firefox and WebKit on a page like the profile),
# so a picture that built itself once would already be finished. These replay instead: build, hold
# HOLD s, fade, BLANK s of nothing, build again. Whoever opens a section sees it build within one period.

SEC_W = WIN_W + 20
HOLD, FADE, BLANK = 10.0, .3, .6
LPT = [("alex@novi-sad", "ok", 1), (":", "ink", 0), ("~/trioditis", "blue", 1), ("$ ", "ink", 0)]

GLYPHS = {   # 12 x 12, drawn here; one per tool, after the helper it is named for
    "trioditis": (["X....XX....X", "XX...XX...XX", ".XX..XX..XX.", "..XX.XX.XX..", "...XXXXXX...", "....XXXX....",
                   ".....XX.....", ".....XX.....", ".....XX.....", ".....XX.....", ".....XX.....", "....XXXX...."],
                  {"X": "#5ee6e6"}),                                   # where the road splits three ways
    "lunete": ([".....gg.....", "....gGGg....", ".....gg.....", "....YYYY....", "..YYyyyyYY..", ".YY......YY.",
                "YY........YY", "Y..........Y", "YY........YY", ".YY......YY.", "..YYyyyyYY..", "....YYYY...."],
               {"Y": "#ffcc33", "y": "#e5a50a", "g": "#7fd8ff", "G": "#ffffff"}),   # Yvain's ring
    "euboulia": ([".....XX.....", "XXXXXXXXXXXX", ".X...XX...X.", ".X...XX...X.", "X.X..XX..X.X", "X..X.XX.X..X",
                  "XXXX.XX.XXXX", ".....XX.....", ".....XX.....", ".....XX.....", "...XXXXXX...", "..XXXXXXXX.."],
                 {"X": "#8ae234"}),                                    # scales: deciding well
    "ninshubur": (["............", "XXXXXXXXXXXX", "XX........XX", "X.X......X.X", "X..X....X..X", "X...X..X...X",
                   "X....RR....X", "X...RRRR...X", "X....RR....X", "X..........X", "XXXXXXXXXXXX", "............"],
                  {"X": "#eeedf0", "R": "#ff7a7a"}),                   # the messenger's sealed letter
}
TOOLS = [("trioditis", "LLM router", "PyPI"), ("lunete", "live view of agent work", "PyPI"),
         ("euboulia", "browser model picker", "Firefox Add-ons"), ("ninshubur", "policy-first crawler", "PyPI")]
ICONS = {
    "mail": (["............", "XXXXXXXXXXXX", "XX........XX", "X.X......X.X", "X..X....X..X", "X...X..X...X",
              "X....XX....X", "X..........X", "X..........X", "XXXXXXXXXXXX"], {"X": "#f4f1f3"}),
    "trace": (["..XXXX......", ".X....X.....", "X......X....", "X..r...X....", "X..rr..X....", "X......X....",
               ".X....X.....", "..XXXXXX....", "......XXX...", ".......XXX..", "........XXX.", ".........XX."],
              {"X": "#82aee0", "r": "#ff8a8a"}),
    "crm": (["XXXXXXXXXXXX", "X..........X", "X.........gX", "X........ggX", "X.g.....gg.X", "X.gg...gg..X",
             "X..gg.gg...X", "X...ggg....X", "X....g.....X", "XXXXXXXXXXXX"], {"X": "#c2b0bd", "g": "#8ae234"}),
}


def pixels(rows, palette, x, y, px=3):
    layers = [(colour, stamp(rows, 0, 0, ch)) for ch, colour in palette.items()]
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({px})" shape-rendering="crispEdges">{paint(layers)}</g>'


def appear(t, inner, still, pop=False):
    """Hidden until t, then shown (and popped in, like the faces, when pop is set)."""
    if still:
        return f"<g>{inner}</g>"
    if pop:
        inner = f'<g class="pop" style="{pop_at(t)}">{inner}</g>'
    return f'<g class="ln" style="{from_t(t)}">{inner}</g>'


def waffle(c, x0, top, t, still):
    """315 squares per side, one per held-out prompt, filled where the route was right; rows fill top down."""
    pitch, cell, cols, rows, step = 10, 8, 21, 15, .05
    out = []
    for name, right, colour, gx, note in (("router", 205, c["accent"], x0, "95% interval 60–70%"),
                                          ("keywords only", 116, c["kw"], x0 + 320, "")):
        for r in range(rows):
            fill = stroke = ""
            for k in range(cols):
                x, y = gx + k * pitch, top + r * pitch
                if r * cols + k < right:
                    fill += f"M{x} {y}h{cell}v{cell}h-{cell}z"
                else:
                    stroke += f"M{x + .5} {y + .5}h{cell - 1}v{cell - 1}h-{cell - 1}z"
            row = (f'<path fill="{colour}" d="{fill}"/>' if fill else "") + \
                  (f'<path fill="none" stroke="{c["kw"]}" d="{stroke}"/>' if stroke else "")
            out.append(appear(t + r * step, row, still))
        base = top + rows * pitch + 16
        label = pieces_svg(c, [(f"{name}  ", "ink", 1), (f"{right}/315  {round(100 * right / 315)}%", "ink", 0)], gx, base, 0)[0]
        if note:
            label += pieces_svg(c, [(note, "dim", 0)], gx, base + LH, 0)[0]
        out.append(appear(t + rows * step + .1, label, still))
    return "".join(out), t + rows * step + .3


def cards(v):
    def draw(c, x0, top, t, still):
        w, h, gap = 324, 60, 16
        out = []
        for i, (name, kind, where) in enumerate(TOOLS):
            cx, cy = x0 + (i % 2) * (w + gap), top + 4 + (i // 2) * (h + 12)
            card = (f'<rect x="{cx}" y="{cy}" width="{w}" height="{h}" rx="6" fill="#0b3470" stroke="#3a6cc0"/>'
                    + pixels(*GLYPHS[name], cx + 12, cy + 12)
                    + text(cx + 60, cy + 26, name, c["accent"], True)
                    + text(cx + 60 + (len(name) + 1) * CW, cy + 26, v[name], c["dim"])
                    + text(cx + w - 12, cy + 26, where, c["dim"], size=11, anchor="end")
                    + text(cx + 60, cy + 46, kind, c["ink"], size=12))
            out.append(appear(t + i * .22, card, still, pop=True))
        return "".join(out), t + 4 * .22 + .3
    return draw


def tiles(c, x0, top, t, still):
    w, h, gap = 212, 64, 14
    counts = ["0", "125,000", "310,000", "560,000", "820,000", "1,000,000+"]
    out = []
    for i, (icon, first, second) in enumerate((("mail", None, "emails measured"),
                                               ("trace", "gateway bounces", "traced to a cause"),
                                               ("crm", "LLM sorts replies", "a person reviews"))):
        tx, ty, t_i = x0 + i * (w + gap), top + 4, t + i * .3
        tile = (f'<rect x="{tx}" y="{ty}" width="{w}" height="{h}" rx="6" fill="#45163a" stroke="#6e3a62"/>'
                + pixels(*ICONS[icon], tx + 12, ty + 14) + text(tx + 60, ty + 47, second, c["dim"], size=12))
        if first:
            tile += text(tx + 60, ty + 28, first, c["ink"], True)
        elif still:
            tile += text(tx + 60, ty + 28, counts[-1], c["ink"], True)
        else:   # the count runs up, then holds
            for k, n in enumerate(counts):
                on, off = t_i + .3 + k * .12, t_i + .3 + (k + 1) * .12
                if k == len(counts) - 1:
                    tile += f'<g class="ln" style="{from_t(on)}">'
                else:
                    tile += f'<g class="tick" style="{between(on, off)}">'
                tile += f'{text(tx + 60, ty + 28, n, c["ink"], True)}</g>'
        out.append(appear(t_i, tile, still, pop=True))
    return "".join(out), t + 3 * .3 + .8


def section_pics(v):
    """README drop-down -> (window, lines, alt text). The serve lines are what Trioditis's own formatter
    (trioditis/showwork.py, line()) prints for three example requests."""
    return {
        "quick-start": ("linux", [
            ("cmd", LPT, "trioditis serve"),
            ("out", [("INFO:     Uvicorn running on http://127.0.0.1:8787 (Press CTRL+C to quit)", "dim", 0)]),
            ("out", [("14:02:11  code       → local-coder      ollama · local     ", "ink", 0),
                     ("email found, kept local", "ok", 0)], .8),
            ("out", [("14:03:40  reasoning  → gpt              openai · cloud", "ink", 0)], .7),
            ("out", [("14:05:02  quick      → local-general    ollama · local", "ink", 0)], .6),
        ], "A terminal running trioditis serve, an example session. Three requests arrive: code goes to local-coder "
           "on Ollama because an email address was found and kept local; reasoning goes to gpt on OpenAI; quick goes "
           "to local-general on Ollama."),
        "measured": ("mac", [
            ("cmd", MP, "alex --measured --each-prompt"),
            ("out", [("# one square per held-out prompt · filled = routed right · open = missed", "dim", 0)]),
            ("pic", 15 * 10 + 2 * LH + 12, waffle),
        ], "Two grids of 315 squares, one per held-out prompt. Router: 205 filled, 65%, 95% interval 60 to 70%. "
           "Keywords only: 116 filled, 37%."),
        "built": ("win", [
            ("cmd", WP, "alex --built-in-the-open"),
            ("pic", 2 * 60 + 12 + 12, cards(v)),
        ], f"Four cards. trioditis {v['trioditis']}, LLM router, on PyPI. lunete {v['lunete']}, live view of agent work, "
           f"on PyPI. euboulia {v['euboulia']}, browser model picker, on Firefox Add-ons. ninshubur {v['ninshubur']}, "
           f"policy-first crawler, on PyPI."),
        "before": ("linux", [
            ("cmd", LP, "alex --before-this"),
            ("out", [("LeadGet", "accent", 1), (" · a five-person B2B outbound agency · Jan 2025 – Dec 2026", "dim", 0)]),
            ("out", [("Director of Technology (Automation & Integrations)", "ink", 1)]),
            ("pic", 64 + 16, tiles),
        ], "LeadGet, a five-person B2B outbound agency, January 2025 to December 2026, Director of Technology "
           "(Automation and Integrations). Three tiles: over a million emails measured; gateway bounces traced to a "
           "cause; an LLM sorts replies and a person reviews."),
        "limits": ("mac", [
            ("cmd", MP, "alex --known-limits"),
            ("nerd", [("5 known limits, below. Read them before you trust the numbers.", "ink", 1)]),
        ], "The face in nerd glasses pushes them up and says: 5 known limits, below. Read them before you trust the numbers."),
    }


def build_section(os_, lines, label, still):
    """The picture and its period: built by `end`, held HOLD s, faded, blank, then the same again.
    A picture with the nerd replays on a multiple of his 4.8 s loop, so each replay shows the same gesture."""
    h, clip, g, end = build_window(os_, lines, .3, True, [])
    if still:
        return document(SEC_W, h + 32, label, "", [clip], f'<g transform="translate(10 6)">{g}</g>'), end, 0
    period = end + HOLD + FADE + BLANK
    period = 4.8 * math.ceil(period / 4.8) if any(l[0] == "nerd" for l in lines) else math.ceil(period)
    REPLAY.update(period=period, kf={})
    try:
        _, _, g, _ = build_window(os_, lines, .3, False, [])
        rise = _loop([(0, "opacity:0;transform:translateY(8px);animation-timing-function:ease-out"),
                      (.35, "opacity:1;transform:none"),
                      (period - BLANK - FADE, "opacity:1;transform:none;animation-timing-function:ease-in"),
                      (period - BLANK, "opacity:0;transform:none"), (period, "opacity:0;transform:none")], "linear")
        kf = "".join(f"@keyframes {name}{{{body}}}" for body, name in REPLAY["kf"].items())
    finally:
        REPLAY.update(period=0.0, kf={})
    win = f'<g transform="translate(10 6)"><g class="rise" style="{rise}">{g}</g></g>'
    return document(SEC_W, h + 32, label, CSS + kf, [clip], win), end, period


def main():
    v = versions("--offline" in sys.argv)
    svg, H, end = build(v, still=False)
    still, _, _ = build(v, still=True)
    OUT.mkdir(exist_ok=True)
    (OUT / "terminals.svg").write_text(svg)
    (OUT / "terminals-still.svg").write_text(still)
    print(f"versions {v}\nterminals.svg {len(svg):,} B, still {len(still):,} B, {W}x{H}, story ends at {end:.1f} s, "
          f"max {MAX_COLS} columns")
    for name, (os_, lines, label) in section_pics(v).items():
        moving, end, period = build_section(os_, lines, label, still=False)
        held, _, _ = build_section(os_, lines, label, still=True)
        (OUT / f"{name}.svg").write_text(moving)
        (OUT / f"{name}-still.svg").write_text(held)
        print(f"{name}.svg {len(moving):,} B, still {len(held):,} B, built by {end:.1f} s, replays every {period:g} s")


if __name__ == "__main__":
    main()

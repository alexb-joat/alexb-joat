#!/usr/bin/env python3
"""Three terminals for the profile README: Linux, macOS and Windows.

Each window types a short session after the one before. Each ends with someone trying to
erase the system, an angry pixel face, and a smart one with the line
"Use the code and agents with caution". Plays once, then holds; the faces keep moving.

    python3 tools/build_terminals.py            # versions read live from PyPI and Firefox Add-ons
    python3 tools/build_terminals.py --offline  # versions from the last run (tools/versions.json)

Writes assets/terminals.svg (animated) and assets/terminals-still.svg (the last frame, for
people who turn motion off). Same versions in, same bytes out, so the daily workflow
(.github/workflows/versions.yml) commits only when a release changed a version.
Network calls: pypi.org/pypi/<name>/json for three packages and one addons.mozilla.org API
request; nothing else. Standard library only.

The faces are drawn here cell by cell; they are not copies of any emoji artwork.
The route study numbers (205/315, 116/315) come from
https://github.com/alexb-joat/trioditis/blob/main/docs/route-accuracy.md
"""
import html
import json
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
CELL, GRID = 2, 22
FACE = CELL * GRID                    # 44 px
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


def disc(cx, cy, r):
    inside = {(x, y) for x in range(GRID) for y in range(GRID) if (x + .5 - cx) ** 2 + (y + .5 - cy) ** 2 <= r * r}
    rim = {(x, y) for x, y in inside if any(n not in inside for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))}
    shade = {(x, y) for x, y in inside - rim if (x + .5 - cx + 2.6) ** 2 + (y + .5 - cy + 2.6) ** 2 > (r + .2) ** 2}
    return inside, rim, shade


def mirror(cells, axis):
    return set(cells) | {(axis - x, y) for x, y in cells}


def stamp(rows, x0, y0, char):
    return {(x0 + i, y0 + j) for j, row in enumerate(rows) for i, ch in enumerate(row) if ch == char}


def angry_face(still):
    inside, rim, shade = disc(11, 12.5, 8.6)
    hl = {(6, 7), (7, 7), (6, 8)}
    brows = mirror({(4, 9), (5, 9), (5, 10), (6, 10), (7, 10), (7, 11), (8, 11), (9, 11)}, 21)
    white = mirror({(6, 12), (6, 13)}, 21)
    pupils = mirror({(7, 12), (8, 12), (7, 13), (8, 13)}, 21)
    mouth = mirror({(9, 16), (10, 16), (8, 17), (7, 18)}, 21)
    vein = stamp([".v.v.", "vv.vv", ".....", "vv.vv", ".v.v."], 16, 1, "v")
    steam_a = stamp([".ss.", "ssss", ".ss."], 2, 3, "s")
    steam_b = stamp(["ss", "ss"], 0, 0, "s")
    base = paint([("#f0532d", inside), ("#c93417", shade), ("#ff9466", hl), ("#5c1408", rim),
                  ("#ffffff", white), ("#1a0b08", brows | pupils | mouth)])
    boil = f'<path class="boil" fill="#b80f24" d="{runs(inside - rim - brows - white - pupils - mouth)}"/>'
    if still:
        boil = ""
    return (f'<g class="shake">{base}{boil}</g>'
            f'<g class="vein"><path fill="#d0102a" d="{runs(vein)}"/></g>'
            f'<g class="steam"><path fill="#b9bac4" d="{runs(steam_a)}"/></g>'
            f'<g class="steam s2"><path fill="#b9bac4" d="{runs(steam_b)}"/></g>')


def nerd_face(still):
    inside, rim, shade = disc(12, 10, 8.6)
    hl = {(7, 4), (8, 4), (7, 5)}
    lens_frame = mirror({(6, 6), (7, 6), (8, 6), (9, 6), (6, 11), (7, 11), (8, 11), (9, 11),
                         (5, 7), (5, 8), (5, 9), (5, 10), (10, 7), (10, 8), (10, 9), (10, 10), (4, 7), (11, 7)}, 23)
    lens = mirror({(x, y) for x in range(6, 10) for y in range(7, 11)}, 23)
    eyes = {(7, 8), (8, 8), (7, 9), (8, 9), (7, 10), (8, 10), (15, 8), (16, 8), (15, 9), (16, 9), (15, 10), (16, 10)}
    eye_hl = {(7, 8), (15, 8)}
    mouth = mirror({(7, 12), (8, 13), (9, 14), (10, 14), (11, 14), (9, 15), (9, 16), (10, 17), (11, 17)}, 23)
    teeth_l, teeth_r = {(10, 15), (11, 15), (10, 16), (11, 16)}, {(12, 15), (13, 15), (12, 16), (13, 16)}
    finger = {(11, 8), (12, 8), (10, 9), (11, 9), (9, 10), (10, 10), (8, 11), (9, 11), (7, 12), (8, 12), (6, 13), (7, 13)}
    fist = {(x, y) for y, (a, b) in zip(range(14, 20), ((3, 6), (2, 7), (2, 7), (2, 7), (2, 6), (3, 5))) for x in range(a, b + 1)}
    hand = finger | fist
    hand_rim = {(x + dx, y + dy) for x, y in hand for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                if (x + dx, y + dy) not in hand and 0 <= x + dx < GRID and 0 <= y + dy < GRID}
    hand_shade = {(x, y) for x, y in hand if (x + 1, y) not in hand or (x, y + 1) not in hand}
    creases = {(3, 16), (4, 16), (5, 16), (3, 18), (4, 18)}
    spark = stamp([".w.", "wWw", ".w."], 19, 1, "w") | stamp([".w.", "wWw", ".w."], 19, 1, "W")
    base = paint([("#ffcc33", inside), ("#e5a50a", shade), ("#ffe58a", hl), ("#7a4a00", rim),
                  ("#5a3300", mouth), ("#ffffff", teeth_l), ("#e4e4ea", teeth_r)])
    glasses = paint([("#fff4c7", lens), ("#2d63e0", eyes), ("#ffffff", eye_hl), ("#17171c", lens_frame)])
    glove = paint([("#ffffff", hand), ("#d3d9e4", hand_shade | creases), ("#4f586e", hand_rim)])
    glint = "" if still else f'<path class="glint" fill="#ffffff" d="{runs({(6, 7), (14, 7)})}"/>'
    return (f'{base}<g class="push">{glasses}{glint}{glove}</g>'
            f'<g class="spark"><path fill="#fff1a0" d="{runs(spark)}"/></g>')


# ------------------------------------------------------------------ windows

def text(x, y, s, colour, bold=False, family=MONO, size=SIZE, anchor=None, length=True):
    a = ' font-weight="700"' if bold else ""
    a += f' text-anchor="{anchor}"' if anchor else ""
    a += f' textLength="{len(s) * CW:.1f}"' if length and family == MONO else ""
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


def row_height(kind):
    return FACE_ROW if kind in ("angry", "nerd") else LH


def build_window(os_, lines, clock, still, kf):
    c = OS[os_]
    w = WIN_W
    h = c["chrome"] + PAD_TOP + sum(row_height(l[0]) for l in lines) + PAD_BOTTOM
    body, top, x0 = [], c["chrome"] + PAD_TOP, PAD_X
    t = clock + .4
    first = True
    for line in lines:
        kind = line[0]
        rh = row_height(kind)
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
                n = len(kf)
                kf.append(f"@keyframes ty{n}{{to{{transform:translateX({len(typed) * CW:.1f}px)}}}}")
                inner += (f'<g clip-path="url(#body-{os_})"><g class="cv" style="animation:ty{n} {dur:.2f}s steps({len(typed)},end) '
                          f'{t0:.2f}s both,off 1ms {t_enter:.2f}s both">'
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
            idle = "" if still else f' style="animation-delay:{t:.2f}s"'
            inner = (f'<g transform="translate({fx:.1f} {fy:.1f})"><g class="pop"{idle}>'
                     f'<g transform="scale({CELL})" shape-rendering="crispEdges" class="idle {kind}"{idle}>'
                     f'{face}</g></g></g>{txt}')
            t += .9 if kind == "angry" else .5
        elif kind == "prompt":
            ptxt, pc = pieces_svg(c, line[1], x0, base, top)
            blink = "" if still else ' class="blink"'
            inner = ptxt + f'<rect{blink} x="{x0 + pc * CW:.1f}" y="{top + 3}" width="{CW:.1f}" height="{LH - 5}" fill="{c["ink"]}"/>'
        if show is not None and not still:
            body.append(f'<g class="ln" style="animation-delay:{show:.2f}s">{inner}</g>')
        else:
            body.append(f"<g>{inner}</g>")
        first = False
        top += rh
    clip = f'<clipPath id="body-{os_}"><rect y="{c["chrome"]}" width="{w}" height="{h - c["chrome"]}"/></clipPath>'
    return h, clip, chrome(os_, c, w, h) + "".join(body), t


CSS = """
.ln{animation:on 1ms steps(1,end) both}
@keyframes on{from{opacity:0}to{opacity:1}}
@keyframes off{to{opacity:0}}
.bar{transform-box:fill-box;transform-origin:0 50%;animation:grow .7s ease-out both;animation-delay:inherit}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
.pop{transform-box:fill-box;transform-origin:50% 50%;animation:pop .45s steps(4,end) both}
@keyframes pop{0%{transform:scale(.3)}60%{transform:scale(1.15)}100%{transform:scale(1)}}
.shake{animation:shake 2.6s steps(1,end) infinite;animation-delay:inherit}
@keyframes shake{0%{transform:none}5%{transform:translateX(1px)}10%{transform:translateX(-1px)}15%{transform:translateX(1px)}20%{transform:translateX(-1px)}25%,100%{transform:none}}
.boil{opacity:0;animation:boil 2.6s ease-in-out infinite;animation-delay:inherit}
@keyframes boil{0%,100%{opacity:0}12%{opacity:.55}40%{opacity:0}}
.vein{transform-box:fill-box;transform-origin:50% 50%;animation:vein 1.3s steps(1,end) infinite;animation-delay:inherit}
@keyframes vein{0%,100%{transform:scale(1)}50%{transform:scale(1.3)}}
.steam{opacity:0;animation:steam 1.6s steps(4,end) infinite;animation-delay:inherit}
.steam.s2{animation-duration:2.1s}
@keyframes steam{0%{opacity:0;transform:translateY(1px)}20%{opacity:1}80%{opacity:.7}100%{opacity:0;transform:translateY(-3px)}}
.push{animation:push 3.4s steps(1,end) infinite;animation-delay:inherit}
@keyframes push{0%,60%{transform:none}64%,82%{transform:translateY(-1px)}86%,100%{transform:none}}
.glint,.spark{opacity:0;animation:spark 3.4s steps(1,end) infinite;animation-delay:inherit}
@keyframes spark{0%,64%{opacity:0}68%,84%{opacity:1}88%,100%{opacity:0}}
.blink{animation:blink 1.1s steps(1,end) infinite;animation-delay:inherit}
@keyframes blink{50%{opacity:0}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.cv,.boil,.glint{display:none}.steam,.spark{opacity:1}}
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
    css = "" if still else CSS + "".join(kf)
    # Faces inherit their start time from the .pop wrapper; children read it through animation-delay:inherit.
    defs = ('<defs><filter id="sh" x="-8%" y="-8%" width="116%" height="130%"><feDropShadow dx="0" dy="6" stdDeviation="8" '
            'flood-color="#000" flood-opacity=".32"/></filter><linearGradient id="macbar" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#f0f0f2"/><stop offset="1" stop-color="#e2e2e6"/></linearGradient>'
            + "".join(clips) + "</defs>")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="{esc(label)}"><style>{css}</style>{defs}{"".join(wins)}</svg>\n'), H, clock


def main():
    v = versions("--offline" in sys.argv)
    svg, H, end = build(v, still=False)
    still, _, _ = build(v, still=True)
    OUT.mkdir(exist_ok=True)
    (OUT / "terminals.svg").write_text(svg)
    (OUT / "terminals-still.svg").write_text(still)
    print(f"versions {v}\nterminals.svg {len(svg):,} B, still {len(still):,} B, {W}x{H}, story ends at {end:.1f} s, "
          f"max {MAX_COLS} columns")


if __name__ == "__main__":
    main()

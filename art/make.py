"""Draws the profile's animated figures, one per GitHub theme. Usage: python make.py"""
from pathlib import Path

import numpy as np

OUT = Path(__file__).parent
THEMES = {
    "dark": {"ink": "#f1f2f4", "blue": "#7cc4fa", "card": "#0d1117"},
    "light": {"ink": "#1b1e26", "blue": "#1c6fb5", "card": "#ffffff"},
}
EASE = "cubic-bezier(.65,0,.35,1)"


# --- The three things of "What I do", on the site's 320 by 220 stage. ---
def stage(theme, css, body):
    c = THEMES[theme]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 220" fill="none" stroke-linecap="round" stroke-linejoin="round">
<style>.i{{stroke:{c['ink']}}}.u{{stroke:{c['blue']}}}.c{{fill:{c['card']}}}.s{{display:none}}{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.m{{display:none}}.s{{display:inline}}}}</style>
{body}</svg>"""


def agents(theme):
    c, total, css, body = THEMES[theme], 8.0, [], []
    pct = lambda t: f"{100 * t / total:.1f}%"
    hub, end, team = (104, 110), (276, 110), [(190, 44), (190, 110), (190, 176)]
    begin, work = [1.5, 1.7, 1.9], [1.9, 1.2, 2.3]
    link = lambda a, b: f"M{a[0]} {a[1]}C{(a[0] + b[0]) / 2:g} {a[1]} {(a[0] + b[0]) / 2:g} {b[1]} {b[0]} {b[1]}"
    pulses = [(link((18, 110), (84, 110)), .1, .9)]
    for a, s, w in zip(team, begin, work):
        pulses += [(link((124, 110), (a[0] - 19, a[1])), s - .35, .8), (link((a[0] + 19, a[1]), (259, 110)), s + .45 + w, .8)]
    for n, (d, s, dur) in enumerate(pulses):
        css.append(f".p{n}{{stroke-dasharray:22 200;stroke-dashoffset:23;animation:p{n} {total}s infinite}}@keyframes p{n}{{0%,{pct(s)}{{stroke-dashoffset:23;animation-timing-function:{EASE}}}{pct(s + dur * 1.25)},to{{stroke-dashoffset:-101}}}}")
        body.append(f'<path class="i" opacity=".22" stroke-width="1.2" d="{d}"/><path class="u p{n}" pathLength="100" stroke-width="2" d="{d}"/>')
    glow = lambda name, a, b: css.append(f".{name}{{opacity:0;animation:{name} {total}s infinite}}@keyframes {name}{{0%,{pct(a)}{{opacity:0}}{pct(a + .35)},{pct(b)}{{opacity:1}}{pct(b + .5)},to{{opacity:0}}}}")
    glow("h", .9, 2.1), glow("z", 6.0, 7.3)
    square = lambda x, r, rx, name: f'<rect class="c i" stroke-opacity=".5" stroke-width="1.3" x="{x - r}" y="{110 - r}" width="{2 * r}" height="{2 * r}" rx="{rx}"/><rect class="u {name}" fill="{c["blue"]}" fill-opacity=".16" stroke-width="1.5" x="{x - r}" y="{110 - r}" width="{2 * r}" height="{2 * r}" rx="{rx}"/>'
    body.append(square(104, 20, 11, "h") + '<path class="i" opacity=".7" stroke-width="1.4" d="M97 104h14M97 110h14M97 116h14"/>')
    for n, (a, s, w) in enumerate(zip(team, begin, work)):
        s += .45
        css.append(f".r{n}{{stroke-dasharray:100;stroke-dashoffset:100;animation:r{n} {total}s infinite}}@keyframes r{n}{{0%,{pct(s)}{{stroke-dashoffset:100;opacity:1;animation-timing-function:{EASE}}}{pct(s + w)}{{stroke-dashoffset:0;opacity:1}}{pct(s + w + .7)}{{stroke-dashoffset:0;opacity:0}}to{{stroke-dashoffset:100;opacity:0}}}}")
        body.append(f'<circle class="c i" stroke-opacity=".4" stroke-width="1.3" cx="{a[0]}" cy="{a[1]}" r="19"/><circle class="u r{n}" pathLength="100" stroke-width="2" stroke-linecap="butt" transform="rotate(-90 {a[0]} {a[1]})" cx="{a[0]}" cy="{a[1]}" r="19"/><circle fill="{c["ink"]}" opacity=".75" cx="{a[0]}" cy="{a[1]}" r="4"/>')
    body.append(square(276, 17, 9, "z") + '<path class="u z" stroke-width="2" d="M269 110.500l5 5 9.500-11"/>')
    return stage(theme, "".join(css), "".join(body))


def design(theme):
    c = THEMES[theme]
    mess = [(62, 60, -6), (168, 34, 4), (264, 72, -3), (110, 112, 5), (226, 132, 3), (52, 172, -4), (158, 186, 6), (276, 184, -5)]
    tidy = [(160, 38), (92, 110), (160, 110), (228, 110), (58, 182), (126, 182), (194, 182), (262, 182)]
    slot, width = [1, 3, 0, 2, 5, 4, 6, 7], [58] + [46] * 7
    keep = [(0, 1), (0, 2), (0, 3), (1, 4), (1, 5), (2, 5), (2, 6), (3, 6), (3, 7)]
    drop = [(0, 4), (0, 7), (1, 3), (4, 7), (2, 7), (1, 6), (5, 3), (4, 6), (2, 4)]
    times, spline = "0;.14;.36;.79;.98;1", ";".join([".65 0 .35 1"] * 5)

    def wire(a, b, tidied):
        if tidied:
            (ax, ay), (bx, by) = tidy[a], tidy[b]
            m = (ay + by) / 2
            return f"M{ax} {ay + 11}C{ax} {m} {bx} {m} {bx} {by - 11}"
        (ax, ay, _), (bx, by, _) = mess[slot[a]], mess[slot[b]]
        k, m = (by - ay) * .25, (ay + by) / 2
        return f"M{ax} {ay}C{ax + k:g} {m:g} {bx - k:g} {m:g} {bx} {by}"

    # One clock for all of it: a browser may pause CSS and SMIL apart, and the wires would leave the boxes.
    def animate(values, times=times, tag='animate attributeName="d"'):
        return f'<{tag} dur="10s" repeatCount="indefinite" calcMode="spline" keyTimes="{times}" keySplines="{spline}" values="{";".join(values)}"/>'

    there_and_back = lambda u, v: (u, u, v, v, u, u)
    fade = lambda u, v, times: animate(there_and_back(u, v), times, 'animate attributeName="opacity"')
    turn_to = lambda kind, u, v: animate(there_and_back(u, v), tag=f'animateTransform attributeName="transform" type="{kind}"')

    moving, resting = [], []
    for group in (drop, keep):
        for a, b in group:
            u, v = wire(a, b, False), wire(a, b, True)
            gone = fade("1", "0", "0;.14;.27;.86;.98;1") if group is drop else ""
            moving.append(f'<path class="i" stroke-opacity=".3" stroke-width="1.2" d="{u}">{animate(there_and_back(u, v))}{gone}</path>')
            if group is keep:
                resting.append(f'<path class="i" stroke-opacity=".34" stroke-width="1.2" d="{v}"/>')
    for n, (x, y) in enumerate(tidy):
        mx, my, turn = mess[slot[n]]
        w = width[n]
        box = f'<rect class="c i" stroke-opacity=".6" stroke-width="1.3" x="{-w / 2}" y="-11" width="{w}" height="22" rx="6"/>'
        dash = f'<path class="i" opacity=".38" stroke-width="2" d="M{-w / 2 + 12} 0H{w / 2 - 13}"/>'
        lit = lambda inner: f'<rect class="u" fill="{c["blue"]}" fill-opacity=".16" stroke-width="1.5" x="{-w / 2}" y="-11" width="{w}" height="22" rx="6">{inner}</rect>' if n == 0 else ""
        moving.append(f'<g>{turn_to("translate", f"{mx} {my}", f"{x} {y}")}<g>{turn_to("rotate", str(turn), "0")}{box}{lit(fade("0", "1", "0;.2;.36;.79;.92;1"))}{dash}</g></g>')
        resting.append(f'<g transform="translate({x} {y})">{box}{lit("")}{dash}</g>')
    return stage(theme, "", f'<g class="m">{"".join(moving)}</g><g class="s">{"".join(resting)}</g>')


def learning(theme):
    c, rng = THEMES[theme], np.random.default_rng(8)
    f = lambda x: 118 - x * .2 - 24 * np.sin(x * .052) - 7 * np.sin(x * .104 + 1)
    line = lambda xs, up=0: "".join(f"{'M' if i == 0 else 'L'}{x:g} {f(x) + up * (3 + (x - 212) * .24):.1f}" for i, x in enumerate(xs))
    x = 24 + np.arange(44) * 4.2
    dots = "".join(f'<circle cx="{a:.1f}" cy="{f(a) + e:.1f}" r="2.1"/>' for a, e in zip(x, (rng.random((44, 3)).sum(1) - 1.5) * 24))
    past, future = np.arange(22, 213, 5), np.arange(212, 301, 4)
    band = line(future, -1) + line(future[::-1], 1).replace("M", "L") + "Z"
    show = lambda n, a, b: f".{n}{{animation:{n} 9s infinite}}@keyframes {n}{{0%,{a}%{{opacity:0}}{b}%,90%{{opacity:1}}98%,to{{opacity:0}}}}"
    draw = lambda n, a, b: f".{n}{{stroke-dasharray:100;animation:{n} 9s infinite}}@keyframes {n}{{0%,{a}%{{stroke-dashoffset:100;opacity:1;animation-timing-function:{EASE}}}{b}%,90%{{stroke-dashoffset:0;opacity:1}}98%{{stroke-dashoffset:0;opacity:0}}to{{stroke-dashoffset:100;opacity:0}}}}"
    css = show("k", 1, 10) + draw("a", 12, 40) + show("n", 42, 60) + draw("e", 42, 60)
    return stage(theme, css, f'<path class="i" stroke-opacity=".2" stroke-width="1.2" d="M16 22V198H304"/><g class="k" fill="{c["ink"]}" fill-opacity=".55">{dots}</g><g class="n"><path fill="{c["blue"]}" fill-opacity=".15" d="{band}"/><path class="i" stroke-opacity=".3" stroke-width="1.2" stroke-dasharray="1 5" d="M212 26V198"/></g><path class="u a" pathLength="100" stroke-width="2" d="{line(past)}"/><path class="u e" pathLength="100" stroke-width="2" d="{line(future)}"/>')


if __name__ == "__main__":
    for theme in THEMES:
        for draw in (agents, design, learning):
            (OUT / f"{draw.__name__}-{theme}.svg").write_text(draw(theme), encoding="utf8")

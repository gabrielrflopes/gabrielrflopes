"""Draws the last year of contributions as a water surface, one SVG per GitHub theme.

Usage: python contributions.py calendar.json
"""
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np

OUT = Path(__file__).parent
THEMES = {
    "dark": dict(paper="#0d1117", line="#7d8794", peak="#7cc4fa", text="#9198a1"),
    "light": dict(paper="#ffffff", line="#8f98a3", peak="#1c6fb5", text="#59636e"),
}
W, H = 846, 240
LINES, POINTS, FRAMES, SECONDS = 20, 112, 10, 9
FRONT, BACK, RISE = 204, 88, 74


def surface(weeks):
    """Smooths the week by weekday grid; returns point positions and heights (both 0 to 1), lines back to front."""
    grid = np.zeros((7, len(weeks)))
    for i, week in enumerate(weeks):
        for day in week["contributionDays"]:
            grid[date.fromisoformat(day["date"]).isoweekday() % 7, i] = day["contributionCount"]
    grid = np.sqrt(grid / max(grid.max(), 1))

    along = np.linspace(-1.2, 7.2, LINES)[:, None] - np.arange(7)
    smooth = np.exp(-(along**2) / 0.7) @ grid

    def heights(u):
        across = (u * (len(weeks) + 3) - 2)[:, None] - np.arange(len(weeks))
        return smooth @ np.exp(-(across**2) / 0.9).T

    # flat water needs few points; the slopes take the rest, so the peaks stay round
    fine = np.linspace(0, 1, 2000)
    slope = np.abs(np.gradient(heights(fine), axis=1)).max(axis=0)
    density = np.cumsum(0.8 / len(fine) + slope**0.6 / max((slope**0.6).sum(), 1e-9))
    u = np.interp(np.linspace(density[0], density[-1], POINTS), density, fine)
    return u, heights(u) / max(heights(fine).max(), 1e-9)


def draw(theme, calendar):
    c = THEMES[theme]
    u, heights = surface(calendar["weeks"])
    # still at both ends and never below them, so each line's fill only hides what is behind it
    pool = np.sin(np.pi * u) ** 0.4
    body, defs = [], []

    for j, row in enumerate(heights):
        depth = j / (LINES - 1)
        base = BACK + (FRONT - BACK) * depth**1.15
        half = W * (0.41 + 0.085 * depth)
        x = W / 2 + half * (2 * u - 1)

        paths = []
        for k in range(FRAMES + 1):
            t = 2 * np.pi * k / FRAMES
            swell = pool * (5 + 3 * np.sin(17 * u + 3.2 * depth - t) + 2 * np.sin(29 * u - 5 * depth - t + 1))
            y = base - (0.55 + 0.45 * depth) * swell - RISE * (0.75 + 0.25 * depth) * row
            steps = " ".join(f"{a:g},{b:g}" for a, b in zip(np.diff(x.round(1)).round(1), np.diff(y.round(1)).round(1)))
            paths.append(f"M{x[0]:.1f},{y[0]:.1f}l{steps}")

        defs.append(
            f'<linearGradient id="g{j}" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="{base - 9:.0f}" y2="{base - 40:.0f}">'
            f'<stop stop-color="{c["line"]}"/><stop offset="1" stop-color="{c["peak"]}"/></linearGradient>'
        )
        body.append(
            f'<path d="{paths[0]}" stroke="url(#g{j})" stroke-opacity="{0.4 + 0.6 * depth:.2f}">'
            f'<animate attributeName="d" dur="{SECONDS}s" repeatCount="indefinite" values="{";".join(paths)}"/></path>'
        )

    months, last = [], None
    for i, week in enumerate(calendar["weeks"]):
        day = date.fromisoformat(week["contributionDays"][0]["date"])
        if last is not None and day.month != last:
            px = W / 2 + W * 0.495 * (2 * (i + 2) / (len(calendar["weeks"]) + 3) - 1)
            months.append(f'<text x="{px:.0f}" y="{H - 10}">{day:%b}</text>')
        last = day.month

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><defs>{"".join(defs)}</defs>'
        f'<g fill="{c["paper"]}" stroke-width="1.1" stroke-linejoin="round">{"".join(body)}</g>'
        f'<g fill="{c["text"]}" font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="12">'
        f'<text x="2" y="16">{calendar["totalContributions"]} contributions in the last year</text>'
        f'<g text-anchor="middle">{"".join(months)}</g></g></svg>\n'
    )


if __name__ == "__main__":
    calendar = json.loads(Path(sys.argv[1]).read_text(encoding="utf8"))
    for theme in THEMES:
        (OUT / f"contributions-{theme}.svg").write_text(draw(theme, calendar), encoding="utf8", newline="\n")

"""Draws the README charts from the saved results, in a light and a dark version. Standard library only.

Usage: python3 analysis/charts.py
"""

import json
import os
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(ROOT, "results", "2026-12-22")
CHARTS = os.path.join(ROOT, "charts")

THEMES = {
    "light": dict(
        surface="#ffffff",
        ink="#191919",
        soft="#666666",
        grid="#e7e7e7",
        blue="#257de0",
        orange="#f47230",
        grey="#8a8a8a",
    ),
    "dark": dict(
        surface="#0d1117",
        ink="#efefef",
        soft="#9c9c9c",
        grid="#303030",
        blue="#338ced",
        orange="#e76624",
        grey="#8a8a8a",
    ),
}
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
WIDTH, LEFT, RIGHT = 760, 290, 80


class Chart:
    """A horizontal dot chart with one row per entry and accuracy on the x axis."""

    def __init__(self, theme, title, subtitle, rows, low, high, step, top=78, gap=40):
        self.t, self.low, self.high, self.top, self.gap = theme, low, high, top, gap
        self.height = top + gap * rows + 34
        self.parts = [f'<rect width="{WIDTH}" height="{self.height}" fill="{theme["surface"]}"/>']
        self.text(16, 28, title, size=17, weight=600)
        self.text(16, 50, subtitle, size=13, fill=theme["soft"])
        for value in range(low, high + 1, step):
            x, bottom = self.x(value), top + gap * rows
            self.line(x, top - 6, x, bottom, theme["grid"], 1)
            self.text(x, bottom + 20, f"{value}%", size=12, fill=theme["soft"], anchor="middle")

    def x(self, value):
        return LEFT + (value - self.low) / (self.high - self.low) * (WIDTH - LEFT - RIGHT)

    def y(self, row):
        return self.top + self.gap * row + self.gap / 2 - 4

    def text(self, x, y, content, size=14, weight=400, fill=None, anchor="start"):
        self.parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill or self.t["ink"]}" text-anchor="{anchor}">{escape(content)}</text>'
        )

    def line(self, x1, y1, x2, y2, colour, width):
        self.parts.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{colour}" '
            f'stroke-width="{width}" stroke-linecap="round"/>'
        )

    def dot(self, value, row, colour):
        self.parts.append(
            f'<circle cx="{self.x(value):.1f}" cy="{self.y(row):.1f}" r="6" fill="{colour}" '
            f'stroke="{self.t["surface"]}" stroke-width="2"/>'
        )

    def svg(self, label):
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {self.height}" width="{WIDTH}" '
            f'height="{self.height}" font-family="{FONT}" role="img" aria-label="{escape(label)}">\n'
            + "\n".join(self.parts)
            + "\n</svg>\n"
        )


def dot_and_interval(theme, title, subtitle, rows, low, high, step):
    """rows: (label, note, [estimate, lower, upper], colour name)"""
    chart = Chart(theme, title, subtitle, len(rows), low, high, step)
    for i, (label, note, (value, lower, upper), colour) in enumerate(rows):
        y = chart.y(i)
        chart.text(16, y - 1, label, weight=600 if colour != "grey" else 400)
        chart.text(16, y + 15, note, size=12, fill=theme["soft"])
        chart.line(chart.x(lower), y, chart.x(upper), y, theme[colour], 2)
        chart.dot(value, i, theme[colour])
        chart.text(WIDTH - 16, y + 5, f"{value:.1f}%", weight=600 if colour != "grey" else 400, anchor="end")
    return chart


def teams(theme, results):
    a = results["accuracy"]
    rows = [
        ("Three equals, then vote", "6 calls", a["equals"], "grey"),
        ("Manager reads the working", "3 calls", a["mgr_reasons"], "blue"),
        ("Three self-checkers, then vote", "6 calls", a["recheck"], "grey"),
        ("Blind third vote", "3 calls", a["third_vote"], "blue"),
        ("One agent, three tries, majority", "3 calls", a["solo_x3"], "grey"),
        ("Manager sees only the answers", "3 calls", a["mgr_answers"], "grey"),
        ("One agent, one try", "1 call", a["solo"], "grey"),
    ]
    return dot_and_interval(
        theme,
        "A manager who reads the working beats a blind vote",
        "Correct answers on 1,000 cases, with 95% intervals. Blue: the comparison planned in advance",
        rows,
        70,
        100,
        10,
    )


def outdated(theme, results):
    a = results["accuracy"]
    rows = [
        ("No colleagues", "The manager's model alone", a["current"], "blue"),
        ("Both workers outdated", "Nobody tells the manager", a["both_old"], "blue"),
        ("Both outdated, told to check", "One added sentence", a["both_old_check"], "grey"),
        ("One worker outdated", "The other has the current rule", a["one_old"], "grey"),
        ("Both workers current", "Nobody is outdated", a["both_current"], "grey"),
    ]
    return dot_and_interval(
        theme,
        "Colleagues with an outdated rule still helped on average",
        "Correct answers on 500 cases, with 95% intervals. Blue: the comparison planned in advance",
        rows,
        70,
        100,
        10,
    )


def by_model(theme, results):
    models = [
        ("Gemini 3.1 Flash-Lite", "gemini"),
        ("DeepSeek V4.1 Flash", "deepseek"),
        ("Claude Haiku 5.5", "haiku"),
    ]
    chart = Chart(
        theme,
        "But the strongest model got worse",
        "Correct answers on the same 500 cases, by managing model. Noticed afterwards, not planned",
        len(models),
        60,
        100,
        10,
        top=104,
    )
    for x, colour, label in [(LEFT, "grey", "Alone"), (LEFT + 90, "orange", "With two outdated workers")]:
        chart.parts.append(f'<circle cx="{x}" cy="78" r="6" fill="{theme[colour]}"/>')
        chart.text(x + 12, 83, label, size=13, fill=theme["soft"])
    for i, (label, name) in enumerate(models):
        alone, team = (results["by_manager"][name][c][0] for c in ("current", "both_old"))
        y = chart.y(i)
        chart.text(16, y + 5, label)
        chart.line(chart.x(alone), y, chart.x(team), y, theme["grid"], 4)
        chart.dot(alone, i, theme["grey"])
        chart.dot(team, i, theme["orange"])
        chart.text(WIDTH - 16, y + 5, f"{team - alone:+.1f}".replace("-", "−"), weight=600, anchor="end")
    chart.text(WIDTH - 16, 83, "Points", size=13, fill=theme["soft"], anchor="end")
    return chart


def main():
    with open(os.path.join(RESULTS, "results.json")) as f:
        first = json.load(f)
    with open(os.path.join(RESULTS, "followup_results.json")) as f:
        second = json.load(f)
    charts = {
        "teams": (teams, first, "Accuracy of the seven team setups"),
        "outdated-rule": (outdated, second, "Accuracy when workers have an outdated rule"),
        "outdated-rule-by-model": (by_model, second, "Change in accuracy for each managing model"),
    }
    os.makedirs(CHARTS, exist_ok=True)
    for name, (draw, results, label) in charts.items():
        for mode, theme in THEMES.items():
            with open(os.path.join(CHARTS, f"{name}-{mode}.svg"), "w", encoding="utf-8") as f:
                f.write(draw(theme, results).svg(label))


if __name__ == "__main__":
    main()

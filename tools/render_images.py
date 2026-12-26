#!/usr/bin/env python3
"""Draw the README images from examples/demo-output.txt. Needs Google Chrome.

  python3 tools/render_images.py [--chrome <path>]
"""
import argparse
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = (ROOT / "examples/demo-output.txt").read_text(encoding="utf-8")
POSTS = [(int(v), int(b)) for v, b in re.findall(r"^P\d+\s+said 70%\s+(\d+) vs\s+(\d+)", DEMO, re.M)]
HITS = sum(v > b for v, b in POSTS)
VERDICT = re.search(r"proposal: (\w+)", DEMO)[1]
RULE = re.search(r"^Rule R1\s+(.*) \(testing\)", DEMO, re.M)[1]
THEMES = {
    "light": dict(bg="#F6F5F1", ink="#14130F", soft="#66635A", line="#D3D0C5", hit="#E8440A", on="#FFFFFF"),
    "dark": dict(bg="#0F1012", ink="#F3F1EA", soft="#A19E95", line="#34363A", hit="#FF6B35", on="#14130F"),
}


def text(x, y, s, size, fill, weight=400, anchor="start"):
    space = -size * 0.03 if size > 40 else 0
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" font-family="Helvetica Neue, Arial, sans-serif" letter-spacing="{space:.2f}">{s}</text>')


def pill(x, y, w, s, c):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="38" rx="19" fill="{c["hit"]}"/>'
            + text(x + w / 2, y + 26, s, 20, c["on"], 700, "middle"))


def hero(c):
    left, right, top, bottom = 610, 1200, 96, 430
    step = (right - left) / (len(POSTS) - 1)
    y = lambda v: bottom - v / max(v for v, _ in POSTS) * (bottom - top)
    out = [text(64, 104, "x-skills", 26, c["soft"], 700)]
    for i, line in enumerate(("Call it before", "you post.", "Check it after.")):
        out.append(text(64, 236 + i * 74, line, 70, c["hit"] if i == 2 else c["ink"], 700))
    out += [text(64, 460, "Agent skills that learn what works", 25, c["soft"]),
            text(64, 494, "for your X account.", 25, c["soft"])]
    median = " ".join(f"{'M' if i == 0 else 'L'}{left + (i - .5) * step:.1f} {y(b):.1f} H{left + (i + .5) * step:.1f}"
                      for i, (_, b) in enumerate(POSTS))
    out.append(f'<path d="{median}" fill="none" stroke="{c["ink"]}" stroke-width="2.5"/>')
    for i, (v, b) in enumerate(POSTS):
        x, hit = left + i * step, v > b
        color = c["hit"] if hit else c["soft"]
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{y(b):.1f}" y2="{y(v):.1f}" stroke="{color}" stroke-width="3"/>')
        out.append(f'<circle cx="{x:.1f}" cy="{y(v):.1f}" r="10" fill="{color if hit else c["bg"]}" '
                   f'stroke="{color}" stroke-width="3"/>')
    best = max(range(len(POSTS)), key=lambda i: POSTS[i][0])
    worst = min(range(len(POSTS)), key=lambda i: POSTS[i][0])
    out += [text(left + best * step - 20, y(POSTS[best][0]) + 7, f"{POSTS[best][0]:,} views", 20, c["ink"], 700, "end"),
            text(left + worst * step + 20, y(POSTS[worst][0]) + 12, f"{POSTS[worst][0]}, a miss", 20, c["soft"]),
            text(right + 16, y(POSTS[-1][1]) + 44, "your usual views", 20, c["ink"], 700, "end"),
            f'<line x1="{left - 20}" x2="1216" y1="478" y2="478" stroke="{c["line"]}" stroke-width="2"/>',
            text(left - 20, 520, RULE, 25, c["ink"], 700),
            text(left - 20, 554, f"{HITS} of {len(POSTS)} posts beat the usual", 22, c["soft"]),
            pill(1084, 508, 132, VERDICT, c),
            text(1216, 604, "Synthetic demo data", 16, c["soft"], anchor="end")]
    return 1280, 640, "".join(out)


def loop(c):
    value, usual = POSTS[-1]
    steps = [("Predict", "70%", f"chance to beat {usual}", "before you post"),
             ("Publish", "You", "post it yourself", "the skills never post"),
             ("Measure", f"{value:,}", f"against {usual}: a hit", "after 48 hours"),
             ("Update", f"{HITS}/{len(POSTS)}", f"rule is {VERDICT}", "once you approve")]
    out = []
    for i, (name, big, note, when) in enumerate(steps):
        x = 64 + i * 318
        out += [f'<circle cx="{x + 8}" cy="64" r="8" fill="{c["hit"]}"/>',
                text(x, 114, name, 26, c["ink"], 700), text(x, 196, big, 66, c["hit"] if i == 2 else c["ink"], 700),
                text(x, 238, note, 22, c["ink"]), text(x, 270, when, 20, c["soft"])]
        if i < 3:
            out.append(f'<path d="M{x + 28} 64 H{x + 304}" stroke="{c["line"]}" stroke-width="3"/>'
                       f'<path d="M{x + 294} 56 l10 8 l-10 8" fill="none" stroke="{c["soft"]}" stroke-width="3"/>')
    out.append(f'<path d="M1190 300 V322 Q1190 340 1172 340 H90 Q72 340 72 322 V304" fill="none" stroke="{c["line"]}" stroke-width="3"/>'
               f'<path d="M64 312 l8 -10 l8 10" fill="none" stroke="{c["soft"]}" stroke-width="3"/>'
               f'<rect x="443" y="322" width="376" height="36" fill="{c["bg"]}"/>')
    out.append(text(631, 347, "the next post starts from what held up", 20, c["soft"], anchor="middle"))
    out.append(text(1216, 384, "Synthetic demo data", 16, c["soft"], anchor="end"))
    return 1280, 408, "".join(out)


def render(chrome, name, drawing, c, scale=2):
    w, h, body = drawing
    page = (f'<!DOCTYPE html><meta charset="utf-8"><style>*{{margin:0}}svg{{display:block}}</style>'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="{c["bg"]}"/>{body}</svg>')
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "page.html"
        src.write_text(page, encoding="utf-8")
        subprocess.run([chrome, "--headless", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={tmp}/profile",
                        f"--force-device-scale-factor={scale}", f"--window-size={w},{h}",
                        f"--screenshot={ROOT / 'assets' / name}", src.as_uri()],
                       check=True, capture_output=True, timeout=60)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--chrome", default="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    chrome = ap.parse_args().chrome
    (ROOT / "assets").mkdir(exist_ok=True)
    for theme, colors in THEMES.items():
        render(chrome, f"hero-{theme}.png", hero(colors), colors)
        render(chrome, f"loop-{theme}.png", loop(colors), colors)
    render(chrome, "social-preview.png", hero(THEMES["dark"]), THEMES["dark"], scale=1)

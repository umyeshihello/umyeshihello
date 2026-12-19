#!/usr/bin/env python3
"""Shared pixel canvas. Anyone can paint one pixel by opening an issue titled
`paint X Y COLOUR`. This script applies it, redraws the canvas, and writes a
reply for the workflow to post. Usage: canvas.py "<issue title>"   (or no args to just redraw)
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "data" / "canvas.json"
OUT = ROOT / "assets" / "canvas.svg"
REPLY = ROOT / "data" / ".reply.md"
COLS, ROWS, C = 32, 16, 22
PALETTE = {
    "teal": "#39c5bb", "pink": "#ff6fae", "purple": "#9b5de5", "yellow": "#fee440", "blue": "#00bbf9",
    "mint": "#00f5d4", "red": "#ff4d4d", "orange": "#ff9f1c", "white": "#f5f5f5", "black": "#0d1117",
}
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"


def render(state):
    pad, top = 34, 46
    W, H = COLS * C + pad * 2, ROWS * C + top + 30
    last = state.get("last")
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%">',
         f'<rect width="{W}" height="{H}" rx="16" fill="#0d1117"/>',
         f'<text x="{pad}" y="28" font-family="{MONO}" font-size="13" fill="#c9c6ff">the people\'s canvas'
         f'<tspan fill="#6e7681"> · {state["painted"]:,} pixels placed by strangers · one issue = one pixel</tspan></text>']
    for x in range(COLS):
        for y in range(ROWS):
            col = state["pixels"].get(f"{x},{y}")
            fill = PALETTE.get(col, "#161b22")
            px, py = pad + x * C, top + y * C
            anim = ""
            if last == f"{x},{y}":
                anim = '<animate attributeName="opacity" values="1;.35;1" dur="1.2s" repeatCount="indefinite"/>'
            o.append(f'<rect x="{px + 1}" y="{py + 1}" width="{C - 2}" height="{C - 2}" rx="4" fill="{fill}">{anim}</rect>')
    for x in range(0, COLS - 8, 4):
        o.append(f'<text x="{pad + x * C + C / 2}" y="{top + ROWS * C + 18}" font-family="{MONO}" font-size="10" '
                 f'fill="#6e7681" text-anchor="middle">{x}</text>')
    for y in range(0, ROWS, 4):
        o.append(f'<text x="{pad - 10}" y="{top + y * C + C / 2 + 4}" font-family="{MONO}" font-size="10" '
                 f'fill="#6e7681" text-anchor="end">{y}</text>')
    # palette legend
    lx = W - pad - len(PALETTE) * 16 + 4
    for name, hexc in PALETTE.items():
        o.append(f'<rect x="{lx}" y="{H - 18}" width="11" height="11" rx="3" fill="{hexc}" stroke="#30363d"/>')
        lx += 16
    o.append("</svg>")
    OUT.write_text("".join(o))


def main():
    state = json.loads(STATE.read_text()) if STATE.exists() else {"pixels": {}, "painted": 0}
    title = " ".join(sys.argv[1:]).strip().lower()
    if title:
        m = re.fullmatch(r"paint\s+(\d{1,2})\s*[ ,]\s*(\d{1,2})\s+([a-z]+)", title)
        if not m:
            REPLY.write_text("🤖 beep. i couldn't read that. titles look like `paint 12 5 teal`.\n\n"
                             f"colours: {', '.join(f'`{c}`' for c in PALETTE)}")
            render(state)
            return
        x, y, col = int(m[1]), int(m[2]), m[3]
        if not (0 <= x < COLS and 0 <= y < ROWS) or col not in PALETTE:
            REPLY.write_text(f"🤖 out of bounds. x is 0–{COLS - 1}, y is 0–{ROWS - 1}, "
                             f"colours are {', '.join(f'`{c}`' for c in PALETTE)}.")
            render(state)
            return
        if col == "black":
            state["pixels"].pop(f"{x},{y}", None)
        else:
            state["pixels"][f"{x},{y}"] = col
        state["painted"] += 1
        state["last"] = f"{x},{y}"
        REPLY.write_text(f"🎨 painted **({x}, {y})** {col}. you're pixel #{state['painted']:,}.\n\n"
                         "it'll show up on the profile in a minute or two (github caches images). thanks for leaving a mark ✨")
    STATE.write_text(json.dumps(state, separators=(",", ":")) + "\n")
    render(state)


if __name__ == "__main__":
    main()

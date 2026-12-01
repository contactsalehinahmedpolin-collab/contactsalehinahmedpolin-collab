#!/usr/bin/env python3
"""
make_info_card.py
Renders the animated Neofetch System Specifications card SVG beside the ASCII portrait.
Width: 490px, Height: 430px (exact height parity with polin-ascii.svg).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(HERE, "..", "data", "contributions.json")
OUT = os.path.join(HERE, "..", "neofetch-card.svg")

CANVAS_W = 490
CANVAS_H = 430
PAD = 20
TITLEBAR_H = 34

BG = "#0a0e14"
BG2 = "#111827"
FRAME = "#30363d"
TITLE_TEXT = "#7d8590"
TEXT = "#e6edf3"
MUTED = "#8b949e"
CYAN = "#38bdf8"
ACCENT = "#58a6ff"
GREEN = "#39d353"
GOLD = "#e3b341"
PURPLE = "#bc8cff"

PALETTE_COLORS = ["#ff5f56", "#ffbd2e", "#27c93f", "#38bdf8", "#58a6ff", "#bc8cff", "#f472b6", "#e6edf3"]


def load_repo_count():
    try:
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            return int(json.load(f).get("public_repos", 11))
    except Exception:
        return 11


def render():
    repo_count = load_repo_count()
    rows = [
        ("Role", "Founder &amp; CEO @ Sapphire Lead", TEXT),
        ("Base", "Shanghai, China · Dhaka, Bangladesh", CYAN),
        ("Focus", "AI Agent Swarms · DTC Growth · China Sourcing", TEXT),
        ("Flagship", "Sapphire OS (Node.js 24 + SQLite + RBAC)", ACCENT),
        ("Safety", "Zero-Trust Approval Gate · QA Pipeline", GREEN),
        ("AI Stack", "Claude Code · Grok Bot · Codex · Antigravity", PURPLE),
        ("Skills", "UGC Factory · Static Ads · Video · HR Sentinel", GOLD),
        ("Core Tech", "Python · Node.js · TypeScript · SQLite · Shell", TEXT),
        ("Open Source", f"{repo_count} Public Repositories (MIT Licensed)", GREEN),
        ("Web", "https://salehinahmedpolin.com", CYAN),
        ("Agency", "https://sapphirelead.com", ACCENT),
        ("Contact", "contact.salehinahmedpolin@gmail.com", MUTED),
    ]

    css = """
@keyframes slide-in {
  0%   { opacity: 0; transform: translateX(-14px); }
  100% { opacity: 1; transform: translateX(0); }
}
@keyframes pulse-dot {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.35; }
}
.line { opacity: 0; animation: slide-in 0.45s cubic-bezier(0.16, 1, 0.3, 1) both; }
.live-dot { animation: pulse-dot 1.8s infinite ease-in-out; }
""".strip()

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{CANVAS_W}" height="{CANVAS_H}" '
        f'viewBox="0 0 {CANVAS_W} {CANVAS_H}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace">',
        f"<style>{css}</style>",
        "<defs>",
        '<linearGradient id="infoBg" x1="0" y1="0" x2="0" y2="1">',
        f'<stop offset="0%" stop-color="{BG2}"/><stop offset="100%" stop-color="{BG}"/>',
        "</linearGradient>",
        "</defs>",
        f'<rect width="{CANVAS_W}" height="{CANVAS_H}" rx="10" fill="url(#infoBg)"/>',
        f'<rect x="0.5" y="0.5" width="{CANVAS_W-1}" height="{CANVAS_H-1}" rx="10" fill="none" stroke="{FRAME}" stroke-width="1"/>',
        f'<line x1="0" y1="{TITLEBAR_H}" x2="{CANVAS_W}" y2="{TITLEBAR_H}" stroke="{FRAME}" stroke-width="1"/>',
    ]

    for i, dotcol in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
        parts.append(f'<circle cx="{PAD + i*16}" cy="{TITLEBAR_H/2}" r="5" fill="{dotcol}"/>')

    parts.append(
        f'<text x="{CANVAS_W/2}" y="{TITLEBAR_H/2 + 4}" fill="{TITLE_TEXT}" font-size="12" '
        f'text-anchor="middle">polin@sapphire: ~$ neofetch</text>'
    )
    parts.append(f'<circle class="live-dot" cx="{CANVAS_W - PAD - 60}" cy="{TITLEBAR_H/2}" r="4" fill="{GREEN}"/>')
    parts.append(f'<text x="{CANVAS_W - PAD}" y="{TITLEBAR_H/2 + 4}" fill="{GREEN}" font-size="11" text-anchor="end">ONLINE</text>')

    cur_y = TITLEBAR_H + 24
    parts.append(
        f'<g class="line" style="animation-delay:0.05s">'
        f'<text x="{PAD}" y="{cur_y}" fill="{ACCENT}" font-size="14" font-weight="700">polin@sapphire-lead</text>'
        f"</g>"
    )
    cur_y += 14
    parts.append(
        f'<g class="line" style="animation-delay:0.10s">'
        f'<text x="{PAD}" y="{cur_y}" fill="{FRAME}" font-size="12">------------------------------------------------</text>'
        f"</g>"
    )

    cur_y += 20
    row_gap = 21
    for idx, (key, val, color) in enumerate(rows):
        delay = 0.12 + idx * 0.04
        label = f"{key}:".ljust(12)
        parts.append(
            f'<g class="line" style="animation-delay:{delay:.3f}s">'
            f'<text x="{PAD}" y="{cur_y}" font-size="10.8">'
            f'<tspan fill="{CYAN}" font-weight="600">{label}</tspan>'
            f'<tspan fill="{color}">{val}</tspan>'
            f"</text></g>"
        )
        cur_y += row_gap

    cur_y += 6
    palette_delay = 0.12 + len(rows) * 0.04
    parts.append(f'<g class="line" style="animation-delay:{palette_delay:.3f}s">')
    parts.append(f'<text x="{PAD}" y="{cur_y + 11}" fill="{MUTED}" font-size="11">Palette:</text>')
    for pi, pcol in enumerate(PALETTE_COLORS):
        bx = PAD + 82 + pi * 24
        parts.append(f'<rect x="{bx}" y="{cur_y}" width="20" height="13" rx="3" fill="{pcol}"/>')
    parts.append("</g>")

    cur_y += 34
    parts.append(f'<line x1="{PAD}" y1="{cur_y - 14}" x2="{CANVAS_W - PAD}" y2="{cur_y - 14}" stroke="{FRAME}" stroke-width="1"/>')
    parts.append(
        f'<text x="{PAD}" y="{cur_y + 4}" fill="{TITLE_TEXT}" font-size="11">'
        f'polin@sapphire:~$ <tspan fill="{GREEN}">ship --speed --zero-trust</tspan>'
        f"</text>"
    )
    parts.append(
        f'<rect x="{PAD + 236}" y="{cur_y - 7}" width="7" height="13" fill="{GREEN}">'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.51;1" dur="1s" repeatCount="indefinite"/>'
        f"</rect>"
    )
    parts.append("</svg>")

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("".join(parts))
    print(f"[✓] Rendered neofetch info card SVG ({CANVAS_W}x{CANVAS_H}) -> {OUT}")


if __name__ == "__main__":
    render()

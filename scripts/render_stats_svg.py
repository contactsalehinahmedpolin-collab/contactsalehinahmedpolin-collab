#!/usr/bin/env python3
"""
render_stats_svg.py
Renders a full-width animated GitHub Telemetry & Monthly Activity SVG card
from real data in data/contributions.json (860 x 260).
"""
import datetime
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
IN_PATH = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "data", "contributions.json")
OUT_PATH = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "stats.svg")

W, H = 860, 260
PAD = 20
TITLEBAR_H = 34

BG = "#080c10"
BG2 = "#0d141f"
TILE = "#111824"
FRAME = "#21262d"
BORDER = "#30363d"
MUTED = "#7d8590"
TEXT = "#e6edf3"
CYAN = "#38bdf8"
BLUE = "#58a6ff"
GREEN = "#39d353"
GOLD = "#e3b341"
PURPLE = "#bc8cff"


def short_date(d):
    if not d or d == "N/A":
        return "—"
    try:
        return datetime.date.fromisoformat(d).strftime("%b %d")
    except ValueError:
        return d


def render(data):
    total = data.get("total_contributions", 0)
    repos = data.get("public_repos", 0)
    cur = data.get("current_streak", 0)
    lng = data.get("longest_streak", 0)
    active = data.get("active_days", 0)
    best = data.get("best_day", {"date": "N/A", "count": 0})
    monthly = data.get("monthly", {})

    tiles = [
        ("PUBLIC REPOS", f"{repos}", "open-source", CYAN),
        ("CONTRIBUTIONS", f"{total:,}", "last 12 months", GREEN),
        ("CURRENT STREAK", f"{cur}d", "active run", BLUE),
        ("LONGEST STREAK", f"{lng}d", "personal best", PURPLE),
        ("ACTIVE DAYS", f"{active}", f"{data.get('avg_per_active_day', 0)}/day avg", GOLD),
        ("BEST DAY", f"{best.get('count', 0)}", short_date(best.get("date")), GREEN),
    ]

    css = """
@keyframes tile-in {
  0% { opacity: 0; transform: translateY(8px); }
  100% { opacity: 1; transform: translateY(0); }
}
@keyframes bar-grow {
  0% { transform: scaleY(0); opacity: 0; }
  100% { transform: scaleY(1); opacity: 1; }
}
.tile { opacity: 0; animation: tile-in 0.45s cubic-bezier(0.16, 1, 0.3, 1) both; }
.bar { transform-box: fill-box; transform-origin: bottom; animation: bar-grow 0.6s cubic-bezier(0.16, 1, 0.3, 1) both; }
""".strip()

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace">',
        f"<style>{css}</style>",
        "<defs>",
        '<linearGradient id="stBg" x1="0" y1="0" x2="0" y2="1">',
        f'<stop offset="0%" stop-color="{BG2}"/><stop offset="100%" stop-color="{BG}"/>',
        "</linearGradient>",
        "</defs>",
        f'<rect width="{W}" height="{H}" rx="10" fill="url(#stBg)"/>',
        f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="10" fill="none" stroke="{BORDER}" stroke-width="1"/>',
        f'<line x1="0" y1="{TITLEBAR_H}" x2="{W}" y2="{TITLEBAR_H}" stroke="{BORDER}" stroke-width="1"/>',
    ]

    for i, col in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
        parts.append(f'<circle cx="{PAD + i*16}" cy="{TITLEBAR_H/2}" r="5" fill="{col}"/>')

    parts.append(
        f'<text x="{W/2}" y="{TITLEBAR_H/2 + 4}" fill="{MUTED}" font-size="12" text-anchor="middle">'
        f"polin@github: ~$ ./telemetry_stats.sh --real</text>"
    )
    parts.append(
        f'<text x="{W - PAD}" y="{TITLEBAR_H/2 + 4}" fill="{CYAN}" font-size="10" text-anchor="end">'
        f"AUTO-SYNCED DAILY</text>"
    )

    # 6 metric tiles across top row
    gap = 10
    tile_w = (W - PAD * 2 - gap * 5) / 6
    tile_h = 74
    tile_y = TITLEBAR_H + 14

    for idx, (label, val, sub, color) in enumerate(tiles):
        tx = PAD + idx * (tile_w + gap)
        delay = 0.06 * idx
        parts.append(f'<g class="tile" style="animation-delay:{delay:.2f}s">')
        parts.append(
            f'<rect x="{tx:.1f}" y="{tile_y}" width="{tile_w:.1f}" height="{tile_h}" rx="7" '
            f'fill="{TILE}" stroke="{FRAME}" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{tx + 10:.1f}" y="{tile_y + 18}" fill="{MUTED}" font-size="8.5" font-weight="700">{label}</text>'
        )
        parts.append(
            f'<text x="{tx + 10:.1f}" y="{tile_y + 46}" fill="{color}" font-size="22" font-weight="700">{val}</text>'
        )
        parts.append(
            f'<text x="{tx + 10:.1f}" y="{tile_y + 64}" fill="{MUTED}" font-size="9">{sub}</text>'
        )
        parts.append("</g>")

    # 12-month bar chart below tiles
    chart_top = tile_y + tile_h + 24
    chart_h = 78
    chart_bottom = chart_top + chart_h
    parts.append(
        f'<text x="{PAD}" y="{chart_top - 7}" fill="{MUTED}" font-size="9.5" font-weight="700">'
        f"MONTHLY COMMIT VELOCITY (LAST 12 MONTHS)</text>"
    )
    parts.append(
        f'<line x1="{PAD}" y1="{chart_bottom}" x2="{W - PAD}" y2="{chart_bottom}" stroke="{FRAME}" stroke-width="1"/>'
    )

    months = sorted(monthly.items())[-12:]
    max_val = max((v for _, v in months), default=1) or 1
    if months:
        slot_w = (W - PAD * 2) / len(months)
        bar_w = min(40, slot_w - 14)
        for i, (ym, val) in enumerate(months):
            bx = PAD + i * slot_w + (slot_w - bar_w) / 2
            bh = max(4, (val / max_val) * (chart_h - 14)) if val > 0 else 2
            by = chart_bottom - bh
            col = GREEN if val == max_val and val > 0 else (CYAN if val > 0 else "#1f2937")
            delay = 0.25 + i * 0.04
            parts.append(
                f'<rect class="bar" x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="3" '
                f'fill="{col}" style="animation-delay:{delay:.2f}s"/>'
            )
            if val > 0:
                parts.append(
                    f'<text x="{bx + bar_w/2:.1f}" y="{by - 4:.1f}" fill="{TEXT}" font-size="9" text-anchor="middle">{val}</text>'
                )
            try:
                mlabel = datetime.datetime.strptime(ym, "%Y-%m").strftime("%b")
            except ValueError:
                mlabel = ym
            parts.append(
                f'<text x="{bx + bar_w/2:.1f}" y="{chart_bottom + 14}" fill="{MUTED}" font-size="9" text-anchor="middle">{mlabel}</text>'
            )

    parts.append("</svg>")
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write("".join(parts))
    print(f"[✓] Rendered live telemetry stats SVG ({W}x{H}) -> {OUT_PATH}")


if __name__ == "__main__":
    with open(IN_PATH, "r", encoding="utf-8") as f:
        render(json.load(f))

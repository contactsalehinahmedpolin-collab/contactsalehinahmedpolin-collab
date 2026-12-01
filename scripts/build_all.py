#!/usr/bin/env python3
"""
build_all.py
One-command builder for Salehin Ahmed Polin's animated GitHub Profile OS:
1. Fetches real GitHub contributions & public repo count
2. Renders animated 53-week contribution heatmap SVG
3. Renders animated live GitHub stats & 12-month commit velocity SVG
4. Renders animated Neofetch founder specs card SVG
5. Renders AI Swarm Telemetry HUD & Production Systems cards
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PYTHON = sys.executable

SCRIPTS = [
    ("fetch_contributions.py", "Fetching live GitHub contribution & profile stats"),
    ("render_heatmap_svg.py", "Generating animated contribution heatmap SVG"),
    ("render_stats_svg.py", "Generating live telemetry stats & monthly velocity SVG"),
    ("make_info_card.py", "Generating Neofetch founder specs card SVG"),
    ("make_mesh_card.py", "Generating AI Swarm Telemetry HUD SVG"),
    ("make_systems_card.py", "Generating Systems Built HUD SVG"),
]


def run_pipeline():
    print("=" * 65)
    print("⚡ SAPPHIRE PROFILE OS · FULL ART SUITE COMPILER")
    print("=" * 65)

    for script_name, desc in SCRIPTS:
        script_path = os.path.join(HERE, script_name)
        print(f"\n[+] {desc} ({script_name})...")
        res = subprocess.run([PYTHON, script_path], capture_output=True, text=True)
        if res.stdout:
            print(res.stdout.strip())
        if res.returncode != 0:
            print(f"[!] FAILED: {script_name}", file=sys.stderr)
            if res.stderr:
                print(res.stderr.strip(), file=sys.stderr)
            sys.exit(res.returncode)

    print("\n" + "=" * 65)
    print("🎉 ALL PROFILE ASSETS COMPILED SUCCESSFULLY!")
    print("=" * 65)


if __name__ == "__main__":
    run_pipeline()

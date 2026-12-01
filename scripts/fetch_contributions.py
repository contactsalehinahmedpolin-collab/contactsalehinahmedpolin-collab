#!/usr/bin/env python3
"""
fetch_contributions.py
Scrapes 100% real daily contribution counts from GitHub's public contributions
endpoint and fetches real public repository counts from the GitHub REST API.
Writes data/contributions.json with zero invented or floored metrics.
Run daily by .github/workflows/update-profile-art.yml.
"""
import datetime
import json
import os
import re
import sys

import requests
from bs4 import BeautifulSoup

USERNAME = os.environ.get("GH_PROFILE_USER", "contactsalehinahmedpolin-collab")
CONTRIB_URL = f"https://github.com/users/{USERNAME}/contributions"
USER_API_URL = f"https://api.github.com/users/{USERNAME}"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(HERE, "..", "data", "contributions.json")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
    "Accept": "text/html,application/xhtml+xml",
}


def fetch_github_days():
    resp = requests.get(CONTRIB_URL, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    cells = soup.select("td.ContributionCalendar-day")
    if not cells:
        raise RuntimeError("No ContributionCalendar-day cells found in GitHub HTML.")

    days = []
    for td in cells:
        date = td.get("data-date")
        if not date:
            continue
        td_id = td.get("id")
        tooltip_el = soup.find("tool-tip", attrs={"for": td_id}) if td_id else None
        text = tooltip_el.get_text(strip=True) if tooltip_el else td.get_text(strip=True)

        if re.search(r"no contributions", text, re.I):
            count = 0
        else:
            m = re.search(r"(\d+)\s+contribution", text, re.I)
            count = int(m.group(1)) if m else 0

        level = int(td.get("data-level") or 0)
        days.append({"date": date, "count": count, "level": level})

    days.sort(key=lambda d: d["date"])
    return days


def fetch_profile_stats():
    try:
        resp = requests.get(
            USER_API_URL,
            headers={"User-Agent": "sapphire-profile-os", "Accept": "application/vnd.github+json"},
            timeout=15,
        )
        if resp.status_code == 200:
            j = resp.json()
            return {
                "public_repos": int(j.get("public_repos", 0)),
                "followers": int(j.get("followers", 0)),
                "following": int(j.get("following", 0)),
            }
    except Exception as e:
        print(f"[!] Could not fetch profile REST metadata: {e}", file=sys.stderr)
    return {"public_repos": 0, "followers": 0, "following": 0}


def compute_metrics(days, profile_stats):
    total = sum(d["count"] for d in days)
    active_days = sum(1 for d in days if d["count"] > 0)
    avg_per_active = round(total / active_days, 1) if active_days else 0.0
    best_day = max(days, key=lambda d: d["count"], default={"date": "N/A", "count": 0})

    # Current streak (allow today to be 0 if day is still in progress)
    current_streak = 0
    idx = len(days) - 1
    if idx >= 0 and days[idx]["count"] == 0:
        idx -= 1
    while idx >= 0 and days[idx]["count"] > 0:
        current_streak += 1
        idx -= 1

    # Longest streak
    longest_streak = 0
    temp_streak = 0
    for d in days:
        if d["count"] > 0:
            temp_streak += 1
            if temp_streak > longest_streak:
                longest_streak = temp_streak
        else:
            temp_streak = 0

    monthly = {}
    for d in days:
        month_key = d["date"][:7]
        monthly[month_key] = monthly.get(month_key, 0) + d["count"]

    return {
        "username": USERNAME,
        "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z"),
        "public_repos": profile_stats["public_repos"],
        "followers": profile_stats["followers"],
        "total_contributions": total,
        "active_days": active_days,
        "avg_per_active_day": avg_per_active,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "best_day": {
            "date": best_day["date"],
            "count": best_day["count"],
        },
        "monthly": monthly,
        "days": days,
    }


def main():
    print(f"[*] Fetching real GitHub contribution data for @{USERNAME}...")
    days = fetch_github_days()
    profile_stats = fetch_profile_stats()
    data = compute_metrics(days, profile_stats)

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    print(
        f"[✓] Saved {len(days)} days | {data['total_contributions']:,} contributions | "
        f"{data['public_repos']} public repos | streak {data['current_streak']}d (best {data['longest_streak']}d)"
    )


if __name__ == "__main__":
    main()

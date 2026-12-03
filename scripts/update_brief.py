#!/usr/bin/env python3
"""Fetch external AI/tech/startup updates and update data/morning-brief.json."""

import datetime
import json
import os
import urllib.request
import xml.etree.ElementTree as ET

FEEDS = [
    ("AI & Tech", "https://hnrss.org/frontpage?count=5"),
    ("TechCrunch AI", "https://techcrunch.com/category/artificial-intelligence/feed/"),
]

OUTPUT_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "morning-brief.json",
)


def fetch_feed(category: str, url: str) -> list[dict]:
    items = []
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ArtelligenceBriefBot/1.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            xml_data = resp.read()
        root = ET.fromstring(xml_data)
        for idx, item in enumerate(root.findall(".//item")[:4]):
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            if title and link:
                items.append({
                    "id": f"{category.lower().replace(' ', '-')}-{idx}-{abs(hash(link)) % 10000}",
                    "title": title,
                    "category": category,
                    "impact": "مستجد خارجي مرصود تلقائيا لمتابعة السوق والتقنية.",
                    "url": link,
                })
    except Exception as exc:
        print(f"Warning: failed to fetch {url}: {exc}")
    return items


def main() -> None:
    all_items = []
    for category, url in FEEDS:
        all_items.extend(fetch_feed(category, url))

    if not all_items:
        print("No items fetched; keeping existing morning-brief.json intact.")
        return

    today = datetime.date.today().isoformat()
    payload = {
        "date": today,
        "updated_at": "07:00 EET",
        "summary": "نشرة Artelligence الصباحية المحدثة ذاتيا من المصادر التقنية العالمية.",
        "items": all_items[:8],
    }

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"Updated {OUTPUT_PATH} with {len(payload['items'])} items.")


if __name__ == "__main__":
    main()

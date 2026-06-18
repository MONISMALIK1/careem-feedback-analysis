"""
Scrape real Careem reviews from the Google Play Store — free, no API key.
Pulls the most recent reviews for the Careem app (com.careem.acma) and saves
them to careem_reviews.json for analysis.

Run:  python3 scrape_reviews.py
"""
import json
from google_play_scraper import reviews, Sort

APP_ID = "com.careem.acma"   # Careem - rides, food, grocery
TARGET = 400

all_items = []
token = None
while len(all_items) < TARGET:
    batch, token = reviews(
        APP_ID,
        lang="en",
        country="ae",          # United Arab Emirates
        sort=Sort.NEWEST,
        count=200,
        continuation_token=token,
    )
    if not batch:
        break
    all_items.extend(batch)
    if token is None:
        break

all_items = all_items[:TARGET]

clean = [
    {
        "text": (r.get("content") or "").strip(),
        "stars": r.get("score"),
        "date": str(r.get("at"))[:10],
        "thumbs_up": r.get("thumbsUpCount", 0),
        "source": "Google Play (AE)",
    }
    for r in all_items
    if (r.get("content") or "").strip()
]

with open("careem_reviews.json", "w") as f:
    json.dump(clean, f, indent=2)

print(f"Saved {len(clean)} real Careem reviews to careem_reviews.json")
print(f"Date range: {min(c['date'] for c in clean)} -> {max(c['date'] for c in clean)}")

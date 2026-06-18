"""
Careem customer-feedback analysis — the proof-of-work.

Loads the real scraped reviews (careem_reviews.json), reports the overall rating
distribution, then tags every NEGATIVE review (1-2 stars) into a theme using a
transparent keyword model — every classification is explainable, no black box.
Outputs theme frequency, a real example quote per theme, and the prototype that
solves each one.

Run:  python3 analyze.py   (after scrape_reviews.py)
Zero third-party dependencies.
"""
import json
from collections import defaultdict, Counter

# Transparent theme model: theme -> signal keywords (lowercased substring match).
THEME_KEYWORDS = {
    "captain / driver behaviour": ["captain", "driver", "rude", "cancel the ride", "rejected", "behaviour", "behavior"],
    "billing / overcharge":       ["charged", "overcharge", "deducted", "double", "money taken", "fare", "expensive", "price", "surge"],
    "refund not given":           ["refund", "money back", "reimburse", "never got my money"],
    "support unresponsive":       ["support", "customer service", "no response", "no one", "help", "complaint", "chat", "agent", "resolve"],
    "app bugs / crashes":         ["crash", "bug", "not working", "freeze", "glitch", "error", "update", "slow", "login", "otp", "verify"],
    "cancellation problems":      ["cancel", "cancelled", "cancellation", "waited", "no captain"],
    "delivery / order issue":     ["order", "delivery", "food", "late", "cold", "wrong item", "missing"],
}

THEME_SOLUTION = {
    "captain / driver behaviour": "Out of scope for code — route to Ops/Trust & Safety",
    "billing / overcharge":       "Charge reconciler (stripe-reconciler) — flags overcharges/double charges",
    "refund not given":           "Refund-triage agent (react_agent + corrective_rag) — auto-resolves refunds",
    "support unresponsive":       "Support-resolution agent (dev_team + prompt-guard) — real answers, not canned",
    "app bugs / crashes":         "Route to mobile eng — but agent can auto-triage & tag these tickets",
    "cancellation problems":      "Dispute agent — checks cancellation/fee logic vs customer report",
    "delivery / order issue":     "Order-issue triage agent (react_agent + corrective_rag)",
}


def classify(text):
    t = text.lower()
    scores = {theme: sum(1 for k in kws if k in t) for theme, kws in THEME_KEYWORDS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "other / unclear"


def main():
    with open("careem_reviews.json") as f:
        data = json.load(f)

    total = len(data)
    stars = [r["stars"] for r in data if r.get("stars")]
    avg = sum(stars) / len(stars)
    dist = Counter(stars)
    dates = [r["date"] for r in data if r.get("date")]
    negative = [r for r in data if r.get("stars") and r["stars"] <= 2]

    line = "=" * 72
    print(line)
    print(f"  CAREEM FEEDBACK ANALYSIS — {total} real Google Play reviews (AE)")
    print(f"  Collected {min(dates)} to {max(dates)}  |  source: Google Play, com.careem.acma")
    print(line)
    print(f"\n  Overall average rating : {avg:.2f} / 5")
    print("  Star distribution:")
    for s in (5, 4, 3, 2, 1):
        n = dist.get(s, 0)
        bar = "#" * round(40 * n / total)
        print(f"    {s}* {bar:40} {n:3}  ({100*n/total:.0f}%)")
    neg_pct = 100 * len(negative) / total
    print(f"\n  Negative reviews (1-2*): {len(negative)} ({neg_pct:.0f}% of all reviews)")
    print("  --> analysing what those unhappy customers actually complain about:\n")

    counts = defaultdict(int)
    examples = {}
    for r in negative:
        theme = classify(r["text"])
        counts[theme] += 1
        if theme not in examples and len(r["text"]) < 160:
            examples[theme] = r["text"]

    print(line)
    print("  TOP COMPLAINT THEMES AMONG UNHAPPY CUSTOMERS")
    print(line)
    ranked = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)
    nneg = len(negative)
    for theme, n in ranked:
        pct = 100 * n / nneg
        bar = "#" * round(30 * n / nneg)
        print(f"\n  {theme.upper()}  —  {n}/{nneg} ({pct:.0f}%)")
        print(f"    {bar}")
        ex = examples.get(theme)
        if ex:
            print(f'    e.g. "{ex}"')
        print(f"    -> {THEME_SOLUTION.get(theme, '')}")

    actionable = [(t, n) for t, n in ranked if THEME_KEYWORDS.get(t) and "Out of scope" not in THEME_SOLUTION.get(t, "")]
    print("\n" + line)
    if actionable:
        top = actionable[0]
        print(f"  HIGHEST-IMPACT BUILD: {top[0]} ({100*top[1]/nneg:.0f}% of complaints)")
        print(f"  -> {THEME_SOLUTION.get(top[0])}")
    print(line)


if __name__ == "__main__":
    main()

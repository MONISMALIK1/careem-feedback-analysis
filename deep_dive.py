"""
Deep dive into the negative reviews: find the most common concrete issue by
phrase frequency, not coarse buckets. Prints top keywords, top bigrams/trigrams,
and a sample of real negative reviews to read directly.
"""
import json, re
from collections import Counter

with open("careem_reviews.json") as f:
    data = json.load(f)

neg = [r for r in data if r.get("stars") and r["stars"] <= 2]
print(f"{len(neg)} negative reviews (1-2 stars)\n")

STOP = set("""a an the and or but if then of to in on at for with from by is are was
were be been being this that these those it its as i you he she they we my your our
their me him her them so not no do does did have has had will would can could should
my im i'm me u ur app careem very too much get got also even still just more most only
than then there here when what which who how why all any out about into your you're
out got app's app. it's don't can't""".split())

def words(t):
    return [w for w in re.findall(r"[a-z']+", t.lower()) if w not in STOP and len(w) > 2]

uni, bi, tri = Counter(), Counter(), Counter()
for r in neg:
    ws = words(r["text"])
    uni.update(ws)
    bi.update(zip(ws, ws[1:]))
    tri.update(zip(ws, ws[1:], ws[2:]))

print("=== Top single words ===")
for w, c in uni.most_common(30):
    print(f"  {c:3}  {w}")

print("\n=== Top 2-word phrases ===")
for (a, b), c in bi.most_common(25):
    if c >= 3:
        print(f"  {c:3}  {a} {b}")

print("\n=== Top 3-word phrases ===")
for (a, b, d), c in tri.most_common(20):
    if c >= 2:
        print(f"  {c:3}  {a} {b} {d}")

print("\n=== 40 sample negative reviews (read these) ===")
for r in neg[:40]:
    txt = r["text"].replace("\n", " ").strip()
    print(f"  [{r['stars']}*] {txt[:150]}")

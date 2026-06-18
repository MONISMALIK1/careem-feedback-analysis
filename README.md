# Careem Customer Feedback Analysis

Proof-of-work: I scraped **400 real Careem reviews** from the Google Play Store
(AE, May–June 2026) and ran a transparent analysis of what customers actually
complain about — then mapped each pain to a concrete fix.

> **Why I built this.** Before applying to Careem I wanted to ground my pitch in
> evidence, not opinions. This is a reproducible pipeline: scrape real reviews →
> classify them with an explainable model → rank the pain points → map each to a
> prototype. Run it yourself and you'll get the same numbers.

## Run it

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python scrape_reviews.py   # pulls 400 fresh reviews -> careem_reviews.json
python3 analyze.py                    # prints the analysis (zero deps)
```

## Headline findings (400 reviews, com.careem.acma, AE)

- **Average rating: 1.85 / 5** — 74% of reviews are 1-star.
- **78% of reviews are negative (1–2 stars).**
- Among unhappy customers, the top *actionable* theme is **unresponsive support
  (18%)**, followed by **delivery/order issues (15%)** and **refunds/billing**.

The data confirms the hypothesis from my smaller pilot: Careem's biggest fixable
pain isn't the rides — it's **support and resolution**.

## How the analysis works (no black box)

`analyze.py` tags each negative review into a theme using a keyword model where
every rule is visible in the source. For each theme it reports the share of
complaints, a real example quote, and the prototype that addresses it:

| Theme | Share of complaints | Fix |
|---|---|---|
| Support unresponsive | 18% | Support-resolution agent (`dev_team` + `prompt-guard`) |
| Delivery / order issue | 15% | Order-issue triage agent (`react_agent` + `corrective_rag`) |
| Billing / overcharge | 7% | Charge reconciler (`stripe-reconciler`) |
| Refund not given | 4% | Refund-triage agent (`react_agent` + `corrective_rag`) |

## Files

- `scrape_reviews.py` — pulls real reviews from Google Play (free, no API key)
- `careem_reviews.json` — the 400-review dataset (the receipts)
- `analyze.py` — transparent classifier + report

## What I'd do with real access at Careem

This is public-review analysis. Inside Careem I'd run the same pipeline over
real support tickets to size each theme precisely, then ship the
support-resolution agent against the biggest one — with injection guards and a
cost kill-switch already built into my other repos.

— Monis Malik · github.com/MONISMALIK1 · Dubai, available on-site

---
name: short-form-video-earnings
description: Turn monthly short-form views into an estimated earnings range for YouTube Shorts or TikTok Creator Rewards, and work out how many views $100, $500 or $1,000 a month actually takes. Use when someone asks how much Shorts or TikTok pay, how many views they need to earn $100 a month, or whether Shorts alone can pay the bills.
---

# Short-Form Video Earnings

How much Shorts and TikTok actually pay — and how many views $100 a month takes. The two questions belong together: a million Shorts views sounds like a lot until it pays $30–$170, and the fix is the same as for long videos (views that people actually watch through, pointed at something that pays better).

## Use the script — do not do the maths by hand

```bash
python3 scripts/short_form_earnings.py --views 1000000 --platform shorts --audience mixed
```

Flags (defaults are the web calculator's defaults):

- `--views`: monthly views (default 1,000,000). For Shorts: **engaged** views from YouTube Studio, not the public count — since March 31, 2025 the public count includes every play and replay, but YouTube pays on engaged views. For TikTok: **qualified** views, not the number on the video.
- `--platform`: `shorts` or `tiktok` (default `shorts`).
- `--audience`: `mixed`, `us` (US/UK/Canada/Australia) or `low` (India, Southeast Asia, Latin America) — Shorts only, ignored for TikTok (default `mixed`).
- `--rpm`: your own RPM per 1,000 views, e.g. `0.10` — overrides the published range with a single number. Find yours in YouTube Studio under Analytics, Revenue, filtered to Shorts — or your TikTok Creator Rewards dashboard.
- `--json`: machine-readable output.

## The formula

Same as the web calculator — the script replicates it exactly:

1. Earnings = monthly views ÷ 1,000 × RPM (low–high).
2. Views needed for $X = $X ÷ RPM × 1,000, shown at both ends of the range.
3. With a custom RPM the result is a single number, not a range.

Rates (planning ranges from the calculator page, checked November 21, 2026 — not platform-published rates, not guarantees): Shorts mixed $0.03–$0.17, US-heavy $0.07–$0.33, low-RPM countries $0.01–$0.05 per 1,000 views; TikTok Creator Rewards $0.40–$1.00 per 1,000 qualified views. Sources: AIR Media-Tech's study of 274 monetized channels (September 2026) and country RPM data (November 2026); TikTok's range is creator-reported 2026 data — TikTok publishes no fixed rate.

## Worked examples (verified)

The calculator's own examples, re-computed from their inputs:

```bash
python3 scripts/short_form_earnings.py
# -> Estimated earnings per month: $30.00 - $170.00 ($0.03 - $0.17 per 1,000 views, YouTube Shorts, mixed countries)
#    Views needed for $100 a month: 588,235 - 3,333,333
#    Views needed for $500 a month: 2,941,176 - 16,666,667
#    Views needed for $1,000 a month: 5,882,353 - 33,333,333

python3 scripts/short_form_earnings.py --platform tiktok
# -> Estimated earnings per month: $400.00 - $1000.00 ($0.40 - $1.00 per 1,000 views, TikTok Creator Rewards, qualified views)
#    Views needed for $100 a month: 100,000 - 250,000

python3 scripts/short_form_earnings.py --audience us
# -> $70.00 - $330.00 for the same million views

python3 scripts/short_form_earnings.py --views 500000
# -> $15.00 - $85.00 — half a million Shorts views pays less than one long-form video's afternoon
```

That is the honest picture: Shorts pay a few percent of the long-form rate per view. The same million views pays roughly $2,300 at the median long-form RPM against $70–$200 for Shorts. Shorts are worth doing for discovery — our own Shorts point viewers at the long videos — but as a sole income source they need tens of millions of views a month.

## Rules

- Quote the range, never a single number, unless the user gave their own RPM. Rates depend on niche, audience country and retention, and no platform publishes what a channel will earn.
- Shorts views never count toward YPP watch hours — only long-form watch time does. The Shorts path to YPP is 20 million qualified Shorts views in 90 days (from February 1, 2027, alongside 1,000 subscribers and 8,000 watch hours as the alternative bar). Say so explicitly when Shorts numbers are large.
- TikTok pays only on qualified views from videos 60 seconds or longer — a 48-second video earns nothing from Rewards no matter how many times it is watched. Creator Rewards eligibility: at least 10,000 followers, at least 100,000 video views in the last 30 days, owner aged 18 or older, good standing.
- Use engaged views for Shorts and qualified views for TikTok, never the public view count. If the user only has the public count, say the estimate is an upper bound.
- Music is the one exception on Shorts: small music channels reached $1.48 per 1,000 views in the AIR study, several times any other niche, thanks to Content ID — the ranges above do not include it.
- Re-check the rates before quoting them to anyone; they are planning estimates from November 2026 and they move.

## Links

- Web calculator: https://aitoolspay.com/tools/short-form-video-earnings-calculator/
- Standalone calculator: https://bk412008.github.io/ai-tools-that-pay/short-form-video-earnings-calculator.html
- Channel: https://www.youtube.com/@PayWithAITools
- Long-form side of the same question (views to dollars, months to YPP): https://aitoolspay.com/tools/youtube-earnings-calculator/

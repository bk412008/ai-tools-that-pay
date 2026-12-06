---
name: youtube-earnings
description: Turn monthly long-form views, average view duration and niche into an estimated ad-revenue range, monthly watch hours, and months to YouTube Partner Programme eligibility (1,000 subscribers + 4,000 or 8,000 public watch hours). Use when someone asks how much YouTube views pay, how long until a channel can be monetised, or whether a niche is worth making videos in.
---

# YouTube Earnings

How much views pay — and how far a channel is from getting paid at all. The two questions belong together: a channel earning $3 a month is usually also hundreds of months from YPP, and the fix for both is the same (more views that people actually watch through).

## Use the script — do not do the maths by hand

```bash
python3 scripts/youtube_earnings.py --views 350 --duration 1.25 --niche ai --subs 271 --hours 7.3 --sub-growth 0
```

Flags (defaults are this channel's own real numbers, Studio pull Dec 2, 2026 — change them for any other channel):

- `--views`: monthly long-form views (default 350). Long-form only (over 60 seconds).
- `--duration`: average view duration in minutes (default 1.25). Studio > Analytics > Overview.
- `--niche`: `ai`, `finance`, `entertainment` or `music` (default `ai`).
- `--shorts`: monthly Shorts views (default 0). Reported separately — Shorts do not count toward YPP watch hours and their ad revenue is not in the estimate.
- `--subs`: current subscribers (default 271).
- `--hours`: current public watch hours in the last 12 months (default 7.3). Studio > Monetization > Earn; enter 0 if you do not know it yet.
- `--sub-growth`: new subscribers per month (default 0).
- `--json`: machine-readable output.

## The formula

Same as the web calculator — the script replicates it exactly:

1. Revenue range = monthly views ÷ 1,000 × niche rate (low–high).
2. Watch hours/month = monthly views × avg view duration (min) ÷ 60.
3. Progress % = current ÷ target, capped at 100 (targets: 1,000 subs, 4,000 hours, 8,000 hours).
4. Months to a target = remaining ÷ monthly pace, 1 decimal; "already reached" when nothing remains, "no pace entered" when the pace is zero.

Niche rates (third-party planning estimates from the workspace notes, checked November 20, 2026 — not YouTube's published rates, not guarantees): AI tools / tech CPM $8–$20, finance / business CPM $18–$45, general entertainment CPM $4–$10, music RPM $1–$3.

## Worked example (verified) — this channel's own numbers

Studio pull Dec 2, 2026 (28 days to Nov 30): 350 views, 7.3 watch hours, 271 subscribers, net 0 new subscribers. Average view duration is derived, not guessed: 7.3 hours ÷ 350 views = 1.25 minutes. The 12-month watch-hours figure is not in that pull, so the 28-day 7.3 hours is used as the floor — the true 12-month total is a little higher.

```bash
python3 scripts/youtube_earnings.py
# -> Estimated monthly ad revenue (long-form): $2.80 to $7.00 (CPM $8-$20, estimated)
#    Creator-kept at YouTube's 55% split: about $1.54 to $3.85
#    Watch hours per month: 7.3
#    Progress: 27.1% of 1,000 subscribers, 0.2% of 4,000 watch hours, 0.1% of 8,000 watch hours
#    Time to 1,000 subscribers: no pace entered — add your monthly growth above.
#    Time to 4,000 watch hours: about 547.6 months at your current pace.
#    Time to 8,000 watch hours: about 1096.1 months at your current pace.
```

That is the honest picture: at the current pace the channel is 45 years from 4,000 hours. The diagnosis from Dec 2 stands — the bottleneck is views and retention, not the calculator. Nothing here is a promise; it is what the current numbers project.

## A growing channel, for contrast

```bash
python3 scripts/youtube_earnings.py --views 50000 --duration 4.0 --subs 800 --hours 1200 --sub-growth 150
# -> Estimated monthly ad revenue (long-form): $400.00 to $1000.00 (CPM $8-$20, estimated)
#    Creator-kept at YouTube's 55% split: about $220.00 to $550.00
#    Watch hours per month: 3333.3
#    Progress: 80.0% of 1,000 subscribers, 30.0% of 4,000 watch hours, 15.0% of 8,000 watch hours
#    Time to 1,000 subscribers: about 1.3 months. Time to 4,000 watch hours: about 0.8 months.
```

## Rules

- Quote the creator-kept range, not just the gross range. For the CPM niches the calculator's range is the gross ad-spend side; YouTube's published long-form split gives the creator 55%, so the realistic figure is about 55% of it. Music uses RPM, which is already what the creator keeps — no adjustment.
- Never present a range as a guarantee. Rates depend on audience, country and time of year, and YouTube does not publish a channel's rate in advance.
- Shorts views never count toward YPP watch hours. A channel can have millions of Shorts views and still be at 0% of the hours bar — say so explicitly when Shorts numbers are large.
- Both bars matter: 1,000 subscribers AND the hours bar. The old bar is 4,000 hours; the post-February-2027 bar is 8,000 hours (or 20M Shorts views in 90 days). YPP review itself takes about a month, and the last safe apply under the old bar is around December 31, 2026.
- The niche rate is the biggest lever in the estimate — finance pays roughly twice AI tools per 1,000 views, music pays a tenth — but a high-CPM niche with no views still earns nothing. Views first, niche second.
- Re-check the niche rates before quoting them to anyone; they are planning estimates from November 2026 and they move.

## Links

- Web calculator: https://aitoolspay.com/tools/youtube-earnings-calculator/
- Standalone calculator: https://bk412008.github.io/ai-tools-that-pay/youtube-earnings-calculator.html
- Channel: https://www.youtube.com/@PayWithAITools
- Freelance rate (the other side of the same question — what your hour has to earn): https://aitoolspay.com/tools/freelance-rate-calculator/

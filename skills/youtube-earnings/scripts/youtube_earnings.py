#!/usr/bin/env python3
"""YouTube earnings calculator — views to dollars, and time to YPP.

Turns monthly long-form views, average view duration and niche into an
estimated ad-revenue range, monthly watch hours, and progress toward the
YouTube Partner Programme (1,000 subscribers + 4,000 or 8,000 public
watch hours in 12 months).

The maths replicates the web calculator at
https://aitoolspay.com/tools/youtube-earnings-calculator/ exactly:

  revenue low/high = monthly views / 1000 x niche rate low/high
  watch hours/month = monthly views x avg view duration (min) / 60
  progress % = current / target, capped at 100
  months to a target = remaining / monthly pace, 1 decimal;
    "already reached" when nothing remains,
    "no pace entered" when the monthly pace is zero

Niche rates (third-party planning estimates from the workspace notes,
checked November 20, 2026 — not YouTube's published rates, not
guarantees): AI tools / tech CPM $8-20, finance / business CPM $18-45,
general entertainment CPM $4-10, music RPM $1-3.

One honest correction the script adds on top of the calculator: for the
CPM niches the range above is the gross ad-spend side. YouTube's
published long-form split gives the creator 55% of ad revenue, so the
creator-kept estimate is about 55% of the range. Music uses RPM, which
is already what the creator keeps, so no adjustment there. Shorts views
are reported separately: they do not count toward YPP watch hours and
their ad revenue is not in the estimate.

Examples (all verified against the web calculator's formula):
  The channel's own numbers, Studio pull Dec 2, 2026 (28 days to Nov 30):
  350 views, 1.25 min avg view duration (7.3 watch hours / 350 views),
  AI niche, 271 subs, 7.3 watch hours, 0 new subs/month
  -> revenue $2.80-$7.00/mo (creator-kept about $1.54-$3.85),
     7.3 watch hours/mo, 27.1% of 1,000 subs, 0.2% of 4,000 hours,
     547.6 months to 4,000 hours at the current pace
  50,000 views, 4.0 min, AI niche, 800 subs, 1,200 hours, +150 subs/mo
  -> revenue $400.00-$1,000.00/mo, 3,333.3 watch hours/mo,
     1.3 months to 1,000 subs, 0.8 months to 4,000 hours
"""
import argparse
import json
import sys
from decimal import Decimal, ROUND_HALF_UP

RATES = {
    "ai": (Decimal("8"), Decimal("20"), "CPM"),
    "finance": (Decimal("18"), Decimal("45"), "CPM"),
    "entertainment": (Decimal("4"), Decimal("10"), "CPM"),
    "music": (Decimal("1"), Decimal("3"), "RPM"),
}

CREATOR_SHARE = Decimal("0.55")  # YouTube's published long-form split


def D(value):
    return Decimal(str(value))


def money(value):
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def pct(part, whole):
    if whole <= 0:
        return Decimal("0")
    return min(Decimal("100"), (part / whole) * 100)


def months_to(remaining, pace):
    if remaining <= 0:
        return "already reached"
    if pace <= 0:
        return "no pace entered — add your monthly growth above"
    return "about %.1f months at your current pace" % (remaining / pace)


def calculate(views, duration, niche, shorts=0, subs=0, hours=0,
              sub_growth=0):
    views, duration = D(views), D(duration)
    subs, hours = D(subs), D(hours)
    sub_growth = D(sub_growth)
    low, high, label = RATES[niche]
    rev_low = views / 1000 * low
    rev_high = views / 1000 * high
    watch_hours = views * duration / 60
    if label == "CPM":
        kept_low, kept_high = money(rev_low * CREATOR_SHARE), \
            money(rev_high * CREATOR_SHARE)
    else:  # RPM is already what the creator keeps
        kept_low, kept_high = money(rev_low), money(rev_high)
    return {
        "niche": niche,
        "rate_label": label,
        "rate_low": low,
        "rate_high": high,
        "revenue_low": money(rev_low),
        "revenue_high": money(rev_high),
        "creator_kept_low": kept_low,
        "creator_kept_high": kept_high,
        "watch_hours_per_month": watch_hours.quantize(
            Decimal("0.1"), rounding=ROUND_HALF_UP),
        "shorts_views": D(shorts),
        "subs_pct": pct(subs, 1000).quantize(
            Decimal("0.1"), rounding=ROUND_HALF_UP),
        "hours_4000_pct": pct(hours, 4000).quantize(
            Decimal("0.1"), rounding=ROUND_HALF_UP),
        "hours_8000_pct": pct(hours, 8000).quantize(
            Decimal("0.1"), rounding=ROUND_HALF_UP),
        "months_to_1000_subs": months_to(1000 - subs, sub_growth),
        "months_to_4000_hours": months_to(4000 - hours, watch_hours),
        "months_to_8000_hours": months_to(8000 - hours, watch_hours),
    }


def main(argv=None):
    p = argparse.ArgumentParser(
        description="YouTube earnings and time-to-YPP calculator.")
    p.add_argument("--views", type=float, default=350,
                   help="monthly long-form views (default 350)")
    p.add_argument("--duration", type=float, default=1.25,
                   help="average view duration in minutes (default 1.25)")
    p.add_argument("--niche", default="ai",
                   choices=sorted(RATES),
                   help="ai, finance, entertainment or music (default ai)")
    p.add_argument("--shorts", type=float, default=0,
                   help="monthly Shorts views (default 0)")
    p.add_argument("--subs", type=float, default=271,
                   help="current subscribers (default 271)")
    p.add_argument("--hours", type=float, default=7.3,
                   help="current public watch hours, last 12 months "
                        "(default 7.3)")
    p.add_argument("--sub-growth", type=float, default=0,
                   help="new subscribers per month (default 0)")
    p.add_argument("--json", action="store_true",
                   help="machine-readable output")
    a = p.parse_args(argv)
    r = calculate(a.views, a.duration, a.niche, a.shorts, a.subs,
                  a.hours, a.sub_growth)
    if a.json:
        print(json.dumps({k: str(v) for k, v in r.items()}, indent=2))
        return 0
    print("Estimated monthly ad revenue (long-form): "
          "$%s to $%s (%s $%s-$%s, estimated)"
          % (r["revenue_low"], r["revenue_high"], r["rate_label"],
             r["rate_low"], r["rate_high"]))
    if r["rate_label"] == "CPM":
        print("Creator-kept at YouTube's 55%% split: about $%s to $%s"
              % (r["creator_kept_low"], r["creator_kept_high"]))
    print("Watch hours per month: %s" % r["watch_hours_per_month"])
    print("Shorts views this month: %s — Shorts views do not count "
          "toward watch hours, and Shorts ad revenue is not included "
          "above." % r["shorts_views"])
    print("Progress: %s%% of 1,000 subscribers, %s%% of 4,000 watch "
          "hours, %s%% of 8,000 watch hours"
          % (r["subs_pct"], r["hours_4000_pct"], r["hours_8000_pct"]))
    print("Time to 1,000 subscribers: %s. "
          "Time to 4,000 watch hours: %s. "
          "Time to 8,000 watch hours: %s."
          % (r["months_to_1000_subs"], r["months_to_4000_hours"],
             r["months_to_8000_hours"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Short-form video earnings estimator — Shorts & TikTok pay per 1,000 views.

Turns monthly short-form views into an estimated earnings range, and
works out how many views $100 / $500 / $1,000 a month actually takes:

  earnings = monthly views x RPM / 1,000
  views needed for $X = $X / RPM x 1,000 (shown at both ends of the range)

Money math uses Decimal with half-up rounding so the results match the
web calculator at
https://aitoolspay.com/tools/short-form-video-earnings-calculator/
exactly. The worked examples on that page are re-computed from their
own inputs, not copied as fixed numbers.

Rates (planning ranges from the calculator page, checked Nov 21, 2026 —
not platform-published rates, not guarantees):
  YouTube Shorts, mixed countries .... $0.03-$0.17 per 1,000 views
  YouTube Shorts, US-heavy audience .. $0.07-$0.33 per 1,000 views
  YouTube Shorts, low-RPM countries .. $0.01-$0.05 per 1,000 views
  TikTok Creator Rewards ............. $0.40-$1.00 per 1,000 qualified views

Examples (all verified against the web calculator):
  1,000,000 Shorts views, mixed audience
  -> $30.00-$170.00/mo; $100/mo takes 588,235-3,333,333 views
  1,000,000 TikTok qualified views
  -> $400.00-$1,000.00/mo; $100/mo takes 100,000-250,000 qualified views
  1,000,000 Shorts views, US-heavy audience -> $70.00-$330.00/mo
  500,000 Shorts views, mixed audience -> $15.00-$85.00/mo
"""
import argparse
import json
import sys
from decimal import Decimal, ROUND_HALF_UP

RATES = {
    ("shorts", "mixed"): (Decimal("0.03"), Decimal("0.17")),
    ("shorts", "us"): (Decimal("0.07"), Decimal("0.33")),
    ("shorts", "low"): (Decimal("0.01"), Decimal("0.05")),
    ("tiktok", "mixed"): (Decimal("0.40"), Decimal("1.00")),
}

RATE_LABELS = {
    ("shorts", "mixed"): "YouTube Shorts, mixed countries",
    ("shorts", "us"): "YouTube Shorts, US-heavy audience",
    ("shorts", "low"): "YouTube Shorts, low-RPM countries",
    ("tiktok", "mixed"): "TikTok Creator Rewards, qualified views",
}

TARGETS = (Decimal("100"), Decimal("500"), Decimal("1000"))


def D(value):
    return Decimal(str(value))


def money(value):
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def whole(value):
    return int(value.to_integral_value(rounding=ROUND_HALF_UP))


def views_for(amount, rpm):
    return whole(amount / rpm * 1000)


def calculate(views, platform="shorts", audience="mixed", rpm=None):
    views = D(views)
    if rpm is not None:
        rpm = D(rpm)
        earn = money(views * rpm / 1000)
        result = {
            "platform": platform,
            "rate_label": RATE_LABELS[(platform, "mixed")]
            if platform == "tiktok" else RATE_LABELS[(platform, audience)],
            "custom_rpm_per_1000": money(rpm),
            "monthly_earnings": earn,
            "views_for_100_per_month": views_for(TARGETS[0], rpm)
            if rpm > 0 else None,
            "views_for_500_per_month": views_for(TARGETS[1], rpm)
            if rpm > 0 else None,
            "views_for_1000_per_month": views_for(TARGETS[2], rpm)
            if rpm > 0 else None,
        }
        return result
    low, high = RATES[(platform, audience)]
    result = {
        "platform": platform,
        "rate_label": RATE_LABELS[(platform, audience)],
        "rpm_low_per_1000": money(low),
        "rpm_high_per_1000": money(high),
        "monthly_earnings_low": money(views * low / 1000),
        "monthly_earnings_high": money(views * high / 1000),
        "views_for_100_per_month": (views_for(TARGETS[0], high),
                                     views_for(TARGETS[0], low)),
        "views_for_500_per_month": (views_for(TARGETS[1], high),
                                     views_for(TARGETS[1], low)),
        "views_for_1000_per_month": (views_for(TARGETS[2], high),
                                      views_for(TARGETS[2], low)),
    }
    return result


def main(argv=None):
    p = argparse.ArgumentParser(
        description="Short-form video earnings estimate (USD per month).")
    p.add_argument("--views", type=float, default=1000000,
                   help="monthly views (default 1000000). For Shorts: "
                        "engaged views, not the public count. For TikTok: "
                        "qualified views, not the public count.")
    p.add_argument("--platform", choices=["shorts", "tiktok"],
                   default="shorts",
                   help="platform (default shorts)")
    p.add_argument("--audience", choices=["mixed", "us", "low"],
                   default="mixed",
                   help="Shorts audience mix: mixed, us (US/UK/CA/AU), or "
                        "low (India/SE Asia/LatAm). Ignored for TikTok "
                        "(default mixed)")
    p.add_argument("--rpm", type=float, default=None,
                   help="your own RPM per 1,000 views, e.g. 0.10 — "
                        "overrides the published range with a single number")
    p.add_argument("--json", action="store_true",
                   help="print the result as JSON")
    args = p.parse_args(argv)
    if args.views < 0:
        p.error("--views must be >= 0")
    if args.rpm is not None and args.rpm < 0:
        p.error("--rpm must be >= 0")
    if args.views == 0:
        print("Enter monthly views above 0 — with no views there is "
              "nothing to estimate.")
        return 0
    r = calculate(args.views, args.platform, args.audience, args.rpm)
    if args.json:
        print(json.dumps({k: (str(v) if isinstance(v, Decimal) else v)
                          for k, v in r.items()}, indent=2))
        return 0
    if args.rpm is not None:
        lines = [
            f"Estimated earnings per month: ${r['monthly_earnings']} "
            f"(your own RPM: ${r['custom_rpm_per_1000']} per 1,000 views, "
            f"{r['rate_label']})",
            f"Views needed for $100 a month: "
            f"{r['views_for_100_per_month']:,}",
            f"Views needed for $500 a month: "
            f"{r['views_for_500_per_month']:,}",
            f"Views needed for $1,000 a month: "
            f"{r['views_for_1000_per_month']:,}",
            "Using your own RPM from Studio or your Rewards dashboard — "
            "this is the most honest estimate, because it is your rate, "
            "not a published range.",
        ]
    else:
        lo, hi = r["views_for_100_per_month"]
        lo5, hi5 = r["views_for_500_per_month"]
        lo10, hi10 = r["views_for_1000_per_month"]
        lines = [
            f"Estimated earnings per month: "
            f"${r['monthly_earnings_low']} - ${r['monthly_earnings_high']} "
            f"(${r['rpm_low_per_1000']} - ${r['rpm_high_per_1000']} per "
            f"1,000 views, {r['rate_label']})",
            f"Views needed for $100 a month: {lo:,} - {hi:,}",
            f"Views needed for $500 a month: {lo5:,} - {hi5:,}",
            f"Views needed for $1,000 a month: {lo10:,} - {hi10:,}",
        ]
        if args.platform == "shorts":
            lines.append(
                "Shorts pay a few percent of the long-form rate per view — "
                "use them for discovery and point viewers at long videos. "
                "Enter your own RPM from YouTube Studio above for the most "
                "honest number.")
        else:
            lines.append(
                "TikTok pays only on qualified views from videos 60 seconds "
                "or longer — the public view count on a video is not the "
                "number that earns. Enter your own RPM from your Rewards "
                "dashboard above for the most honest number.")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())

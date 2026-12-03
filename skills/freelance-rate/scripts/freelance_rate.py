#!/usr/bin/env python3
"""Freelance rate calculator — the hourly rate you actually need to charge.

Works backwards from the income you want, so the rate covers tax,
overhead and the unpaid (non-billable) part of your working time:

  billable hours/year = hours/week x weeks/year x (1 - non-billable %)
  overhead/year       = monthly overhead x 12
  gross needed        = (desired income + overhead/year) / (1 - tax %)
  hourly rate         = gross needed / billable hours/year
  day rate            = hourly rate x 8 (also the one-day minimum project price)
  suggested rate      = hourly rate rounded UP to the nearest $5

Money math uses Decimal with half-up rounding so the results match the
web calculator at https://aitoolspay.com/tools/freelance-rate-calculator/
exactly. The worked example on that page is re-computed from its own
inputs, not copied as a fixed number.

Examples (all verified against the web calculator):
  $60,000 income, 30 h/week, 48 weeks, $200/mo overhead, 25% tax,
  20% non-billable -> $72.22/hr, day rate $577.78, suggested $75/hr
  Same inputs, platform rate $85/hr (Mercor median, Dec 2, 2026)
  -> clears the $72.22 floor by $12.78/hr
  Same inputs, platform rate $19.50/hr (Outlier median, Dec 2, 2026)
  -> falls $52.72/hr short of the floor
"""
import argparse
import json
import sys
from decimal import Decimal, ROUND_CEILING, ROUND_HALF_UP

FIVE = Decimal("5")


def D(value):
    return Decimal(str(value))


def money(value):
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def calculate(income, hours_week, weeks, overhead_mo, tax, nonbill,
              compare_rate=None):
    income, hours_week = D(income), D(hours_week)
    weeks, overhead_mo = D(weeks), D(overhead_mo)
    tax, nonbill = D(tax), D(nonbill)
    billable = hours_week * weeks * (Decimal("1") - nonbill / 100)
    overhead_yr = overhead_mo * 12
    gross = (income + overhead_yr) / (Decimal("1") - tax / 100)
    hourly = gross / billable
    day = hourly * 8
    rounded = (hourly / FIVE).to_integral_value(
        rounding=ROUND_CEILING) * FIVE
    # What you actually take home at the rounded rate, on the same hours.
    take_home_rounded = (rounded * billable * (Decimal("1") - tax / 100)
                         - overhead_yr)
    result = {
        "billable_hours_per_year": billable,
        "overhead_per_year": money(overhead_yr),
        "gross_needed": money(gross),
        "hourly_rate": money(hourly),
        "day_rate": money(day),
        "minimum_project_price": money(day),
        "suggested_rate": money(rounded),
        "take_home_at_suggested_rate": money(take_home_rounded),
        "buffer_at_suggested_rate": money(take_home_rounded - income),
    }
    if compare_rate is not None:
        rate = D(compare_rate)
        result["compared_rate"] = money(rate)
        result["rate_gap_per_hour"] = money(rate - hourly)
        result["meets_floor"] = rate >= hourly
    return result


def main(argv=None):
    p = argparse.ArgumentParser(
        description="Freelance hourly rate you need to charge (USD).")
    p.add_argument("--income", type=float, default=60000,
                   help="desired annual take-home income, USD (default 60000)")
    p.add_argument("--hours-week", type=float, default=30,
                   help="billable hours per week (default 30)")
    p.add_argument("--weeks", type=float, default=48,
                   help="weeks worked per year (default 48)")
    p.add_argument("--overhead-mo", type=float, default=200,
                   help="monthly overhead, USD (default 200)")
    p.add_argument("--tax", type=float, default=25,
                   help="estimated effective tax rate %% (default 25)")
    p.add_argument("--nonbill", type=float, default=20,
                   help="non-billable share of working time %% (default 20)")
    p.add_argument("--compare-rate", type=float, default=None,
                   help="a platform's listed hourly rate to test against "
                        "your floor, e.g. 85 for Mercor's $85/hr median")
    p.add_argument("--json", action="store_true",
                   help="print the result as JSON")
    args = p.parse_args(argv)
    for name in ("income", "hours_week", "weeks", "overhead_mo",
                 "tax", "nonbill"):
        if getattr(args, name) < 0:
            p.error(f"--{name.replace('_', '-')} must be >= 0")
    if args.hours_week > 80 or args.weeks > 52 or args.tax >= 100 \
            or args.nonbill > 100:
        p.error("hours-week <= 80, weeks <= 52, tax < 100, nonbill <= 100")
    if args.compare_rate is not None and args.compare_rate < 0:
        p.error("--compare-rate must be >= 0")
    billable = (args.hours_week * args.weeks
                * (1 - min(args.nonbill, 100) / 100))
    if billable <= 0:
        p.error("billable hours must be above 0 — raise hours-week or "
                "weeks, or lower nonbill")
    r = calculate(args.income, args.hours_week, args.weeks,
                  args.overhead_mo, args.tax, args.nonbill,
                  args.compare_rate)
    if args.json:
        print(json.dumps({k: (str(v) if isinstance(v, Decimal) else v)
                          for k, v in r.items()}, indent=2))
        return 0
    lines = [
        f"Billable hours/year:      {r['billable_hours_per_year']}",
        f"Overhead/year:            ${r['overhead_per_year']}",
        f"Gross income needed:      ${r['gross_needed']}",
        f"Required hourly rate:     ${r['hourly_rate']}",
        f"Day rate (8 hours):       ${r['day_rate']}",
        f"Minimum project price:    ${r['minimum_project_price']}",
        f"Suggested rate:           ${r['suggested_rate']} per hour "
        f"(rounded up to the nearest $5)",
        f"Take-home at that rate:   ${r['take_home_at_suggested_rate']} "
        f"(buffer ${r['buffer_at_suggested_rate']} over target)",
    ]
    if args.compare_rate is not None:
        gap = r["rate_gap_per_hour"]
        if r["meets_floor"]:
            lines.append(
                f"Platform rate ${r['compared_rate']}/hr CLEARS your floor "
                f"by ${gap}/hr.")
        else:
            lines.append(
                f"Platform rate ${r['compared_rate']}/hr falls "
                f"${-gap}/hr SHORT of your floor — it does not cover "
                f"your income, tax and overhead at these hours.")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())

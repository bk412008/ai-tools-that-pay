---
name: freelance-rate
description: Work out the hourly rate a freelancer actually needs to charge from their income goal, billable hours, overhead and tax, and test whether a platform's listed rate clears that floor. Use when someone asks what to charge per hour, whether a gig platform's pay rate is enough, or how much a day rate / minimum project price should be.
---

# Freelance Rate

Work out the rate you need — not the rate everyone else charges. A freelancer's hour has to cover tax, overhead and the unpaid part of the week (admin, pitching, learning), so copying a salary divided by hours leaves you underpaid.

## Use the script — do not do the maths by hand

```bash
python3 scripts/freelance_rate.py --income 60000 --hours-week 30 --weeks 48 --overhead-mo 200 --tax 25 --nonbill 20
```

Flags (defaults are the web calculator's defaults):

- `--income`: desired annual take-home income, USD (default 60000). Take-home, after tax and overhead — not revenue.
- `--hours-week`: billable hours per week (default 30). Hours you can actually bill, not total hours worked.
- `--weeks`: weeks worked per year (default 48 — 4 weeks off).
- `--overhead-mo`: monthly overhead, USD (default 200). Tools, internet, phone, accounting.
- `--tax`: estimated effective tax rate % (default 25).
- `--nonbill`: non-billable share of working time % (default 20).
- `--compare-rate`: a platform's listed hourly rate to test against your floor.
- `--json`: machine-readable output.

## The formula

1. Billable hours/year = hours/week × weeks/year × (1 − non-billable %)
2. Overhead/year = monthly overhead × 12
3. Gross income needed = (desired income + overhead/year) ÷ (1 − tax %)
4. Hourly rate = gross needed ÷ billable hours/year
5. Day rate = hourly rate × 8. Minimum project price = one day rate.
6. Suggested rate = hourly rate rounded **up** to the nearest $5.

## Worked example (verified)

The calculator's own example, re-computed from its inputs — $60,000 income, 30 h/week, 48 weeks, $200/mo overhead, 25% tax, 20% non-billable:

```bash
python3 scripts/freelance_rate.py
# -> Required hourly rate: $72.22, day rate $577.78, suggested $75/hr
#    Take-home at $75/hr: $62,400 — a $2,400 buffer over the $60,000 target
```

An employee's $60,000 salary is about $28.85/hr over 2,080 hours — the freelancer needs $72.22/hr for the same take-home, because only 1,152 of those hours are billable and tax and overhead come out of the rate first. That gap is normal, not greed.

## Test a platform rate against your floor

This is the point of the skill next to the DataAnnotation video: a listed rate is only worth chasing if it clears *your* floor. Use the same $72.22 floor from the example:

```bash
python3 scripts/freelance_rate.py --compare-rate 85
# -> Platform rate $85.00/hr CLEARS your floor by $12.78/hr.
#    (Mercor median, $85/hr across 212 open roles — checked Dec 2, 2026)

python3 scripts/freelance_rate.py --compare-rate 19.50
# -> Platform rate $19.50/hr falls $52.72/hr SHORT of your floor.
#    (Outlier median, $19.50/hr — checked Dec 2, 2026)

python3 scripts/freelance_rate.py --compare-rate 3
# -> falls $69.22/hr SHORT. (Remotasks beginners $3–$6/hr — worker-reported, 2026)
```

Rates from the DataAnnotation alternatives comparison (video 32, checked Dec 2, 2026): Mercor median $85/hr, Alignerr average claim $80/hr, Outlier median $19.50/hr, Remotasks beginners $3–$6/hr, CrowdGen expert ceilings up to $450/hr. These are **listed rates, not guaranteed earnings** — hours are never guaranteed, and per-task projects may not pay rejected work. Re-check each platform's own page before applying; rates move often.

## Rules

- Quote the floor, not just the suggested rate — the user needs to see the billable hours, gross needed and tax/overhead behind it.
- Use the calculated rate as a floor, never as a promise of what clients will pay. If a niche pays below the floor, say what has to change instead: more billable hours, lower overhead, a lower target for now, or a higher-paying niche.
- Never go below the floor for long — that is how freelancers work full time and still fall short.
- Platform fees are not in the formula. If a platform takes a cut, add it to overhead or divide the gross needed by (1 − fee) as well.
- Tax is a rough planning figure, not tax advice — the real rate depends on where the user lives.

## Links

- Web calculator: https://aitoolspay.com/tools/freelance-rate-calculator/
- Video test (DataAnnotation alternatives, pay rates $3–$150/hr): https://www.youtube.com/@PayWithAITools
- AI stack cost (add up tool subscriptions for the overhead line): https://aitoolspay.com/tools/ai-stack-cost-calculator/

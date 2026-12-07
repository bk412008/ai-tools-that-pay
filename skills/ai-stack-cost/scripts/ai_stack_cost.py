#!/usr/bin/env python3
"""AI stack cost calculator — what your AI subscriptions really cost.

Replicates the web calculator at
https://aitoolspay.com/tools/ai-stack-cost-calculator/ exactly: the
same 12 tools, the same monthly vs annual-billing prices (annual =
monthly price when billed yearly), checked November 21, 2026 against
the tools' official pricing pages; CapCut Pro annual
($179.99/year = $15.00/mo) re-checked December 7, 2026. Prices change and vary by country
— re-check before buying. n8n lists in euros; its $20 annual figure
is the US-dollar list price and is approximate on a card statement.

Worked examples (verified against the web calculator):
  ChatGPT Plus + Canva Pro, monthly -> $38.00/mo, $456.00/yr
  ChatGPT Plus + Canva Pro, annual  -> $32.00/mo, $384.00/yr,
                                       saves $72.00/yr
  all 12 tools, annual              -> $177.98/mo, $2,135.76/yr,
                                       saves $767.88/yr
  nothing selected                  -> $0.00
"""
import argparse
import json
from decimal import Decimal, ROUND_HALF_UP

# slug: (display name, monthly-billing price, annual-billing price)
TOOLS = {
    "chatgpt-plus": ("ChatGPT Plus", "20", "20"),
    "claude-pro": ("Claude Pro", "20", "17"),
    "google-ai-pro": ("Google AI Pro", "19.99", "19.99"),
    "make-core": ("Make Core", "16", "12"),
    "zapier-professional": ("Zapier Professional", "29.99", "19.99"),
    "n8n-cloud-starter": ("n8n Cloud Starter", "24", "20"),
    "canva-pro": ("Canva Pro", "18", "12"),
    "capcut-pro": ("CapCut Pro", "19.99", "15.00"),
    "elevenlabs-starter": ("ElevenLabs Starter", "6", "5"),
    "suno-pro": ("Suno Pro", "10", "8"),
    "opusclip-pro": ("OpusClip Pro", "29", "14.50"),
    "vizard-creator": ("Vizard Creator", "29", "14.50"),
}


def money(value):
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def calculate(slugs, billing="monthly"):
    monthly = Decimal("0")
    monthly_if_monthly = Decimal("0")
    picked = []
    for slug in slugs:
        name, m_price, a_price = TOOLS[slug]
        price = Decimal(a_price if billing == "annual" else m_price)
        monthly += price
        monthly_if_monthly += Decimal(m_price)
        picked.append({"slug": slug, "name": name,
                       "price_per_month": money(price)})
    saving = (monthly_if_monthly - monthly) * 12
    return {
        "billing": billing,
        "tool_count": len(picked),
        "tools": picked,
        "monthly_total": money(monthly),
        "yearly_total": money(monthly * 12),
        "annual_billing_saving_per_year": (
            money(saving) if billing == "annual" and saving > 0
            else Decimal("0.00")),
        "prices_checked": "2026-11-21; CapCut annual re-checked 2026-12-07",
    }


def main(argv=None):
    p = argparse.ArgumentParser(
        description="Total monthly/yearly cost of a stack of AI "
                    "tool subscriptions (USD).")
    p.add_argument("--tools", default="chatgpt-plus,canva-pro",
                   help="comma-separated tool slugs, or 'all'. "
                        "Slugs: " + ", ".join(TOOLS) +
                        " (default chatgpt-plus,canva-pro)")
    p.add_argument("--billing", choices=["monthly", "annual"],
                   default="monthly",
                   help="monthly = month-to-month prices; annual = "
                        "monthly price when billed yearly "
                        "(default monthly)")
    p.add_argument("--list", action="store_true",
                   help="list all 12 tools and both prices, then exit")
    p.add_argument("--json", action="store_true",
                   help="print the result as JSON")
    args = p.parse_args(argv)
    if args.list:
        for slug, (name, m_price, a_price) in TOOLS.items():
            print(f"{slug:22s} {name:22s} monthly ${m_price}  "
                  f"annual ${a_price}/mo")
        print("Prices checked 2026-11-21 (CapCut annual re-checked "
              "2026-12-07); re-check before buying.")
        return 0
    raw = args.tools.strip().lower()
    slugs = list(TOOLS) if raw == "all" else [
        s.strip() for s in raw.split(",") if s.strip()]
    unknown = [s for s in slugs if s not in TOOLS]
    if unknown:
        p.error("unknown tool slug(s): " + ", ".join(unknown) +
                " — run with --list to see the 12 slugs")
    slugs = list(dict.fromkeys(slugs))  # de-dupe, keep order
    r = calculate(slugs, args.billing)
    if args.json:
        print(json.dumps(
            {k: (str(v) if isinstance(v, Decimal) else
                 [{kk: (str(vv) if isinstance(vv, Decimal) else vv)
                   for kk, vv in t.items()} for t in v]
                 if k == "tools" else v)
             for k, v in r.items()}, indent=2))
        return 0
    if r["tool_count"] == 0:
        print("No tools selected. Monthly total: $0.00, "
              "yearly total: $0.00.")
        return 0
    lines = [f"Your stack ({r['tool_count']} tools, "
             f"{r['billing']} billing):"]
    for t in r["tools"]:
        lines.append(f"  {t['name']:22s} ${t['price_per_month']}/mo")
    lines.append(f"Monthly total: ${r['monthly_total']}")
    lines.append(f"Yearly total:  ${r['yearly_total']}")
    if r["annual_billing_saving_per_year"] > 0:
        lines.append(
            "Annual billing saves about "
            f"${r['annual_billing_saving_per_year']} a year versus "
            "paying month to month — only worth it for tools you "
            "will still use in six months.")
    lines.append("Prices checked 2026-11-21 against official pricing "
                 "pages (CapCut annual re-checked 2026-12-07); "
                 "re-check before buying.")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

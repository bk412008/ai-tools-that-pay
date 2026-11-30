---
name: etsy-profit
description: Calculate real Etsy profit per sale using verified US fee rates ($0.20 listing, 6.5% transaction, 3% + $0.25 processing). Use when pricing an Etsy listing, comparing free shipping vs charged shipping, checking whether a product is worth selling on Etsy, or working out how many extra orders free shipping needs to break even.
---

# Etsy Profit

Work out what you actually keep from an Etsy sale — every fee shown separately, no guessing. US rates, checked November 21, 2026 against Etsy's own Fees & Payments Policy.

## The fees (US)

| Fee | Rate | Charged on |
|---|---|---|
| Listing fee | $0.20 | Per item sold (also per unit on multi-quantity listings) |
| Transaction fee | 6.5% | Item price + shipping charged to the buyer |
| Payment processing | 3% + $0.25 | Order total (price + shipping) |

Excluded: sales tax (Etsy collects it; no transaction fee on it for US sellers), currency conversion (2.5%), the regulatory operating fee (sources conflict on whether US sellers pay it in 2026 — check your Etsy statement). Offsite Ads is optional, see below.

## Use the script — do not do the maths by hand

```bash
python3 scripts/etsy_profit.py --price 25 --ship-charged 6 --ship-cost 5 --materials 4 --qty 10
```

Flags:

- `--price` (required): sale price per item, USD.
- `--ship-charged`: what the buyer pays for shipping. `0` = free shipping or digital.
- `--ship-cost`: what you actually pay the carrier per item. `0` for digital.
- `--materials`: materials + packaging per item. `0` for purely digital.
- `--qty`: items in the batch (default 1). Batch totals are computed from unrounded per-sale figures.
- `--offsite-ads 12|15`: only when the buyer came from an Etsy Offsite Ad — 12% for shops under $10,000/year, 15% for shops over, capped at $100.
- `--json`: machine-readable output.

## Worked examples (verified)

These three come from the video test and match the web calculator at https://aitoolspay.com/tools/etsy-profit-calculator/ exactly:

```bash
# $25 item, $6 shipping charged, $5 ship cost, $4 materials
python3 scripts/etsy_profit.py --price 25 --ship-charged 6 --ship-cost 5 --materials 4
# -> Net profit per sale: $18.61, margin 60.0%

# Same item, free shipping
python3 scripts/etsy_profit.py --price 25 --ship-charged 0 --ship-cost 5 --materials 4
# -> Net profit per sale: $13.18 — free shipping costs $5.43 per sale here

# $31 item, free shipping (price raised to absorb shipping)
python3 scripts/etsy_profit.py --price 31 --ship-charged 0 --ship-cost 5 --materials 4
# -> Net profit per sale: $18.61 — same profit as the $25 + $6 shipping setup
```

## The free-shipping question

Free shipping is not free — it moves the shipping cost from the buyer to your margin. Compare the two profits and work out the break-even:

- Profit with shipping charged / profit with free shipping = orders needed. In the example above: $18.61 / $13.18 = 1.41 — free shipping needs **~41% more orders** to make the same money. Say that number plainly; do not claim free shipping "always wins".

## Rules

- Quote the fee breakdown, not just the final profit — the seller needs to see where the money goes.
- If the price is under $15, say so: the two flat fees ($0.20 + $0.25) eat a large share of cheap items. Digital products and $15+ items are where the margin survives.
- Rates are US. UK processing is 4% + £0.20, Eurozone 4% + €0.30 — if the seller is outside the US, say the processing line is an estimate.
- Never invent a fee. If a cost is unknown (e.g. actual shipping), ask for it or state the assumption.
- Re-check the rates before pricing for real — fees change. The web calculator above is the reference.

## Links

- Web calculator: https://aitoolspay.com/tools/etsy-profit-calculator/
- Etsy seller guide: https://aitoolspay.com/strategies/etsy-ai-tools/
- Video test ("Etsy Free Shipping: The $5.43 Mistake"): https://www.youtube.com/@PayWithAITools

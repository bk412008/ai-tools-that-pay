---
name: ai-stack-cost
description: Add up what a stack of AI tool subscriptions really costs per month and per year, monthly vs annual billing, for 12 priced tools (ChatGPT Plus, Claude Pro, Google AI Pro, Make, Zapier, n8n, Canva, CapCut, ElevenLabs, Suno, OpusClip, Vizard). Use when someone asks what their AI tools cost in total, whether annual billing is worth it, or which subscriptions to cut.
---

# AI Stack Cost

AI tools are paid one at a time, so the total never feels real until
the card statement arrives. All 12 tools here have a free plan or
free tier: start free, and only pay for the tool whose free limit is
the bottleneck in work already being done. Rule of thumb from
testing: if you have not hit the free limit in the last seven days,
you do not need the paid plan yet.

## Use the script — do not do the maths by hand

```bash
python3 scripts/ai_stack_cost.py --tools chatgpt-plus,canva-pro --billing annual
python3 scripts/ai_stack_cost.py --list   # all 12 tools, both prices
```

Flags:

- `--tools`: comma-separated slugs, or `all` (default `chatgpt-plus,canva-pro`). Slugs: `chatgpt-plus`, `claude-pro`, `google-ai-pro`, `make-core`, `zapier-professional`, `n8n-cloud-starter`, `canva-pro`, `capcut-pro`, `elevenlabs-starter`, `suno-pro`, `opusclip-pro`, `vizard-creator`.
- `--billing`: `monthly` (month-to-month prices, default) or `annual` (monthly price when billed yearly).
- `--list`: print every tool with both prices, then exit.
- `--json`: machine-readable output.

## Prices

Checked November 21, 2026 against each tool's official pricing page;
CapCut Pro annual re-checked December 7, 2026.
Monthly / annual-billing per month: ChatGPT Plus $20/$20, Claude Pro
$20/$17, Google AI Pro $19.99/$19.99, Make Core $16/$12, Zapier
Professional $29.99/$19.99, n8n Cloud Starter $24/$20 (n8n lists
€20; the dollar figure is approximate), Canva Pro $18/$12, CapCut
Pro $19.99/$15.00 ($179.99/year), ElevenLabs Starter $6/$5, Suno Pro $10/$8,
OpusClip Pro $29/$14.50, Vizard Creator $29/$14.50. Prices change
and vary by country — re-check before buying, and say the check date
when quoting a total.

## Worked examples (verified against the web calculator)

```bash
python3 scripts/ai_stack_cost.py
# ChatGPT Plus + Canva Pro, monthly: $38.00/mo, $456.00/yr

python3 scripts/ai_stack_cost.py --billing annual
# Same stack, annual billing: $32.00/mo, $384.00/yr, saves $72/yr

python3 scripts/ai_stack_cost.py --tools all --billing annual
# All 12 tools, annual: $177.98/mo, $2,135.76/yr, saves $767.88/yr
# versus paying month to month
```

Starter stacks that stay under $35/month on annual billing: writer
(ChatGPT Plus + Canva Pro, $32), automation (Make Core + ChatGPT
Plus, $32), video (CapCut Pro + OpusClip Pro, $29.50).

## Rules

- Annual billing is cheaper per month only if the tool is still used in six months. Paying monthly for three months to test costs less than paying annually and quitting after two. OpusClip and Vizard show the biggest annual saving ($174/yr each) and the biggest lock-in risk.
- Pay in this order: first the tool that earns money or saves hours every day, then the one whose free limit you hit, then everything else. If a stack costs more than ~$35/month and is not earning yet, cut the tool used least last week.
- A tool not in the list of 12 has no verified price here — do not invent one; say it is not covered and check its official pricing page.

## Links

- Web calculator: https://aitoolspay.com/tools/ai-stack-cost-calculator/
- Standalone calculator: https://bk412008.github.io/ai-tools-that-pay/ai-stack-cost-calculator.html
- Channel: https://www.youtube.com/@PayWithAITools

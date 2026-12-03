#!/usr/bin/env python3
"""Build the public GitHub repo content for AI Tools That Pay.

Reads the 12 calculator/matcher fragments from
~/workspace/youtube/website/wp-import/pages/ and renders each as a
standalone HTML page (GitHub Pages-ready) in
~/workspace/youtube/ai-tools-that-pay/, plus index.html, README.md
and a MIT LICENSE.

Rules: no playbooks, no lead-magnet content, no premium material in
this repo — calculators only (they are free on the site already).
Relative site links are rewritten to absolute aitoolspay.com URLs.
The EMAIL-CAPTURE importer comment is stripped.
"""
import re
from pathlib import Path

SRC = Path.home() / "workspace/youtube/website/wp-import/pages"
OUT = Path.home() / "workspace/youtube/ai-tools-that-pay"
OUT.mkdir(parents=True, exist_ok=True)

FILES = [
    "ai-stack-cost-calculator.html",
    "amazon-fba-profit-calculator.html",
    "automation-roi-calculator.html",
    "break-even-calculator.html",
    "etsy-profit-calculator.html",
    "freelance-rate-calculator.html",
    "markup-margin-calculator.html",
    "self-employment-tax-calculator.html",
    "short-form-video-earnings-calculator.html",
    "side-hustle-matcher.html",
    "upwork-fee-calculator.html",
    "youtube-earnings-calculator.html",
]

SITE = "https://aitoolspay.com"
PAGES = "https://bk412008.github.io/ai-tools-that-pay"

SHELL_CSS = """
body{font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif;margin:0;color:#1f2937;line-height:1.65}
.atp-bar{background:#0A1628;color:#fff;padding:14px 20px}
.atp-bar a{color:#fff;text-decoration:none;font-weight:700}
.atp-bar a span{color:#22C55E}
.atp-bar .atp-nav{float:right}
.atp-bar .atp-nav a{color:#cbd5e1;font-weight:400;margin-left:18px;font-size:14px}
.atp-wrap{max-width:820px;margin:0 auto;padding:24px 20px 40px}
.atp-wrap h1{font-size:28px;line-height:1.3;color:#0A1628}
.atp-cta{background:#f0fdf4;border:1px solid #bbf7d0;border-radius:12px;padding:20px;margin:32px 0}
.atp-cta a{color:#15803d}
.atp-foot{border-top:1px solid #e2e8f0;padding:20px;text-align:center;font-size:14px;color:#6b7280}
.atp-foot a{color:#15803d}
@media (max-width:600px){.atp-bar .atp-nav{display:none}}
"""

NAV = ('<div class="atp-bar"><a href="https://aitoolspay.com/">AI Tools '
       '<span>That Pay</span></a><span class="atp-nav">'
       '<a href="index.html">All calculators</a>'
       '<a href="https://aitoolspay.com/tools/">Tool guides</a>'
       '<a href="https://www.youtube.com/@PayWithAITools">YouTube</a>'
       '</span></div>')

FOOT = ('<div class="atp-foot">Free and open source (MIT) &mdash; '
        '<a href="https://aitoolspay.com/">aitoolspay.com</a> &middot; '
        '<a href="https://www.youtube.com/@PayWithAITools">YouTube</a></div>')


def parse_fragment(text):
    """Return (title, meta description, body) from a wp-import fragment."""
    m_title = re.search(r"^Title:\s*(.+)$", text, re.M)
    m_meta = re.search(r"^Meta description \(Rank Math\):\s*(.+)$", text, re.M)
    title = m_title.group(1).strip() if m_title else ""
    meta = m_meta.group(1).strip() if m_meta else ""
    # Strip the leading header comment block.
    body = re.sub(r"^\s*<!--.*?-->\s*", "", text, count=1, flags=re.S)
    # Strip the EMAIL-CAPTURE importer comment line.
    body = re.sub(r"<!-- EMAIL-CAPTURE:.*?-->\s*", "", body, flags=re.S)
    # Rewrite relative site links to absolute.
    body = body.replace('href="/', f'href="{SITE}/')
    body = body.replace("href='/", f"href='{SITE}/")
    return title, meta, body.strip()


def build_page(slug, title, meta, body):
    cta = (f'<div class="atp-cta"><strong>More from AI Tools That Pay:</strong> '
           f'the full playbook for this tool, comparisons and more free '
           f'calculators at <a href="{SITE}/tools/{slug}/">aitoolspay.com</a> '
           f'&mdash; and the video test on '
           f'<a href="https://www.youtube.com/@PayWithAITools">YouTube</a>.</div>')
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | AI Tools That Pay</title>
<meta name="description" content="{meta}">
<style>{SHELL_CSS}</style>
</head>
<body>
{NAV}
<div class="atp-wrap">
<h1>{title}</h1>
{body}
{cta}
</div>
{FOOT}
</body>
</html>
"""


def main():
    tools = []
    for fname in FILES:
        slug = fname[:-5]  # strip .html
        text = (SRC / fname).read_text(encoding="utf-8")
        title, meta, body = parse_fragment(text)
        assert title and meta, f"missing title/meta in {fname}"
        assert "<!--" not in body[:200] or "EMAIL" not in body, f"comment left in {fname}"
        assert "EMAIL-CAPTURE" not in body, f"placeholder left in {fname}"
        assert 'href="/' not in body, f"relative link left in {fname}"
        html = build_page(slug, title, meta, body)
        (OUT / fname).write_text(html, encoding="utf-8")
        tools.append((slug, title, meta))
        print(f"{slug}: {len(html)} chars")

    # index.html — landing page for GitHub Pages
    cards = "\n".join(
        f'<div class="atp-card"><h3><a href="{slug}.html">{title}</a></h3>'
        f"<p>{meta}</p></div>"
        for slug, title, meta in tools
    )
    index = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Free AI Money Calculators | AI Tools That Pay</title>
<meta name="description" content="12 free calculators for AI side hustles: freelance rates, Etsy profit, YouTube earnings, Amazon FBA, automation ROI and more. Open source, no sign-up.">
<style>{SHELL_CSS}
.atp-grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}}
.atp-card{{border:1px solid #e2e8f0;border-radius:12px;padding:20px;background:#fff}}
.atp-card h3{{margin:0 0 8px;font-size:19px;color:#0A1628}}
.atp-card h3 a{{color:#0A1628;text-decoration:none}}
.atp-card p{{margin:0}}
@media (max-width:700px){{.atp-grid{{grid-template-columns:1fr}}}}
</style>
</head>
<body>
{NAV}
<div class="atp-wrap">
<h1>Free calculators for making money with AI tools</h1>
<p>Twelve calculators from <a href="{SITE}/">AI Tools That Pay</a> — freelance rates, Etsy profit, YouTube earnings, Amazon FBA, automation ROI and more. Free, open source (MIT), no sign-up. The numbers are computed in your browser; nothing you type leaves your device.</p>
<div class="atp-grid">
{cards}
</div>
<div class="atp-cta"><strong>Agent skills:</strong> the Etsy profit and freelance rate calculators are also Claude agent skills — <a href="https://github.com/bk412008/ai-tools-that-pay/tree/main/skills/etsy-profit">skills/etsy-profit</a> and <a href="https://github.com/bk412008/ai-tools-that-pay/tree/main/skills/freelance-rate">skills/freelance-rate</a> on GitHub. More skills coming.</div>
<div class="atp-cta"><strong>Want the full playbooks?</strong> Each tool has a tested playbook — price, free vs paid, who it fits, and the honest ways to earn with it — at <a href="{SITE}/tools/">aitoolspay.com/tools/</a>. Video tests on <a href="https://www.youtube.com/@PayWithAITools">YouTube</a>.</div>
</div>
{FOOT}
</body>
</html>
"""
    (OUT / "index.html").write_text(index, encoding="utf-8")
    print(f"index.html: {len(index)} chars")

    # README.md
    rows = "\n".join(
        f"| [{title}]({PAGES}/{slug}.html) | {meta} | [Playbook]({SITE}/tools/{slug}/) |"
        for slug, title, meta in tools
    )
    readme = f"""# AI Tools That Pay — Free Calculators

Free, open-source calculators for making money with AI tools. No sign-up, no tracking — every calculation runs in your browser.

**Live site:** [{PAGES}/]({PAGES}/) · **Full guides and playbooks:** [{SITE}/]({SITE}/) · **Video tests:** [YouTube @PayWithAITools](https://www.youtube.com/@PayWithAITools)

## The calculators

| Calculator | What it does | On aitoolspay.com |
|---|---|---|
{rows}

## Agent skills

The same calculators as installable agent skills (`SKILL.md` + script) — tested against the same numbers as the calculators and the site. Two live, more to come:

| Skill | What it does |
|---|---|
| [etsy-profit](skills/etsy-profit/SKILL.md) | Real Etsy profit per sale: $0.20 listing, 6.5% transaction, 3% + $0.25 processing, optional Offsite Ads, free-shipping break-even. |
| [freelance-rate](skills/freelance-rate/SKILL.md) | The hourly rate you actually need: income goal, billable hours, overhead and tax — plus a `--compare-rate` test of whether a platform's listed rate (e.g. Mercor $85/hr) clears your floor. |

## Use them

- **On the web:** open [{PAGES}/]({PAGES}/) and pick a calculator.
- **Locally:** download this repo and open any `*.html` file in a browser. No build step, no dependencies.

## What is NOT in this repo

The full income playbooks (ChatGPT, CapCut, Make and more) live on [{SITE}/tools/]({SITE}/tools/) — this repo holds the free calculators only.

## License

MIT. See [LICENSE](LICENSE).
"""
    (OUT / "README.md").write_text(readme, encoding="utf-8")
    print(f"README.md: {len(readme)} chars")

    lic = """MIT License

Copyright (c) 2026 AI Tools That Pay (aitoolspay.com)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
    (OUT / "LICENSE").write_text(lic, encoding="utf-8")
    print("LICENSE written")
    print(f"total files: {len(list(OUT.iterdir()))}")


if __name__ == "__main__":
    main()

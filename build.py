#!/usr/bin/env python3
"""Generate the tools.ycoproductions.com static site from real curated data."""
from __future__ import annotations

import json
import shutil
import sys
from datetime import date, datetime
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
STATIC = ROOT / "static"
DATA = ROOT / "data"
sys.path.insert(0, str(SRC))

import glossary as glossary_mod  # noqa: E402
import kit  # noqa: E402
from extract import build_catalog  # noqa: E402

SITE = "https://tools.ycoproductions.com"
NEWSLETTER = "https://ycoproductions.com"
SUBSCRIBE_KIT = f"{NEWSLETTER}/subscribe?utm_source=tools&utm_medium=lead-magnet&utm_campaign=starter-kit"
SUBSCRIBE_DIR = f"{NEWSLETTER}/subscribe?utm_source=tools&utm_medium=directory&utm_campaign=hub"
SUBSCRIBE_DAILY = f"{NEWSLETTER}/subscribe?utm_source=tools&utm_medium=daily&utm_campaign=hub"
SUBSCRIBE_GLOSS = f"{NEWSLETTER}/subscribe?utm_source=tools&utm_medium=glossary&utm_campaign=aeo"
SERVICES = "https://services.ycoproductions.com"
GO = "https://go.ycoproductions.com"
PASSIONFROOT = "https://www.passionfroot.me/yarocelis"
SOCIAL_CHANNELS = ["X", "Instagram", "Facebook", "LinkedIn"]


def go_services(medium: str, campaign: str = "ai-workflow-audit") -> str:
    return f"{GO}/services/?utm_source=tools&utm_medium={medium}&utm_campaign={campaign}"


def go_sponsor(medium: str, campaign: str = "launch-spotlight") -> str:
    return f"{GO}/sponsor/?utm_source=tools&utm_medium={medium}&utm_campaign={campaign}"


ORG_ID = "https://ycoproductions.com/#organization"
PERSON_ID = "https://ycoproductions.com/#yaro-celis"
SITE_ID = f"{SITE}/#website"

CAT_LABEL = {
    "github": "GitHub Repos",
    "tools-apps": "AI Tools & Apps",
    "product-hunt": "Product Hunt",
    "research": "Research Papers",
    "x-highlights": "X / Tech Highlights",
}
CAT_ORDER = ["github", "tools-apps", "product-hunt", "research", "x-highlights"]


def fmt_date(iso: str) -> str:
    if not iso:
        return ""
    try:
        d = date.fromisoformat(iso[:10])
    except ValueError:
        return iso
    return d.strftime("%b %-d, %Y")


def json_ld(extra=None):
    org = {
        "@type": "Organization",
        "@id": ORG_ID,
        "name": "YCO Productions",
        "url": f"{NEWSLETTER}/",
        "email": "scale@ycoproductions.com",
        "sameAs": [
            NEWSLETTER,
            SERVICES,
            SITE,
            "https://x.com/yaro360",
            "https://www.instagram.com/ai_and_tech_trends/",
        ],
        "founder": {"@id": PERSON_ID},
    }
    person = {
        "@type": "Person",
        "@id": PERSON_ID,
        "name": "Yaro Celis",
        "jobTitle": "Fractional CTO and AI Consultant",
        "url": f"{NEWSLETTER}/",
        "worksFor": {"@id": ORG_ID},
    }
    website = {
        "@type": "WebSite",
        "@id": SITE_ID,
        "name": "Yaro on AI and Tech Trends — Tools",
        "url": f"{SITE}/",
        "publisher": {"@id": ORG_ID},
        "author": {"@id": PERSON_ID},
        "inLanguage": "en-US",
    }
    graph = [org, person, website]
    if extra is None:
        pass
    elif isinstance(extra, list):
        graph.extend(extra)
    else:
        graph.append(extra)
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False)


def faq_schema(faqs, page_id):
    return {
        "@type": "FAQPage",
        "@id": page_id,
        "isPartOf": {"@id": SITE_ID},
        "mainEntity": [
            {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
            for f in faqs
        ],
    }


def nav(current: str) -> str:
    links = [
        ("/", "Starter Kit", "home"),
        ("/directory/", "Directory", "directory"),
        ("/daily/", "Daily", "daily"),
        ("/glossary/", "Glossary", "glossary"),
        ("/partners/", "Partners", "partners"),
        (NEWSLETTER, "Newsletter", ""),
        (SERVICES, "Services", ""),
    ]
    items = []
    for href, label, key in links:
        cur = ' aria-current="page"' if key and key == current else ""
        items.append(f'<a href="{escape(href)}"{cur}>{escape(label)}</a>')
    return f"""    <header class="site-header">
      <div class="wrap nav-wrap">
        <a class="wordmark" href="/">
          <span class="wordmark-kicker">Yaro on</span>
          <span class="wordmark-title">AI and Tech Trends</span>
        </a>
        <nav aria-label="Primary">
          {''.join(items)}
        </nav>
      </div>
    </header>"""


FOOTER = f"""    <footer class="site-footer">
      <div class="wrap footer-wrap">
        <p><strong>Yaro on AI and Tech Trends</strong> is written by Yaro Celis of <a href="{NEWSLETTER}">YCO Productions</a>.</p>
        <p>Subscribe at <a href="{SUBSCRIBE_KIT}">ycoproductions.com/subscribe</a>. For consulting and fractional CTO work, visit <a href="{SERVICES}">services.ycoproductions.com</a> or write <a href="mailto:scale@ycoproductions.com">scale@ycoproductions.com</a>.</p>
        <nav aria-label="Footer">
          <a href="/">Starter Kit</a>
          <a href="/directory/">Directory</a>
          <a href="/daily/">Daily Roundups</a>
          <a href="/glossary/">Glossary</a>
          <a href="/partners/">Partners</a>
          <a href="{NEWSLETTER}">Newsletter</a>
          <a href="{SERVICES}">Services</a>
        </nav>
      </div>
    </footer>"""


def page(title: str, description: str, canonical: str, body: str, current: str, extra_ld=None) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(description)}">
  <meta name="author" content="Yaro Celis">
  <link rel="canonical" href="{escape(canonical)}">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Yaro on AI and Tech Trends">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(description)}">
  <meta property="og:url" content="{escape(canonical)}">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{escape(title)}">
  <meta name="twitter:description" content="{escape(description)}">
  <meta name="twitter:site" content="@yaro360">
  <link rel="stylesheet" href="/styles.css">
  <script type="application/ld+json">
{json_ld(extra_ld)}
  </script>
</head>
<body>
{nav(current)}
{body}
{FOOTER}
  <script src="/site.js"></script>
</body>
</html>
"""


def cta(title: str, text: str, href: str, label: str, extra_href=None, extra_label=None, hid="") -> str:
    extra = ""
    if extra_href:
        extra = f'\n          <a class="btn" href="{escape(extra_href)}">{escape(extra_label)}</a>'
    hid_attr = f' id="{escape(hid)}"' if hid else ""
    return f"""      <section class="cta" aria-labelledby="{escape(hid or 'cta')}">
        <h2{hid_attr}>{escape(title)}</h2>
        <p>{text}</p>
        <div class="btn-row">
          <a class="btn" href="{escape(href)}">{escape(label)}</a>{extra}
        </div>
      </section>"""


def work_with_yaro(medium: str, hid: str, lead: str = "Want us to audit your stack and build these workflows for your team?") -> str:
    """Consulting funnel block: AI Workflow Audit leading into Fractional CTO support."""
    return f"""      <section class="offer" aria-labelledby="{escape(hid)}">
        <p class="eyebrow">Work with Yaro · YCO Productions</p>
        <h2 id="{escape(hid)}">{escape(lead)}</h2>
        <p>Start with an <strong>AI Workflow Audit</strong>: a strategy call with Yaro Celis, Fractional CTO and AI consultant with 12+ years in technology, AI, and systems design. We map where AI fits in your business, then design and build the workflows with you.</p>
        <ul class="offer-list">
          <li><strong>Stack &amp; vendor review</strong> — architecture review, vendor and tool selection, roadmap prioritization.</li>
          <li><strong>Workflow automation &amp; AI agents</strong> — LLM integration (GPT, Claude, Gemini), agents, and API-driven AI features.</li>
          <li><strong>Team enablement</strong> — AI upskilling, prompt libraries, tool onboarding and docs.</li>
          <li><strong>Ongoing Fractional CTO</strong> — advisory or project-based work once the first workflows ship.</li>
        </ul>
        <div class="btn-row">
          <a class="btn" href="{escape(go_services(medium))}">Book a strategy call →</a>
          <a class="btn ghost" href="mailto:scale@ycoproductions.com?subject=AI%20Workflow%20Audit">Email scale@ycoproductions.com</a>
        </div>
        <p class="note">Fractional CTO roles, advisory, and project-based work. Details at services.ycoproductions.com.</p>
      </section>"""


def sponsor_band(n_dir: int, medium: str = "directory") -> str:
    """Featured Tool / Sponsor Spotlight band for the directory (open slot, no fabricated sponsor)."""
    return f"""      <section class="spotlight" aria-labelledby="spotlight-title">
        <div class="spotlight-head">
          <p class="eyebrow">Featured Tool · Sponsor Spotlight</p>
          <h2 id="spotlight-title">Put your AI tool at the top of {n_dir:,}+ curated tools</h2>
          <p>Featured placements are pinned here for 30 days, clearly labeled as sponsored, and bundled with a newsletter feature in <em>Yaro on AI and Tech Trends</em> (~3,500 subscribers) plus a cross-post on {", ".join(SOCIAL_CHANNELS[:-1])} &amp; {SOCIAL_CHANNELS[-1]}.</p>
        </div>
        <article class="item-card featured-example" aria-label="Example of a featured placement">
          <p class="label">Featured · Sponsored · Example placement</p>
          <h3>Your AI tool here</h3>
          <p>One-line pitch, who it is for, and a tracked link. This 30-day spotlight slot is open.</p>
          <div class="meta-row">
            <span class="badge cat">Featured Tool</span>
            <span class="badge">Pinned 30 days</span>
            <span class="badge">Newsletter + 4 socials</span>
          </div>
        </article>
        <div class="btn-row">
          <a class="btn" href="{escape(go_sponsor(medium))}">Feature your tool (30-day Spotlight) →</a>
          <a class="btn ghost" href="/partners/">See the media kit</a>
        </div>
      </section>"""


def render_faqs(faqs: list[dict], hid: str) -> str:
    blocks = []
    for faq in faqs:
        blocks.append(
            f"""        <details>
          <summary>{escape(faq["q"])}</summary>
          <p>{escape(faq["a"])}</p>
        </details>"""
        )
    return f"""      <section class="faq" aria-labelledby="{escape(hid)}">
        <h2 id="{escape(hid)}">Frequently asked questions</h2>
{chr(10).join(blocks)}
      </section>"""


def item_card(rec: dict) -> str:
    cat = rec["category"]
    label = CAT_LABEL.get(cat, cat)
    date_label = fmt_date(rec.get("date") or "")
    summary = escape(rec.get("summary") or "")
    search = escape(
        " ".join(
            [
                rec.get("title") or "",
                rec.get("summary") or "",
                " ".join(rec.get("tags") or []),
                rec.get("source") or "",
                cat,
                label,
            ]
        ),
        quote=True,
    )
    date_badge = f'<span class="badge">{escape(date_label)}</span>' if date_label else ""
    return f"""        <article class="item-card" data-item data-category="{escape(cat)}" data-search="{search}">
          <h3><a href="{escape(rec["url"])}" rel="noopener noreferrer">{escape(rec["title"])}</a></h3>
          <p>{summary}</p>
          <div class="meta-row">
            <span class="badge cat">{escape(label)}</span>
            {date_badge}
            <span class="badge">{escape(rec.get("source") or "")}</span>
          </div>
        </article>"""


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def build_home(catalog: dict) -> str:
    counts = catalog["counts"]
    n_dir = counts["directory_total"]
    n_days = catalog["day_count"]
    n_terms = glossary_mod.TERM_COUNT
    first, last = counts["first_day"], counts["last_day"]
    pillar = f"""      <div class="pillars">
        <a class="pillar" href="#kit">
          <p class="label">01</p>
          <h2>Starter Kit</h2>
          <p>A 12-point readiness checklist, {kit.PROMPT_COUNT} operator prompts, and a practical AI stack blueprint.</p>
        </a>
        <a class="pillar" href="/directory/">
          <p class="label">02</p>
          <h2>AI Tools &amp; GitHub Directory</h2>
          <p>{n_dir:,} curated tools, repos, launches, papers, and highlights, searchable in one place.</p>
        </a>
        <a class="pillar" href="/daily/">
          <p class="label">03</p>
          <h2>Daily Roundups Hub</h2>
          <p>{n_days} permanent, dated pages covering the same lists posted to X, Instagram, Facebook, and LinkedIn ({fmt_date(first)}–{fmt_date(last)}).</p>
        </a>
        <a class="pillar" href="/glossary/">
          <p class="label">04</p>
          <h2>AI &amp; Tech Glossary</h2>
          <p>{n_terms} answer-first definitions grouped for founders, operators, and tech leaders.</p>
        </a>
        <a class="pillar" href="/partners/">
          <p class="label">05</p>
          <h2>Partners &amp; Media Kit</h2>
          <p>Sponsor the newsletter or pin your tool as a 30-day Featured Tool, booked on Passionfroot.</p>
        </a>
      </div>"""

    checklist = []
    n = 0
    for group in kit.CHECKLIST_GROUPS:
        checklist.append(f'        <p class="group-label">{escape(group["name"])}</p>')
        checklist.append('        <ol class="checklist">')
        for title, text in group["items"]:
            n += 1
            checklist.append(f"          <li><h3>{escape(title)}</h3><p>{escape(text)}</p></li>")
        checklist.append("        </ol>")

    prompt_pills = ['          <button type="button" data-filter="all" class="is-active" aria-pressed="true">All</button>']
    prompt_cards = []
    for group in kit.PROMPT_GROUPS:
        prompt_pills.append(
            f'          <button type="button" data-filter="{escape(group["id"])}" aria-pressed="false">{escape(group["name"])}</button>'
        )
        for prompt in group["prompts"]:
            body = escape(prompt["body"].strip())
            search = escape(f"{prompt['title']} {group['name']} {prompt['body']}", quote=True)
            prompt_cards.append(
                f"""        <article class="prompt" data-item data-category="{escape(group["id"])}" data-group="{escape(group["id"])}" data-search="{search}">
          <div class="prompt-head">
            <h3>{escape(prompt["title"])} <span class="badge">{escape(group["name"])}</span></h3>
            <button type="button" class="copy" data-copy-target="{escape(prompt["id"])}">Copy</button>
          </div>
          <pre id="{escape(prompt["id"])}">{body}</pre>
        </article>"""
            )

    stack = []
    for card in kit.STACK:
        links = " · ".join(f'<a href="{escape(href)}">{escape(label)}</a>' for href, label in card["links"])
        stack.append(
            f"""          <article class="card">
            <h3>{escape(card["title"])}</h3>
            <p>{escape(card["body"])}</p>
            <p class="note">{links}</p>
          </article>"""
        )

    body = f"""    <main class="content">
      <section class="hero">
        <p class="eyebrow">Tools hub</p>
        <h1>Agentic Workflow Starter Kit, daily roundups, and a living AI tools directory</h1>
        <p class="lede">A practical home for the work behind <em>Yaro on AI and Tech Trends</em>: a founder checklist, operator prompts, and a searchable archive of the tools, GitHub repos, launches, and papers the team already curates for social media.</p>
        <p class="byline">By Yaro Celis · YCO Productions</p>
      </section>
      <section class="quick-answer" aria-labelledby="quick-answer">
        <h2 id="quick-answer">Quick answer</h2>
        <p>Use the starter kit to see whether you are ready to run an agentic workflow. Then search the directory and daily archive — {n_dir:,} real items drawn from daily social roundups ({fmt_date(first)}–{fmt_date(last)}) and the YCO AI Tools catalog. Subscribe to the newsletter for the field notes; there is no separate email list.</p>
      </section>
{pillar}
      <section id="kit" aria-labelledby="kit-title">
        <p class="eyebrow">Flagship kit</p>
        <h2 id="kit-title">Agentic Workflow Starter Kit &amp; Founder AI Readiness Checklist</h2>
        <p class="section-intro">Work through the checklist in order. If you cannot check an item, that is the work to do before you buy another tool.</p>
{chr(10).join(checklist)}
      </section>
{cta("Get the weekly notes behind this kit", "Yaro on AI and Tech Trends covers AI workflows, tools, and the decisions founders actually have to make. Three issues a week, written to be read in about four minutes.", SUBSCRIBE_KIT, "Subscribe to the newsletter", hid="subscribe-kit")}
      <section data-filterable aria-labelledby="prompts">
        <h2 id="prompts">{kit.PROMPT_COUNT} operator &amp; agentic workflow prompts</h2>
        <p class="section-intro">Copy these into ChatGPT, Claude, Gemini, or your internal operator setup. Filter by job. Keep a human in the loop for anything that reaches a customer or a financial record.</p>
        <div class="filters" role="group" aria-label="Prompt categories">
{chr(10).join(prompt_pills)}
        </div>
        <p class="search-meta" data-count></p>
        <div data-empty class="zero-state" hidden>No prompts in this category.</div>
{chr(10).join(prompt_cards)}
      </section>
{work_with_yaro("starter-kit", "work-with-yaro")}
      <section aria-labelledby="stack">
        <h2 id="stack">Practical AI stack blueprint</h2>
        <p class="section-intro">You do not need a large platform to start. You need a place to work, a review loop, and the habit of watching what is actually launching.</p>
        <div class="stack">
{chr(10).join(stack)}
        </div>
      </section>
{cta("Keep going with the newsletter", "This kit is the starting point. The newsletter is where new workflows, tool notes, and tech-trend analysis show up each week. Subscribe once — there is no second list.", SUBSCRIBE_KIT, "Subscribe free", go_services("starter-kit-footer"), "Book an AI Workflow Audit", "subscribe-again")}
{render_faqs(kit.FAQS, "faq")}
    </main>
"""
    title = "Agentic Workflow Starter Kit, Daily Roundups & AI Tools Directory | Yaro on AI and Tech Trends"
    desc = (
        f"A free starter kit from Yaro Celis, plus a searchable directory of {n_dir:,} curated AI tools, "
        f"GitHub repos, Product Hunt launches, and research papers, and {n_days} daily roundup pages."
    )
    return page(title, desc, f"{SITE}/", body, "home", faq_schema(kit.FAQS, f"{SITE}/#faq"))


def build_directory(catalog: dict) -> str:
    items = catalog["directory"]
    pills = ['          <button type="button" data-filter="all" class="is-active" aria-pressed="true">All</button>']
    for key in CAT_ORDER:
        n = catalog["counts"]["by_category"].get(key, 0)
        pills.append(
            f'          <button type="button" data-filter="{escape(key)}" aria-pressed="false">{escape(CAT_LABEL[key])} ({n})</button>'
        )
    cards = [item_card(rec) for rec in items]
    counts = catalog["counts"]
    body = f"""    <main class="content" data-filterable>
      <section class="hero">
        <p class="eyebrow">Directory</p>
        <h1>AI Tools &amp; GitHub of the Day</h1>
        <p class="lede">A single, searchable catalog of the tools, repositories, Product Hunt launches, research papers, and highlights curated for <em>Yaro on AI and Tech Trends</em>.</p>
      </section>
{sponsor_band(counts["directory_total"])}
      <section class="quick-answer" aria-labelledby="dir-qa">
        <h2 id="dir-qa">Quick answer</h2>
        <p>This directory currently lists {counts["directory_total"]:,} unique links: {counts["daily_unique"]:,} from daily social roundups ({fmt_date(counts["first_day"])}–{fmt_date(counts["last_day"])}) and items from the YCO AI Tools catalog, deduplicated by URL. Every link appeared in those source files. Nothing here is invented for this page.</p>
      </section>
      <div class="search-row">
        <label class="visually-hidden" for="dir-search" style="position:absolute;left:-9999px">Search the directory</label>
        <input id="dir-search" type="search" data-search placeholder="Search tools, repos, papers, and launches" autocomplete="off">
      </div>
      <div class="filters" role="group" aria-label="Categories">
{chr(10).join(pills)}
      </div>
      <p class="search-meta" data-count></p>
      <div class="item-grid">
{chr(10).join(cards)}
      </div>
      <p data-empty class="zero-state" hidden>No items match that search or filter.</p>
{cta("Follow the next round of tools in the newsletter", "The directory is the archive. The newsletter is where Yaro explains what is worth trying, three times a week.", SUBSCRIBE_DIR, "Subscribe to Yaro on AI and Tech Trends", hid="dir-cta")}
    </main>
"""
    extra = {
        "@type": "CollectionPage",
        "@id": f"{SITE}/directory/#collection",
        "name": "AI Tools & GitHub of the Day Directory",
        "url": f"{SITE}/directory/",
        "isPartOf": {"@id": SITE_ID},
        "about": "Curated AI tools, GitHub repositories, Product Hunt launches, research papers, and tech highlights.",
        "mainEntity": {
            "@type": "ItemList",
            "numberOfItems": counts["directory_total"],
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": i + 1,
                    "name": rec["title"],
                    "url": rec["url"],
                }
                for i, rec in enumerate(items[:50])
            ],
        },
    }
    title = "AI Tools & GitHub Directory | Yaro on AI and Tech Trends"
    desc = (
        f"Search {counts['directory_total']:,} curated AI tools, GitHub repositories, Product Hunt launches, "
        "and research papers from Yaro on AI and Tech Trends."
    )
    return page(title, desc, f"{SITE}/directory/", body, "directory", extra)


def build_daily_index(catalog: dict) -> str:
    rows = []
    for day in reversed(catalog["days"]):
        bits = []
        for key in CAT_ORDER:
            n = day["counts"].get(key, 0)
            if n:
                bits.append(f"{n} {CAT_LABEL[key]}")
        highlights = "; ".join(h["title"] for h in day["highlights"][:3])
        rows.append(
            f"""        <li>
          <a class="day-link" href="/daily/{day['date']}/">
            <p class="day-title">{escape(fmt_date(day['date']))}</p>
            <p class="day-counts">{day['total']} items · {escape(" · ".join(bits))}</p>
            <p class="day-counts">{escape(highlights)}</p>
          </a>
        </li>"""
        )
    body = f"""    <main class="content">
      <section class="hero">
        <p class="eyebrow">Archive</p>
        <h1>Daily Roundups</h1>
        <p class="lede">The same lists published to X, Instagram, Facebook, and LinkedIn, kept here as permanent, searchable pages so the work can be cited, shared, and found later.</p>
      </section>
      <section class="quick-answer" aria-labelledby="daily-qa">
        <h2 id="daily-qa">Quick answer</h2>
        <p>This hub holds {catalog["day_count"]} dated roundups, from {fmt_date(catalog["counts"]["first_day"])} through {fmt_date(catalog["counts"]["last_day"])}. Each day groups Product Hunt launches, GitHub trending repos, AI apps, research papers, and culture or X highlights when those lists were curated.</p>
      </section>
      <ol class="day-list">
{chr(10).join(rows)}
      </ol>
{work_with_yaro("daily-hub", "daily-work", "Seen a tool here you want working inside your business?")}
{cta("Get the next day’s list in your inbox", "The archive stays here. New context and field notes go out three times a week in Yaro on AI and Tech Trends.", SUBSCRIBE_DAILY, "Subscribe to the newsletter", hid="daily-cta")}
    </main>
"""
    extra = {
        "@type": "CollectionPage",
        "@id": f"{SITE}/daily/#collection",
        "name": "Daily AI and Tech Roundups",
        "url": f"{SITE}/daily/",
        "isPartOf": {"@id": SITE_ID},
        "numberOfItems": catalog["day_count"],
    }
    desc = (
        f"Daily AI and tech roundups from Yaro on AI and Tech Trends, {fmt_date(catalog['counts']['first_day'])} "
        f"to {fmt_date(catalog['counts']['last_day'])}: Product Hunt, GitHub, apps, research, and highlights."
    )
    return page("Daily AI & Tech Roundups | Yaro on AI and Tech Trends", desc, f"{SITE}/daily/", body, "daily", extra)


def build_daily_page(day: dict, prev_date: str | None, next_date: str | None) -> str:
    sections = []
    for key in CAT_ORDER:
        items = day["sections"].get(key) or []
        if not items:
            continue
        cards = [item_card(rec) for rec in items]
        sections.append(
            f"""      <section class="section-block" aria-labelledby="{escape(key)}">
        <h2 id="{escape(key)}">{escape(CAT_LABEL[key])}</h2>
        <div class="item-grid">
{chr(10).join(cards)}
        </div>
      </section>"""
        )
    prev_link = f'<a href="/daily/{prev_date}/">← {fmt_date(prev_date)}</a>' if prev_date else "<span></span>"
    next_link = f'<a href="/daily/{next_date}/">{fmt_date(next_date)} →</a>' if next_date else "<span></span>"
    bits = [f"{n} {CAT_LABEL[k]}" for k, n in ((k, day["counts"].get(k, 0)) for k in CAT_ORDER) if n]
    body = f"""    <main class="content">
      <section class="hero">
        <p class="eyebrow">Daily roundup</p>
        <h1>{escape(fmt_date(day["date"]))}</h1>
        <p class="lede">{day["total"]} curated items from that day’s social roundups: {escape(", ".join(bits))}.</p>
        <p class="byline"><a href="/daily/">All daily roundups</a></p>
      </section>
{chr(10).join(sections)}
      <nav class="pager" aria-label="Adjacent days">{prev_link}{next_link}</nav>
{work_with_yaro("daily-page", "day-work", "Want help turning today’s tools into a working workflow?")}
{cta("Follow tomorrow’s list in the newsletter", "These pages keep the public archive. The newsletter is where the commentary lives, three times a week.", SUBSCRIBE_DAILY, "Subscribe to Yaro on AI and Tech Trends", hid="day-cta")}
    </main>
"""
    extra = {
        "@type": "Article",
        "@id": f"{SITE}/daily/{day['date']}/#article",
        "headline": f"AI and tech roundup for {fmt_date(day['date'])}",
        "datePublished": day["date"],
        "author": {"@id": PERSON_ID},
        "publisher": {"@id": ORG_ID},
        "mainEntityOfPage": {"@type": "CollectionPage", "@id": f"{SITE}/daily/{day['date']}/", "url": f"{SITE}/daily/{day['date']}/"},
        "articleSection": "Daily Roundup",
    }
    title = f"Daily AI & Tech Roundup, {fmt_date(day['date'])} | Yaro on AI and Tech Trends"
    desc = f"Curated Product Hunt launches, GitHub repositories, AI apps, research papers, and highlights for {fmt_date(day['date'])}, from Yaro on AI and Tech Trends."
    return page(title, desc, f"{SITE}/daily/{day['date']}/", body, "daily", extra)


def build_glossary() -> str:
    terms = glossary_mod.all_terms()
    slugs = {t["slug"] for t in terms}
    pills = ['          <button type="button" data-filter="all" class="is-active" aria-pressed="true">All</button>']
    for group in glossary_mod.GROUPS:
        pills.append(
            f'          <button type="button" data-filter="{escape(group["id"])}" aria-pressed="false">{escape(group["name"])}</button>'
        )
    letters = sorted({t["name"][0].upper() for t in terms if t["name"]})
    alpha = "\n".join(f'          <a href="#letter-{let}">{escape(let)}</a>' for let in letters)

    blocks = []
    current_letter = None
    for term in sorted(terms, key=lambda t: t["name"].upper()):
        letter = term["name"][0].upper()
        if letter != current_letter:
            current_letter = letter
            blocks.append(f'      <h2 class="group-label" id="letter-{escape(letter)}">{escape(letter)}</h2>')
        related = []
        for slug in term.get("related") or []:
            if slug in slugs:
                other = next(t for t in terms if t["slug"] == slug)
                related.append(f'<a href="#{escape(slug)}">{escape(other["name"])}</a>')
        for href, label in term.get("also") or []:
            related.append(f'<a href="{escape(href)}">{escape(label)}</a>')
        rel = (" · ".join(related)) if related else ""
        search = escape(f"{term['name']} {term['group']} {term['definition']} {term['why']}", quote=True)
        blocks.append(
            f"""      <article class="glossary-entry" id="{escape(term["slug"])}" data-item data-category="{escape(term["group_id"])}" data-search="{search}">
        <p class="eyebrow">{escape(term["group"])}</p>
        <h2>{escape(term["name"])}</h2>
        <p>{escape(term["definition"])}</p>
        <div class="takeaway">
          <strong>Why it matters</strong>
          <p>{escape(term["why"])}</p>
        </div>
        {"<p class='mini-cta'>See also: " + rel + "</p>" if rel else ""}
        <p class="mini-cta">Go deeper in <a href="{SUBSCRIBE_GLOSS}">Yaro on AI and Tech Trends</a>.</p>
      </article>"""
        )

    faqs = [
        {
            "q": "What is an agentic workflow?",
            "a": "An agentic workflow is a repeatable sequence in which an AI system can plan, use tools, and move a task forward under clear human rules. It is more than a chatbot answering one question; it is a process with a goal, inputs, checks, and an owner.",
        },
        {
            "q": "How is answer engine optimization (AEO) different from SEO?",
            "a": "SEO is built to help pages rank in search results. AEO is built to help answer engines and AI assistants cite a clear, accurate explanation. Both reward useful content, but AEO puts more weight on concise definitions, structured markup, and pages that can stand alone as an answer.",
        },
        {
            "q": "What is the Model Context Protocol (MCP)?",
            "a": "MCP is an open standard that lets AI applications connect to tools and data sources through a shared interface, instead of a one-off integration for every model and every app. For operators, it is a way to give an assistant controlled access to the systems it needs.",
        },
        {
            "q": "When does a founder need a fractional CTO for AI adoption?",
            "a": "A fractional CTO is useful when the company needs senior technical judgment on what to build, buy, or skip, but does not yet need a full-time CTO. That often happens when AI pilots are spreading without an owner, a data policy, or a realistic roadmap.",
        },
        {
            "q": "What happens in an AI readiness audit?",
            "a": "An AI readiness audit reviews one or more business processes, the data and tools behind them, the risks, and the team's ability to supervise AI output. The result should be a clear picture of what is ready to automate, what should wait, and what would have to change first.",
        },
    ]

    defined_terms = [
        {
            "@type": "DefinedTerm",
            "@id": f"{SITE}/glossary/#{t['slug']}",
            "name": t["name"],
            "description": t["definition"],
            "inDefinedTermSet": f"{SITE}/glossary/#terms",
        }
        for t in terms
    ]
    extra = [
        {
            "@type": "DefinedTermSet",
            "@id": f"{SITE}/glossary/#terms",
            "name": "AI & Agentic Workflows Glossary",
            "url": f"{SITE}/glossary/",
            "hasDefinedTerm": defined_terms,
        },
        faq_schema(faqs, f"{SITE}/glossary/#faq"),
    ]

    body = f"""    <main class="content" data-filterable>
      <section class="hero">
        <p class="eyebrow">AEO citation hub</p>
        <h1>AI &amp; Tech Glossary</h1>
        <p class="lede">{glossary_mod.TERM_COUNT} short, answer-first explanations of the terms founders and operators meet when they start putting AI to work.</p>
      </section>
      <section class="quick-answer" aria-labelledby="how-to-use">
        <h2 id="how-to-use">How to use this glossary</h2>
        <p>Each entry starts with a two-sentence definition, then a practical takeaway and links to related terms. For the checklist and prompts, see the <a href="/">Starter Kit</a>. To browse real tools and papers, open the <a href="/directory/">directory</a>.</p>
      </section>
      <div class="search-row">
        <input type="search" data-search placeholder="Search glossary terms" autocomplete="off">
      </div>
      <div class="filters" role="group" aria-label="Glossary categories">
{chr(10).join(pills)}
      </div>
      <nav class="alpha" aria-label="Alphabetical">{chr(10)}{alpha}
      </nav>
      <p class="search-meta" data-count></p>
      <div data-empty class="zero-state" hidden>No terms match that search or filter.</div>
{chr(10).join(blocks)}
{cta("Read the field notes each week", "The glossary is the reference. The newsletter is where these ideas show up in real founder and operator work, three times a week.", SUBSCRIBE_GLOSS, "Subscribe to Yaro on AI and Tech Trends", hid="glossary-subscribe")}
{render_faqs(faqs, "glossary-faq")}
    </main>
"""
    title = "AI & Tech Glossary | Yaro on AI and Tech Trends"
    desc = f"Answer-first definitions of {glossary_mod.TERM_COUNT} AI and tech terms, including agentic workflows, AEO, MCP, vibe coding, and fractional CTO practice, from Yaro Celis."
    return page(title, desc, f"{SITE}/glossary/", body, "glossary", extra)


def build_partners(catalog: dict) -> str:
    counts = catalog["counts"]
    n_dir = counts["directory_total"]
    n_days = catalog["day_count"]
    book = go_sponsor("partners", "media-kit")
    faqs = [
        {"q": "How do I book a sponsorship or Featured Tool spotlight?",
         "a": "Book on Passionfroot at passionfroot.me/yarocelis: pick a package and dates, confirm, pay the invoice, and share your creative assets and copy. Then the placement goes live."},
        {"q": "How many subscribers does Yaro on AI and Tech Trends have?",
         "a": "About 3,500 newsletter subscribers: founders, operators, and tech leaders. Three issues a week, each about a four-minute read."},
        {"q": "What is the 30-day Featured Tool pin?",
         "a": f"Your tool is pinned in a clearly labeled Featured slot at the top of the tools.ycoproductions.com directory ({n_dir:,}+ curated AI tools, GitHub repos, launches, and papers) for 30 days, alongside your newsletter placement."},
        {"q": "Which social channels are included in the cross-post?",
         "a": "X, Instagram, Facebook, and LinkedIn, where the daily AI roundups are already published."},
    ]
    packages = [
        ("Launch Spotlight", "AI Tool of the Day (3x)", "$440",
         "Your app featured at the top of the newsletter’s AI Tools section in three issues, plus a 30-day pinned Featured Tool slot in the directory and a cross-post on X, Instagram, Facebook &amp; LinkedIn."),
        ("Monthly Spotlight", "AI Tool of the Day (12x)", "$1,197",
         "Twelve AI Tools features across a month, a 30-day pinned Featured Tool slot, and cross-posts on all four social channels."),
        ("Exclusive Week", "Exclusive Sponsor (3x)", "$1,050",
         "The only sponsor for a week: top placement with logo, link, and description, a longer mid-issue feature, social mentions, and the 30-day directory pin."),
        ("Exclusive Month", "Exclusive Sponsor (12x)", "$3,000",
         "The only sponsor across twelve issues, with social shout-outs and the directory pin kept live for the month."),
    ]
    cards = "\n".join(
        f"""          <article class="card">
            <p class="label">{escape(name)} · {escape(pkg)}</p>
            <p class="price">{escape(price)}</p>
            <p>{text}</p>
          </article>"""
        for name, pkg, price, text in packages
    )
    body = f"""    <main class="content">
      <section class="hero">
        <p class="eyebrow">Media kit</p>
        <h1>Sponsor &amp; Partner Media Kit</h1>
        <p class="lede">Put your AI tool in front of founders, operators, and tech leaders: a feature in <em>Yaro on AI and Tech Trends</em>, a 30-day pinned Featured Tool slot in a {n_dir:,}-item directory, and a cross-post on X, Instagram, Facebook &amp; LinkedIn.</p>
        <div class="btn-row hero-cta">
          <a class="btn solid" href="{escape(book)}">Book on Passionfroot →</a>
          <a class="btn ghost-dark" href="mailto:scale@ycoproductions.com?subject=Launch%20Spotlight">Email scale@ycoproductions.com</a>
        </div>
        <p class="byline">Yaro Celis · YCO Productions · Booking, invoicing, and creative hand-off run through Passionfroot.</p>
      </section>
      <section class="quick-answer" aria-labelledby="at-a-glance">
        <h2 id="at-a-glance">At a glance</h2>
        <p>Yaro on AI and Tech Trends is an independent newsletter on practical AI and tech trends for founders, operators, and tech leaders. It publishes three issues a week, each written to be read in about four minutes. The list is about 3,500 subscribers. That is the current verified figure, not a projection or a social-following number.</p>
      </section>
      <section aria-labelledby="audience">
        <h2 id="audience">Live hub stats</h2>
        <div class="stats stats-4">
          <div class="stat"><b>~3,500</b><span>newsletter subscribers · 3 issues / week</span></div>
          <div class="stat"><b>{n_dir:,}+</b><span>curated AI tools, repos, launches &amp; papers in the directory</span></div>
          <div class="stat"><b>{n_days}</b><span>daily indexable roundup pages, and counting</span></div>
          <div class="stat"><b>4 social channels</b><span>X, Instagram, Facebook &amp; LinkedIn</span></div>
        </div>
        <p>Every daily roundup gets a permanent page on <a href="{SITE}/daily/">tools.ycoproductions.com/daily/</a> and every link lands in the searchable <a href="{SITE}/directory/">directory</a>, so a placement keeps working after the issue is sent.</p>
      </section>
      <section aria-labelledby="bundle">
        <h2 id="bundle">The Launch Spotlight bundle</h2>
        <p class="section-intro">One booking, three surfaces:</p>
        <ol class="checklist">
          <li><h3>Newsletter feature</h3><p>Your tool at the top of the AI Tools section (or the top sponsor slot) in <em>Yaro on AI and Tech Trends</em>, sent to about 3,500 subscribers.</p></li>
          <li><h3>30-day pinned Featured Tool</h3><p>A clearly labeled Featured slot at the top of the {n_dir:,}-item <a href="/directory/">AI Tools &amp; GitHub directory</a> for 30 days.</p></li>
          <li><h3>Cross-post on 4 social channels</h3><p>A mention in the daily roundup posts on X, Instagram, Facebook &amp; LinkedIn.</p></li>
        </ol>
      </section>
      <section aria-labelledby="rates">
        <h2 id="rates">Packages</h2>
        <p class="section-intro">Prices are the current Passionfroot rates. The directory pin and social cross-post are included with these packages. Single-issue options (Top of the World $197, AI Tool of the Day $180, Mentions $50) are also on Passionfroot.</p>
        <div class="rate-grid">
{cards}
        </div>
        <p class="note">Every placement is reviewed for reader fit before it runs and is labeled as sponsored.</p>
      </section>
      <section aria-labelledby="how">
        <h2 id="how">How booking works</h2>
        <ol>
          <li>Pick a package and dates on Passionfroot.</li>
          <li>Get a booking confirmation, then an invoice.</li>
          <li>Share your creative assets and copy.</li>
          <li>The newsletter feature, directory pin, and cross-posts go live.</li>
        </ol>
      </section>
      <section aria-labelledby="swaps">
        <h2 id="swaps">Newsletter recommendation swaps</h2>
        <p>Yaro also considers recommendation swaps with complementary newsletters, especially independent writers covering AI, operations, software, or founder practice. Swaps are discussed case by case by email.</p>
      </section>
{cta("Book your Launch Spotlight", "Booking, invoicing, and creative hand-off run through Passionfroot. For custom bundles, swaps, or questions, write directly.", book, "Book on Passionfroot →", "mailto:scale@ycoproductions.com", "Email scale@ycoproductions.com", "book")}
{work_with_yaro("partners", "partners-work", "Need more than a placement? Work with Yaro on your AI stack.")}
{render_faqs(faqs, "partners-faq")}
    </main>
"""
    extra = [
        faq_schema(faqs, f"{SITE}/partners/#faq"),
        {
            "@type": "WebPage",
            "@id": f"{SITE}/partners/#webpage",
            "url": f"{SITE}/partners/",
            "name": "Sponsor & Partner Media Kit",
            "isPartOf": {"@id": SITE_ID},
            "significantLink": [PASSIONFROOT, f"{GO}/sponsor/"],
        },
    ]
    title = "Sponsor & Feature Your AI Tool | Yaro on AI and Tech Trends Media Kit"
    desc = f"Sponsor Yaro on AI and Tech Trends (about 3,500 subscribers) and pin your AI tool for 30 days in a {n_dir:,}-item directory, with cross-posts on X, Instagram, Facebook and LinkedIn. Book on Passionfroot."
    return page(title, desc, f"{SITE}/partners/", body, "partners", extra)


def build_sitemap(urls: list[tuple[str, str]]) -> str:
    rows = []
    for loc, lastmod in urls:
        rows.append(
            f"""  <url>
    <loc>{escape(loc)}</loc>
    <lastmod>{escape(lastmod)}</lastmod>
  </url>"""
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(rows)
        + "\n</urlset>\n"
    )


def build_llms(catalog: dict) -> str:
    counts = catalog["counts"]
    days = "\n".join(f"- [{fmt_date(d['date'])}]({SITE}/daily/{d['date']}/)" for d in reversed(catalog["days"]))
    return f"""# Yaro on AI and Tech Trends — Tools

> Host: tools.ycoproductions.com
>
> Practical resources from Yaro Celis and YCO Productions for founders, operators, and tech leaders. This site hosts a starter kit, a curated directory, a daily social-content archive, a glossary, and a partner media kit. The newsletter itself lives at {NEWSLETTER}. Consulting and fractional CTO services live at {SERVICES}.

## Starter Kit

- [Agentic Workflow Starter Kit & Founder AI Readiness Checklist]({SITE}/): A 12-point readiness checklist, {kit.PROMPT_COUNT} copy-paste operator prompts, and a practical AI stack blueprint. Subscribe via the newsletter; there is no separate email list.

## Directory

- [AI Tools & GitHub Directory]({SITE}/directory/): {counts["directory_total"]} unique curated items ({counts["daily_unique"]} from daily social roundups, plus the YCO AI Tools catalog), covering GitHub repositories, AI tools and apps, Product Hunt launches, research papers, and X / tech highlights. Every external URL comes from those sources.

## Daily Archive

{catalog["day_count"]} dated roundup pages, {fmt_date(counts["first_day"])} through {fmt_date(counts["last_day"])}:

- [Daily roundups index]({SITE}/daily/)
{days}

## Glossary and partners

- [AI & Tech Glossary]({SITE}/glossary/): {glossary_mod.TERM_COUNT} answer-first definitions.
- [Sponsor & Partner Media Kit]({SITE}/partners/): Verified positioning for Yaro on AI and Tech Trends (about 3,500 subscribers, three issues a week, about a four-minute read). Launch Spotlight bundle: newsletter feature + 30-day pinned Featured Tool in the directory + cross-post on X, Instagram, Facebook and LinkedIn. Book on Passionfroot: {PASSIONFROOT}

## Related sites

- [Yaro on AI and Tech Trends newsletter]({NEWSLETTER})
- [Subscribe]({NEWSLETTER}/subscribe)
- [YCO Productions services]({SERVICES}): Fractional CTO and AI consulting; start with an AI Workflow Audit strategy call.
- [Sponsor on Passionfroot]({PASSIONFROOT})
"""


ROBOTS = """User-agent: Googlebot
Allow: /

User-agent: Bingbot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: GPTBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Applebot-Extended
Allow: /

User-agent: *
Allow: /

Sitemap: https://tools.ycoproductions.com/sitemap.xml
"""


def clean_generated() -> None:
    """Remove previously generated HTML so the tree stays exact."""
    for rel in ("index.html", "llms.txt", "sitemap.xml", "robots.txt", "styles.css", "site.js"):
        path = ROOT / rel
        if path.exists() and rel not in ("CNAME",):
            # keep writing over these; leftover old dirs handled below
            pass
    for folder in ("directory", "daily", "glossary", "partners"):
        path = ROOT / folder
        if path.is_dir():
            shutil.rmtree(path)


def main() -> None:
    catalog = build_catalog()
    DATA.mkdir(exist_ok=True)
    # Snapshot extracted data so the repo can document counts (not required to rebuild if social-notes is present).
    slim_days = []
    for day in catalog["days"]:
        slim_days.append({"date": day["date"], "counts": day["counts"], "total": day["total"]})
    (DATA / "counts.json").write_text(json.dumps(catalog["counts"] | {"day_count": catalog["day_count"], "glossary_terms": glossary_mod.TERM_COUNT, "prompts": kit.PROMPT_COUNT, "checklist": kit.CHECKLIST_COUNT}, indent=2) + "\n", encoding="utf-8")

    clean_generated()
    write(ROOT / "index.html", build_home(catalog))
    write(ROOT / "directory" / "index.html", build_directory(catalog))
    write(ROOT / "daily" / "index.html", build_daily_index(catalog))
    days = catalog["days"]
    for i, day in enumerate(days):
        prev_date = days[i - 1]["date"] if i else None
        next_date = days[i + 1]["date"] if i < len(days) - 1 else None
        write(ROOT / "daily" / day["date"] / "index.html", build_daily_page(day, prev_date, next_date))
    write(ROOT / "glossary" / "index.html", build_glossary())
    write(ROOT / "partners" / "index.html", build_partners(catalog))

    sitemap_urls = [
        (f"{SITE}/", days[-1]["date"]),
        (f"{SITE}/directory/", days[-1]["date"]),
        (f"{SITE}/daily/", days[-1]["date"]),
    ]
    for day in days:
        sitemap_urls.append((f"{SITE}/daily/{day['date']}/", day["date"]))
    sitemap_urls.extend(
        [
            (f"{SITE}/glossary/", days[-1]["date"]),
            (f"{SITE}/partners/", days[-1]["date"]),
        ]
    )
    write(ROOT / "sitemap.xml", build_sitemap(sitemap_urls))
    write(ROOT / "llms.txt", build_llms(catalog))
    write(ROOT / "robots.txt", ROBOTS)

    # Static assets
    shutil.copyfile(STATIC / "styles.css", ROOT / "styles.css")
    shutil.copyfile(STATIC / "site.js", ROOT / "site.js")
    if (STATIC / "favicon.svg").exists():
        shutil.copyfile(STATIC / "favicon.svg", ROOT / "favicon.svg")
    if not (ROOT / "CNAME").exists():
        (ROOT / "CNAME").write_text("tools.ycoproductions.com\n", encoding="utf-8")
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")

    (ROOT / "README.md").write_text(
        f"""# tools.ycoproductions.com

Static site for **Yaro on AI and Tech Trends**: starter kit, curated directory, daily social-content archive, glossary, and partner media kit.

Regenerate after new social-notes or AItools updates:

```
python3 build.py
```

The generator reads `/workspace/social-notes/posts/` and, when present, the YCO `AItools` catalog. It never invents URLs.

GitHub Pages custom domain: `tools.ycoproductions.com`

Current generated counts are in `data/counts.json`.
""",
        encoding="utf-8",
    )

    print(json.dumps({
        "directory_total": catalog["counts"]["directory_total"],
        "by_category": catalog["counts"]["by_category"],
        "daily_pages": catalog["day_count"],
        "glossary_terms": glossary_mod.TERM_COUNT,
        "prompts": kit.PROMPT_COUNT,
        "checklist": kit.CHECKLIST_COUNT,
        "sitemap_urls": len(sitemap_urls),
    }, indent=2))


if __name__ == "__main__":
    main()

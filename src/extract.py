#!/usr/bin/env python3
"""Extract real curated items from social-notes posts and the AItools catalog.

Never invent URLs, stats, or claims. Only keep links that appear in the source files.
"""
from __future__ import annotations

import json
import re
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlparse, urlunparse

POSTS_DIR = Path("/workspace/social-notes/posts")
AITOOLS_PATH = Path("/tmp/aitools/tools.json")

SKIP_HOSTS = {
    "backend.composio.dev",
    "buffer.com",
    "publish.buffer.com",
    "localhost",
    "127.0.0.1",
    "ycoproductions.com",
    "www.ycoproductions.com",
}

URL_RE = re.compile(r"https?://[^\s<>\]\)\"']+", re.I)
THREAD_ITEM_RE = re.compile(r"^\s*(\d+)\.\s+", re.M)


def clean_url(url: str) -> str | None:
    if not url:
        return None
    url = url.strip().rstrip(").,;\"'”’>")
    # strip leftover punctuation / markdown
    url = url.rstrip("]")
    try:
        p = urlparse(url)
    except Exception:
        return None
    if p.scheme not in ("http", "https") or not p.netloc:
        return None
    host = p.netloc.lower()
    if host.startswith("www."):
        bare = host[4:]
    else:
        bare = host
    if bare in SKIP_HOSTS or host in SKIP_HOSTS:
        return None
    return urlunparse((p.scheme, p.netloc, p.path, p.params, p.query, ""))


def norm_url(url: str) -> str:
    p = urlparse(url)
    host = p.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    path = p.path.rstrip("/")
    return f"{host}{path}".lower()


def clean_text(text: str | None, limit: int = 420) -> str:
    if not text:
        return ""
    text = re.sub(r"\s+", " ", str(text)).strip()
    if len(text) > limit:
        text = text[: limit - 1].rsplit(" ", 1)[0] + "…"
    return text


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def thread_texts(obj) -> list[str]:
    if not isinstance(obj, dict):
        return []
    meta = obj.get("metadata") or {}
    # twitter thread
    for key in ("twitter", "x"):
        block = meta.get(key) if isinstance(meta, dict) else None
        if isinstance(block, dict) and isinstance(block.get("thread"), list):
            out = []
            for t in block["thread"]:
                if isinstance(t, dict) and t.get("text"):
                    out.append(t["text"])
                elif isinstance(t, str):
                    out.append(t)
            if out:
                return out
    if isinstance(obj.get("x_thread"), list):
        return [t for t in obj["x_thread"] if isinstance(t, str)]
    if isinstance(obj.get("text"), str):
        return [obj["text"]]
    return []


def parse_numbered_thread(texts: list[str]) -> list[dict]:
    """Pull numbered items with a trailing http(s) URL from social thread copy."""
    items = []
    # Skip a short intro tweet without a leading number when possible
    chunks = []
    for t in texts:
        if THREAD_ITEM_RE.match(t) or (chunks and re.match(r"^\s*\d+\.\s+", t)):
            chunks.append(t)
        elif "http://" in t or "https://" in t:
            # some items are the whole post including intro; split by numbered lines
            parts = re.split(r"\n(?=\s*\d+\.\s+)", t)
            for part in parts:
                if THREAD_ITEM_RE.match(part) or URL_RE.search(part):
                    chunks.append(part)
    # If nothing matched, try the raw texts except the first intro
    if not chunks:
        chunks = texts[1:] if len(texts) > 1 else texts

    seen = set()
    for chunk in chunks:
        urls = [clean_url(u) for u in URL_RE.findall(chunk)]
        urls = [u for u in urls if u]
        if not urls:
            continue
        primary = urls[0]
        key = norm_url(primary)
        if key in seen:
            continue
        seen.add(key)
        lines = [ln.strip() for ln in chunk.strip().splitlines() if ln.strip()]
        title = lines[0] if lines else primary
        title = re.sub(r"^\s*\d+\.\s+", "", title)
        # drop a trailing bare URL line from title
        title = URL_RE.sub("", title).strip(" -–—:")
        # If title still includes parenthetical meta, keep it (it's from source)
        body_lines = []
        for ln in lines[1:]:
            if URL_RE.fullmatch(ln.strip().rstrip(").,;")) or ln.strip().startswith("http"):
                continue
            body_lines.append(URL_RE.sub("", ln).strip())
        summary = clean_text(" ".join(body_lines))
        items.append({"title": clean_text(title, 180), "url": primary, "summary": summary, "extra_urls": urls[1:]})
    return items


def dated_dirs() -> list[Path]:
    if not POSTS_DIR.exists():
        return []
    days = [p for p in POSTS_DIR.iterdir() if p.is_dir() and re.match(r"\d{4}-\d{2}-\d{2}$", p.name)]
    return sorted(days, key=lambda p: p.name)


def item(
    *,
    title: str,
    url: str,
    category: str,
    date: str,
    summary: str,
    tags: list[str] | None = None,
    source: str,
    extra: dict | None = None,
) -> dict | None:
    url = clean_url(url)
    title = clean_text(title, 180)
    if not url or not title:
        return None
    rec = {
        "title": title,
        "url": url,
        "category": category,
        "date": date,
        "summary": clean_text(summary),
        "tags": [t for t in (tags or []) if t],
        "source": source,
        "id": norm_url(url),
    }
    if extra:
        rec["extra"] = extra
    return rec


def extract_gh_picks(day: Path, date: str) -> list[dict]:
    data = load_json(day / "gh-picks.json")
    out = []
    if not isinstance(data, dict):
        return out
    for pick in data.get("picks") or []:
        if not isinstance(pick, dict):
            continue
        rec = item(
            title=pick.get("repo") or pick.get("title") or "",
            url=pick.get("url") or "",
            category="github",
            date=date,
            summary=pick.get("note") or pick.get("summary") or "",
            tags=["github", "trending"],
            source=f"GitHub of the day {date}",
            extra={k: pick[k] for k in ("stars_today", "total_stars", "rank") if k in pick},
        )
        if rec:
            out.append(rec)
    return out


def extract_apps(day: Path, date: str) -> list[dict]:
    data = load_json(day / "apps-roundup.json")
    out = []
    if not isinstance(data, dict):
        return out
    for it in data.get("items") or []:
        if not isinstance(it, dict):
            continue
        urls = []
        links = it.get("links") or []
        if isinstance(links, list):
            for link in links:
                if isinstance(link, dict) and link.get("url"):
                    urls.append(link["url"])
                elif isinstance(link, str):
                    urls.append(link)
        elif isinstance(links, str):
            urls.extend(URL_RE.findall(links))
        # prefer first clean url
        primary = None
        for u in urls:
            c = clean_url(u)
            if c:
                primary = c
                break
        rec = item(
            title=it.get("title") or "",
            url=primary or "",
            category="tools-apps",
            date=date,
            summary=it.get("why_it_matters") or it.get("summary") or "",
            tags=["apps", "ai-tools"],
            source=f"Top AI apps {date}",
        )
        if rec:
            out.append(rec)
    return out


def first_link(value) -> str:
    if isinstance(value, str):
        return clean_url(value) or value
    if isinstance(value, dict):
        return first_link(value.get("url") or value.get("href") or "")
    if isinstance(value, list):
        for v in value:
            u = first_link(v)
            if u:
                return u
    return ""


def authors_text(value) -> str:
    if not value:
        return ""
    if isinstance(value, list):
        return ", ".join(str(a) for a in value if a)
    return str(value)


def extract_research(day: Path, date: str) -> list[dict]:
    out = []
    data = load_json(day / "research-roundup.json")
    if isinstance(data, dict):
        for it in data.get("items") or []:
            if not isinstance(it, dict):
                continue
            url = (
                it.get("arxiv")
                or first_link(it.get("links"))
                or it.get("url")
                or it.get("hf_page")
                or ""
            )
            authors = authors_text(it.get("authors"))
            summary = it.get("why_it_matters") or it.get("summary") or it.get("plain_words") or ""
            if authors and summary:
                summary = f"{summary} Authors: {authors}."
            elif authors:
                summary = f"Authors: {authors}."
            rec = item(
                title=it.get("title") or "",
                url=url,
                category="research",
                date=date,
                summary=summary,
                tags=["research", "arxiv"] if "arxiv" in (url or "") else ["research"],
                source=f"Research roundup {date}",
            )
            if rec:
                out.append(rec)
    pick = load_json(day / "arxiv-pick.json")
    if isinstance(pick, dict):
        summary = pick.get("why_it_matters") or pick.get("summary") or ""
        rec = item(
            title=pick.get("title") or "",
            url=pick.get("arxiv_url") or pick.get("hf_page") or pick.get("project_url") or pick.get("code_url") or "",
            category="research",
            date=date,
            summary=summary,
            tags=["research", "arxiv"],
            source=f"ArXiv pick {date}",
        )
        if rec:
            out.append(rec)
    return out


CTA_TITLES = {
    "read the paper",
    "read it",
    "read the paper:",
    "code",
    "code:",
    "project page",
    "project page:",
    "project",
    "arxiv",
}


def extract_arxiv_thread(day: Path, date: str) -> list[dict]:
    """Parse the single-paper 'Top arXiv paper of the day' threads used on earlier dates."""
    data = load_json(day / "x-arxiv.json")
    if data is None:
        return []
    texts = thread_texts(data)
    if not texts:
        return []
    title = ""
    # Quoted title in the intro tweet
    m = re.search(r"\"([^\"]{8,200})\"", texts[0])
    if not m:
        m = re.search('\u201c([^\u201d]{8,200})\u201d', texts[0])
    if m:
        title = m.group(1).strip()
    urls = []
    summary_parts = []
    for t in texts:
        for u in URL_RE.findall(t):
            c = clean_url(u)
            if c:
                urls.append(c)
        low = t.lower()
        if low.startswith("the idea:") or low.startswith("why it matters:"):
            summary_parts.append(re.sub(r"^(The idea:|Why it matters:)\s*", "", t, flags=re.I).strip())
    # Prefer an arxiv.org URL when present
    url = next((u for u in urls if "arxiv.org" in u), urls[0] if urls else "")
    if not title or title.strip().lower() in CTA_TITLES:
        return []
    rec = item(
        title=title,
        url=url,
        category="research",
        date=date,
        summary=" ".join(summary_parts),
        tags=["research", "arxiv"],
        source=f"ArXiv paper of the day {date}",
    )
    return [rec] if rec else []


def extract_culture(day: Path, date: str) -> list[dict]:
    data = load_json(day / "culture-roundup.json")
    out = []
    if not isinstance(data, dict):
        return out
    for it in data.get("items") or []:
        if not isinstance(it, dict):
            continue
        copy = it.get("copy")
        if isinstance(copy, list):
            copy_text = " ".join(str(x) for x in copy)
        else:
            copy_text = copy or ""
        summary = it.get("why") or copy_text
        rec = item(
            title=it.get("title") or "",
            url=it.get("link") or it.get("url") or "",
            category="x-highlights",
            date=date,
            summary=summary,
            tags=["culture", it.get("area")] if it.get("area") else ["culture"],
            source=f"Tech × Culture {date}",
        )
        if rec:
            out.append(rec)
    return out


def extract_thread_file(path: Path, date: str, category: str, source: str, tags: list[str]) -> list[dict]:
    data = load_json(path)
    if data is None:
        return []
    texts = thread_texts(data)
    out = []
    for parsed in parse_numbered_thread(texts):
        rec = item(
            title=parsed["title"],
            url=parsed["url"],
            category=category,
            date=date,
            summary=parsed["summary"],
            tags=tags,
            source=source,
        )
        if rec:
            out.append(rec)
    return out


def merge_prefer_structured(existing: list[dict], newcomers: list[dict]) -> list[dict]:
    """Keep first occurrence of a URL (caller should pass structured sources first)."""
    seen = {r["id"] for r in existing}
    for rec in newcomers:
        if rec["id"] not in seen:
            existing.append(rec)
            seen.add(rec["id"])
    return existing


def extract_day(day: Path) -> dict:
    date = day.name
    sections = {
        "product-hunt": [],
        "github": [],
        "tools-apps": [],
        "research": [],
        "x-highlights": [],
    }

    sections["github"] = extract_gh_picks(day, date)
    merge_prefer_structured(
        sections["github"],
        extract_thread_file(day / "x-gh.json", date, "github", f"GitHub of the day {date}", ["github", "trending"]),
    )

    sections["product-hunt"] = extract_thread_file(
        day / "x-ph.json", date, "product-hunt", f"Product Hunt of the day {date}", ["product-hunt"]
    )
    if not sections["product-hunt"]:
        sections["product-hunt"] = extract_thread_file(
            day / "ig-ph.json", date, "product-hunt", f"Product Hunt of the day {date}", ["product-hunt"]
        )

    sections["tools-apps"] = extract_apps(day, date)

    sections["research"] = extract_research(day, date)
    merge_prefer_structured(sections["research"], extract_arxiv_thread(day, date))
    # Numbered research threads, if any, excluding CTA-only titles
    threaded = []
    for rec in extract_thread_file(day / "x-arxiv.json", date, "research", f"Research {date}", ["research", "arxiv"]):
        if rec["title"].strip().lower() not in CTA_TITLES and not rec["title"].strip().lower().startswith("read "):
            threaded.append(rec)
    merge_prefer_structured(sections["research"], threaded)

    sections["x-highlights"] = extract_culture(day, date)
    merge_prefer_structured(
        sections["x-highlights"],
        extract_thread_file(day / "x-x.json", date, "x-highlights", f"X / tech highlights {date}", ["x", "highlights"]),
    )

    counts = {k: len(v) for k, v in sections.items()}
    highlights = []
    for key in ("github", "product-hunt", "tools-apps", "research", "x-highlights"):
        highlights.extend(sections[key][:1])
    return {
        "date": date,
        "sections": sections,
        "counts": counts,
        "total": sum(counts.values()),
        "highlights": highlights[:5],
    }


def extract_aitools() -> list[dict]:
    if not AITOOLS_PATH.exists():
        return []
    data = load_json(AITOOLS_PATH)
    if not isinstance(data, dict):
        return []
    out = []
    for t in data.get("tools") or []:
        if not isinstance(t, dict):
            continue
        cat = t.get("category") or "AI tools"
        m = re.match(r"\[([^\]]+)\]\([^)]+\)", cat)
        if m:
            cat = m.group(1)
        cat = cat.strip(" :.")
        tags = list(t.get("tags") or [])
        if cat:
            tags.append(cat)
        rec = item(
            title=t.get("name") or "",
            url=t.get("url") or "",
            category="tools-apps",
            date=(t.get("added_date") or "")[:10],
            summary=t.get("description") or t.get("why_use") or "",
            tags=tags,
            source="YCO AI Tools directory",
            extra={"aitools_category": cat} if cat else None,
        )
        if rec:
            out.append(rec)
    return out


def build_catalog() -> dict:
    days = []
    for d in dated_dirs():
        days.append(extract_day(d))

    # Daily items (structured + thread-parsed)
    daily_items = []
    for day in days:
        for section in day["sections"].values():
            daily_items.extend(section)

    aitools = extract_aitools()

    # Directory: daily first (fresher summaries), then AItools filling gaps
    directory = []
    seen = set()
    for rec in daily_items + aitools:
        if rec["id"] in seen:
            continue
        seen.add(rec["id"])
        directory.append(rec)

    by_cat = defaultdict(int)
    for rec in directory:
        by_cat[rec["category"]] += 1

    return {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "day_count": len(days),
        "days": days,
        "directory": directory,
        "counts": {
            "directory_total": len(directory),
            "daily_unique": len({r["id"] for r in daily_items}),
            "daily_mentions": len(daily_items),
            "aitools": len(aitools),
            "by_category": dict(by_cat),
            "first_day": days[0]["date"] if days else None,
            "last_day": days[-1]["date"] if days else None,
        },
    }


if __name__ == "__main__":
    catalog = build_catalog()
    print(json.dumps(catalog["counts"], indent=2))
    print("days", catalog["day_count"])
    # sample missing urls check
    empty = [d["date"] for d in catalog["days"] if d["total"] == 0]
    print("empty days", empty)

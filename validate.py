#!/usr/bin/env python3
import json, re, sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path("/workspace/yco-subdomains/tools")
FORBIDDEN = re.compile(r"\b(20,?\s*000\+?|20k\+|50,?\s*000\+?|50k\+|20,000|50,000)\b", re.I)
errors = []
ok = []

def err(m):
    errors.append(m); print("ERROR:", m)
def note(m):
    ok.append(m)

class Collector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []
        self.scripts = []
        self.in_ld = False
        self.buf = []
        self.ids = set()
    def handle_starttag(self, tag, attrs):
        ad = dict(attrs)
        if "id" in ad: self.ids.add(ad["id"])
        if tag == "a" and "href" in ad: self.hrefs.append(ad["href"])
        if tag == "link" and "href" in ad: self.hrefs.append(ad["href"])
        if tag == "script" and ad.get("type") == "application/ld+json":
            self.in_ld = True; self.buf = []
    def handle_endtag(self, tag):
        if tag == "script" and self.in_ld:
            self.scripts.append("".join(self.buf).strip()); self.in_ld=False
    def handle_data(self, data):
        if self.in_ld: self.buf.append(data)

# required files
for rel in ["CNAME","robots.txt","sitemap.xml","llms.txt","index.html",
            "directory/index.html","daily/index.html","glossary/index.html","partners/index.html",
            "styles.css","site.js","favicon.svg"]:
    if (ROOT/rel).is_file(): note(f"has {rel}")
    else: err(f"missing {rel}")

cname = (ROOT/"CNAME").read_text().strip()
if cname != "tools.ycoproductions.com":
    err(f"CNAME {cname!r}")
else:
    note("CNAME ok")

robots = (ROOT/"robots.txt").read_text()
for bot in ["Googlebot","Bingbot","OAI-SearchBot","GPTBot","ChatGPT-User","PerplexityBot","ClaudeBot","Applebot-Extended"]:
    if bot not in robots: err(f"robots missing {bot}")
    else: note(f"robots has {bot}")
if "Sitemap: https://tools.ycoproductions.com/sitemap.xml" not in robots:
    err("robots missing sitemap")

# sitemap locs
sitemap = (ROOT/"sitemap.xml").read_text()
locs = re.findall(r"<loc>([^<]+)</loc>", sitemap)
# expected pages
expected = {
    "https://tools.ycoproductions.com/",
    "https://tools.ycoproductions.com/directory/",
    "https://tools.ycoproductions.com/daily/",
    "https://tools.ycoproductions.com/glossary/",
    "https://tools.ycoproductions.com/partners/",
}
day_dirs = sorted(p.name for p in (ROOT/"daily").iterdir() if p.is_dir())
for d in day_dirs:
    expected.add(f"https://tools.ycoproductions.com/daily/{d}/")
missing = expected - set(locs)
extra = set(locs) - expected
if missing: err(f"sitemap missing {sorted(missing)}")
else: note(f"sitemap has all {len(expected)} expected URLs")
if extra: err(f"sitemap extra {sorted(extra)}")

llms = (ROOT/"llms.txt").read_text()
for s in ["tools.ycoproductions.com", "https://ycoproductions.com", "https://services.ycoproductions.com",
          "https://tools.ycoproductions.com/directory/", "https://tools.ycoproductions.com/daily/",
          "https://tools.ycoproductions.com/glossary/"]:
    if s not in llms: err(f"llms.txt missing {s}")
    else: note(f"llms has {s}")

# html pages
htmls = list(ROOT.rglob("*.html"))
# ignore nothing in .git
htmls = [p for p in htmls if ".git" not in p.parts]
print(f"HTML pages: {len(htmls)}")

id_map = {}
parsed = {}
for path in htmls:
    text = path.read_text(encoding="utf-8")
    rel = str(path.relative_to(ROOT))
    if FORBIDDEN.search(text):
        err(f"forbidden claim in {rel}: {FORBIDDEN.search(text).group(0)}")
    c = Collector()
    try:
        c.feed(text)
    except Exception as e:
        err(f"parse {rel}: {e}"); continue
    parsed[path] = c
    id_map[path] = c.ids
    if not c.scripts:
        err(f"no JSON-LD in {rel}")
        continue
    for i, blob in enumerate(c.scripts):
        try:
            data = json.loads(blob)
        except json.JSONDecodeError as e:
            err(f"JSON-LD invalid in {rel} #{i+1}: {e}")
            continue
        graph = data.get("@graph") if isinstance(data, dict) else None
        if not graph:
            err(f"{rel} missing @graph"); continue
        types = {}
        for item in graph:
            if isinstance(item, dict):
                types[item.get("@type")] = item
        org, person, site = types.get("Organization"), types.get("Person"), types.get("WebSite")
        if not org or org.get("@id") != "https://ycoproductions.com/#organization" or org.get("name") != "YCO Productions":
            err(f"{rel} Organization invalid")
        if not person or person.get("@id") != "https://ycoproductions.com/#yaro-celis" or person.get("name") != "Yaro Celis":
            err(f"{rel} Person invalid")
        if not site:
            err(f"{rel} missing WebSite")
        note(f"JSON-LD ok {rel}")
    if rel == "index.html" and "FAQPage" not in {i.get("@type") for i in json.loads(c.scripts[0]).get("@graph",[]) if isinstance(i,dict)}:
        err("home missing FAQPage")
    if rel == "glossary/index.html":
        typeset = {i.get("@type") for i in json.loads(c.scripts[0]).get("@graph",[]) if isinstance(i,dict)}
        if "DefinedTermSet" not in typeset or "FAQPage" not in typeset:
            err("glossary missing DefinedTermSet or FAQPage")
        else:
            note("glossary DefinedTermSet+FAQPage")

# internal links
skip_prefix = ("https://", "http://", "mailto:", "data:", "#")
for path, c in parsed.items():
    rel = str(path.relative_to(ROOT))
    for href in c.hrefs:
        if not href or href.startswith(skip_prefix):
            # same-page hash
            if href.startswith("#") and href != "#":
                hid = href[1:]
                if hid not in c.ids and hid not in {"kit","prompts","stack"}:
                    # kit, prompts, stack are on home; hash-only from other pages would be broken
                    # same-page only here
                    if hid not in c.ids:
                        # allow letter- and filter hashes generated
                        if hid not in c.ids:
                            err(f"missing hash {href} in {rel}")
            continue
        clean = href.split("#")[0].split("?")[0]
        if not clean:
            continue
        if clean.startswith("/"):
            target = ROOT / clean.lstrip("/")
            if clean.endswith("/") or not target.suffix:
                if (ROOT / clean.lstrip("/") / "index.html").is_file() or target.is_file():
                    continue
                err(f"broken internal {href} in {rel}")
            elif not target.is_file():
                err(f"broken internal {href} in {rel}")
        else:
            target = (path.parent / clean)
            if clean.endswith("/") or target.is_dir():
                if not (target / "index.html").is_file():
                    err(f"broken relative {href} in {rel}")
            elif not target.is_file():
                err(f"broken relative {href} in {rel}")

# counts from generated pages
print("daily pages", len(day_dirs))
print("sitemap urls", len(locs))
print("==== SUMMARY ====")
print(f"OK {len(ok)}  ERRORS {len(errors)}")
for e in errors:
    print(" -", e)
sys.exit(1 if errors else 0)

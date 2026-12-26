#!/usr/bin/env python3
"""Collect the technical SEO facts of one or more URLs from their raw HTML and headers.

Usage:
  python3 seo_probe.py https://example.com/ https://example.com/page
  python3 seo_probe.py --sitemap https://example.com/sitemap.xml --limit 25
  python3 seo_probe.py --json https://example.com/

Read-only GET requests, standard library only. It does not run JavaScript, so compare its
output with a rendered page before calling content missing.
"""
import argparse
import gzip
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

AGENT = "Mozilla/5.0 (compatible; seo-audit/1.0)"
MAX_BYTES = 15 * 1024 * 1024
MAX_HOPS = 10


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def get(url):
    """One request without following redirects: (status, headers, body, error)."""
    req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept-Encoding": "gzip"})
    try:
        try:
            res = OPENER.open(req, timeout=25)
        except urllib.error.HTTPError as err:
            res = err
        with res:
            body = res.read(MAX_BYTES)
            if res.headers.get("Content-Encoding", "").lower() == "gzip":
                body = gzip.decompress(body)
            return res.status, res.headers, body, None
    except (OSError, ValueError, EOFError) as err:
        return None, {}, b"", str(err)


def follow(url):
    chain, seen = [], set()
    while True:
        status, headers, body, error = get(url)
        chain.append({"url": url, "status": status})
        target = headers.get("Location") if status in (301, 302, 303, 307, 308) else None
        if not target:
            return chain, headers, body, error
        seen.add(url)
        url = urllib.parse.urljoin(url, target)
        if url in seen:
            return chain, headers, b"", "redirect loop"
        if len(chain) > MAX_HOPS:
            return chain, headers, b"", f"more than {MAX_HOPS} redirects"


class Page(HTMLParser):
    SKIP = {"script", "style", "noscript", "template"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.titles, self.h1, self.canonicals, self.robots = [], [], [], []
        self.hreflang, self.links, self.jsonld, self.text = [], [], [], []
        self.description = self.lang = None
        self.images = self.images_no_alt = self.clickable_without_href = 0
        self._capture = None
        self._skip = self._svg = 0

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag == "svg":
            self._svg += 1
        if tag in self.SKIP:
            self._skip += 1
            if tag == "script" and a.get("type", "").lower() == "application/ld+json":
                self.jsonld.append("")
                self._capture = "jsonld"
        elif tag == "html":
            self.lang = a.get("lang")
        elif tag == "title" and not self._svg:
            self.titles.append("")
            self._capture = "title"
        elif tag == "h1":
            self.h1.append("")
            self._capture = "h1"
        elif tag == "meta":
            name = a.get("name", "").lower()
            if name == "description":
                self.description = a.get("content")
            elif name in ("robots", "googlebot", "bingbot"):
                self.robots.append(f"{name}: {a.get('content', '')}")
        elif tag == "link":
            rel = a.get("rel", "").lower().split()
            if "canonical" in rel:
                self.canonicals.append(a.get("href", ""))
            if "alternate" in rel and a.get("hreflang"):
                self.hreflang.append((a["hreflang"], a.get("href", "")))
        elif tag == "a":
            if a.get("href"):
                self.links.append(a["href"])
            else:
                self.clickable_without_href += 1
        elif tag == "img":
            self.images += 1
            self.images_no_alt += "alt" not in a

    def handle_endtag(self, tag):
        if tag == "svg" and self._svg:
            self._svg -= 1
        if tag in self.SKIP and self._skip:
            self._skip -= 1
        if tag in ("script", "title", "h1"):
            self._capture = None

    def handle_data(self, data):
        if self._capture == "jsonld":
            self.jsonld[-1] += data
        elif self._capture == "title":
            self.titles[-1] += data
        elif not self._skip:
            if self._capture == "h1":
                self.h1[-1] += data
            self.text.append(data)


def jsonld_types(node):
    if isinstance(node, list):
        return [t for item in node for t in jsonld_types(item)]
    if not isinstance(node, dict):
        return []
    kind = node.get("@type", [])
    found = [kind] if isinstance(kind, str) else [k for k in kind if isinstance(k, str)]
    return found + [t for value in node.values() for t in jsonld_types(value)]


def comparable(url):
    """The same URL in one spelling: an empty path is "/", and scheme and host ignore case."""
    parts = urllib.parse.urlsplit(url)
    return parts._replace(scheme=parts.scheme.lower(), netloc=parts.netloc.lower(),
                          path=parts.path or "/", fragment="").geturl()


def clean(text):
    return re.sub(r"\s+", " ", text or "").strip()


def probe(url):
    chain, headers, body, error = follow(url)
    final, status = chain[-1]["url"], chain[-1]["status"]
    out = {"url": url, "chain": chain, "final_url": final, "status": status, "error": error,
           "content_type": headers.get("Content-Type", ""), "bytes": len(body), "findings": []}
    note = out["findings"].append
    if error:
        note(f"request failed: {error}")
        return out
    if len(chain) > 2:
        note(f"redirect chain with {len(chain) - 1} hops")
    if any(hop["status"] in (302, 303, 307) for hop in chain[:-1]):
        note("temporary redirect in the chain: confirm the move is temporary")
    if status != 200:
        note(f"final status is {status}")
    header_robots = headers.get_all("X-Robots-Tag") or []
    out["x_robots_tag"] = header_robots
    if "html" not in out["content_type"]:
        if any(re.search(r"\b(noindex|none)\b", h, re.I) for h in header_robots):
            note("noindex in the X-Robots-Tag header")
        return out

    charset = re.search(r"charset=[\"']?([\w-]+)", out["content_type"], re.I)
    try:
        html = body.decode(charset.group(1) if charset else "utf-8", "replace")
    except LookupError:
        html = body.decode("utf-8", "replace")
    page = Page()
    page.feed(html)
    page.close()

    canonicals = [urllib.parse.urljoin(final, c.strip()) for c in page.canonicals]
    types, bad_json = [], 0
    for block in page.jsonld:
        try:
            types += jsonld_types(json.loads(block))
        except ValueError:
            bad_json += 1
    host = urllib.parse.urlsplit(final).netloc
    internal = {urllib.parse.urldefrag(urllib.parse.urljoin(final, link))[0] for link in page.links
                if urllib.parse.urlsplit(urllib.parse.urljoin(final, link)).netloc == host}
    text = clean(" ".join(page.text))
    out.update({
        "title": clean(page.titles[0]) if page.titles else None, "description": clean(page.description) or None,
        "lang": page.lang, "robots_meta": page.robots, "canonical": canonicals, "h1": [clean(h) for h in page.h1],
        "hreflang": page.hreflang, "jsonld_types": sorted(set(types)), "text_chars": len(text),
        "internal_links": len(internal), "images": page.images, "images_without_alt": page.images_no_alt,
    })

    directives = " ".join(page.robots + header_robots).lower()
    if re.search(r"\b(noindex|none)\b", directives):
        note("noindex is present")
    if "nosnippet" in directives or re.search(r"max-snippet:\s*0\b", directives):
        note("snippets are disabled, which also limits use in Google AI features")
    if re.search(r"\bno(archive|cache)\b", directives):
        note("noarchive or nocache is present: see Bing's 2027 change to AI preferences")
    if not out["title"]:
        note("no title in the raw HTML")
    if len(page.titles) > 1:
        note(f"{len(page.titles)} title elements")
    if not out["description"]:
        note("no meta description in the raw HTML")
    if not page.h1:
        note("no h1 in the raw HTML")
    if not canonicals:
        note("no canonical in the raw HTML")
    elif len({comparable(c) for c in canonicals}) > 1:
        note("conflicting canonical elements")
    elif comparable(canonicals[0]) != comparable(final):
        note(f"canonical points to another URL: {canonicals[0]}")
    if page.canonicals and not page.canonicals[0].strip().lower().startswith(("http://", "https://")):
        note("canonical is not an absolute URL")
    if bad_json:
        note(f"{bad_json} JSON-LD block(s) do not parse")
    if len(text) < 500:
        note(f"only {len(text)} characters of text in the raw HTML: check the rendered page")
    if not internal:
        note("no internal links in the raw HTML")
    if page.images_no_alt:
        note(f"{page.images_no_alt} of {page.images} images have no alt attribute")
    if len(html.encode()) > 2 * 1024 * 1024:
        note("HTML is larger than 2 MB")
    return out


def sitemap_urls(url, limit, depth=0):
    chain, _, body, error = follow(url)
    if error or chain[-1]["status"] != 200:
        print(f"sitemap {url}: {error or chain[-1]['status']}", file=sys.stderr)
        return []
    if body[:2] == b"\x1f\x8b":
        body = gzip.decompress(body)
    if b"<!DOCTYPE" in body[:2000].upper():
        print(f"sitemap {url}: has a DOCTYPE, so it is not a plain sitemap", file=sys.stderr)
        return []
    try:
        root = ET.fromstring(body)
    except ET.ParseError as err:
        print(f"sitemap {url}: not valid XML ({err})", file=sys.stderr)
        return []
    locs = [clean(el.text) for el in root.iterfind("{*}url/{*}loc") if el.text]
    if root.tag.endswith("sitemapindex") and depth == 0:
        for child in root.iterfind("{*}sitemap/{*}loc"):
            if len(locs) >= limit:
                break
            locs += sitemap_urls(clean(child.text), limit - len(locs), depth + 1)
    return locs[:limit]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="*")
    ap.add_argument("--sitemap", help="also probe URLs listed in this sitemap or sitemap index")
    ap.add_argument("--limit", type=int, default=25, help="most sitemap URLs to probe (default 25)")
    ap.add_argument("--delay", type=float, default=1.0, help="seconds between pages (default 1)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    urls = list(args.urls)
    if args.sitemap:
        urls += sitemap_urls(args.sitemap, args.limit)
    urls = list(dict.fromkeys(urls))
    if not urls:
        ap.error("give at least one URL, or a sitemap that lists some")
    if any(urllib.parse.urlsplit(u).scheme not in ("http", "https") for u in urls):
        ap.error("every URL must start with http:// or https://")

    results = []
    for i, url in enumerate(urls):
        if i:
            time.sleep(max(args.delay, 0))
        results.append(probe(url))
    if not args.json:
        for r in results:
            print(f"\n{r['url']}")
            print("  status          " + " -> ".join(f"{h['status']} {h['url']}" for h in r["chain"]))
            for key in ("title", "description", "canonical", "robots_meta", "x_robots_tag", "h1", "jsonld_types",
                        "text_chars", "internal_links"):
                if r.get(key) not in (None, [], ""):
                    print(f"  {key:16}{r[key]}")
            for finding in r["findings"] or ["nothing flagged"]:
                print(f"  - {finding}")
        for field in ("title", "description"):
            pages = {}
            for r in results:
                if r.get(field):
                    pages.setdefault(r[field], set()).add(r["final_url"])
            for value, urls_with_it in pages.items():
                if len(urls_with_it) > 1:
                    print(f"\nSame {field} on {len(urls_with_it)} URLs: {value}")
    else:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

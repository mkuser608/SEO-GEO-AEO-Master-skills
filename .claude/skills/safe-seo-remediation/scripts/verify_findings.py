#!/usr/bin/env python3
"""Test an SEO report's findings again before anyone reads them.

Usage:
  python3 verify_findings.py findings.json
  python3 verify_findings.py findings.json --root path/to/repository
  python3 verify_findings.py --example

Every finding is fetched or read again and marked REPRODUCED, NOT REPRODUCED or UNVERIFIED.
The report is also checked for unknown source IDs, promises, unsourced percentages, AI citation
claims without samples, index claims without engine data, and risky fixes that skip approval.

Exits 0 when the report may be sent, 1 when something must be corrected, 2 on bad input.
Read-only GET requests, standard library only. It does not run JavaScript.
"""
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

AGENT = "Mozilla/5.0 (compatible; seo-audit/1.0)"
MAX_BYTES = 15 * 1024 * 1024
MAX_HOPS = 10
REFUSED = {401, 403, 429, 503}
SEVERITIES = {"P0", "P1", "P2", "P3"}
CONFIDENCE = {"confirmed", "likely", "needs access"}
REQUIRED = ("id", "title", "severity", "confidence", "evidence", "sources", "fix", "validate_by")
KINDS = {"status", "final_url", "redirect_hops", "canonical", "noindex", "title", "text_contains", "text_lacks",
         "html_contains", "html_lacks", "jsonld_type", "jsonld_lacks_type", "robots_blocks", "robots_allows",
         "file_contains", "file_lacks"}
EXAMPLE = {"findings": [{
    "id": "TECH-01", "title": "Missing rooms return 200", "severity": "P1", "confidence": "confirmed",
    "evidence": "GET /rooms/does-not-exist returned 200 on 2026-12-26", "sources": ["G-23"],
    "impact": "Not measured", "fix": "Return 404 when the room does not exist", "needs_approval": False,
    "validate_by": "The same request returns 404",
    "checks": [{"url": "https://example.com/rooms/does-not-exist", "kind": "status", "expect": 200},
               {"url": "https://example.com/rooms/does-not-exist", "kind": "noindex", "expect": False}],
}]}

NEGATED = re.compile(r"\b(no|not|never|cannot|can't|nobody|without|isn't|doesn't)\b[^.]{0,40}$", re.I)
PROMISE = re.compile(r"\bguarantee[sd]?\b|\bwill (?:definitely |certainly )?(?:rank|be cited|be indexed|get cited)\b"
                     r"|\bwill (?:increase|boost|double|triple|grow) (?:your |the )?(?:traffic|rankings?|citations?|clicks)\b"
                     r"|\brank(?:s|ed)? (?:#|number )(?:1|one)\b", re.I)
AI_CLAIM = re.compile(r"\b(?:cited|citations?|mentioned|recommended|appears?|shown)\b.{0,60}"
                      r"\b(?:ChatGPT|AI Overviews?|AI Mode|Copilot|Perplexity|Claude|Gemini|AI answers?)\b"
                      r"|\b(?:ChatGPT|AI Overviews?|AI Mode|Copilot|Perplexity|Claude|Gemini)\b.{0,60}"
                      r"\b(?:cites?|mentions?|recommends?|ignores?)\b", re.I)
INDEX_CLAIM = re.compile(r"\b(?:not|never|isn't|aren't) (?:being )?indexed\b|\bde-?indexed\b", re.I)
ENGINE_DATA = re.compile(r"search console|url inspection|page indexing|bing webmaster|site explorer", re.I)
RISKY = re.compile(r"robots\.txt|noindex|\bredirect|canonical|disavow|\bdeploy|"
                   r"\b(?:delete|remove|merge|prune)\b.{0,30}\b(?:pages?|urls?|content|director)", re.I)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


class Unverified(Exception):
    """The check could not be carried out, which is different from being false."""


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.title, self.canonicals, self.robots, self.jsonld, self.text = None, [], [], [], []
        self._in, self._skip, self._svg = None, 0, 0
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if tag == "svg":
            self._svg += 1
        if tag in ("script", "style", "noscript", "template"):
            self._skip += 1
            if a.get("type", "").lower() == "application/ld+json":
                self._in = "jsonld"
                self.jsonld.append("")
        elif tag == "title" and not self._svg and self.title is None:
            self._in, self.title = "title", ""
        elif tag == "meta" and a.get("name", "").lower() in ("robots", "googlebot"):
            self.robots.append(a.get("content", ""))
        elif tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canonicals.append(a.get("href", "").strip())

    def handle_endtag(self, tag):
        if tag == "svg" and self._svg:
            self._svg -= 1
        if tag in ("script", "style", "noscript", "template") and self._skip:
            self._skip -= 1
        if tag in ("script", "title"):
            self._in = None

    def handle_data(self, data):
        if self._in == "jsonld":
            self.jsonld[-1] += data
        elif self._in == "title":
            self.title += data
        elif not self._skip:
            self.text.append(data)


def squash(text):
    """Drop all white space, so that markup between two words cannot hide a match."""
    return re.sub(r"\s+", "", text or "").casefold()


def comparable(url):
    parts = urllib.parse.urlsplit(url)
    return parts._replace(scheme=parts.scheme.lower(), netloc=parts.netloc.lower(), path=parts.path or "/",
                          fragment="").geturl()


def jsonld_types(node):
    if isinstance(node, list):
        return {t for item in node for t in jsonld_types(item)}
    if not isinstance(node, dict):
        return set()
    kind = node.get("@type", [])
    own = {kind} if isinstance(kind, str) else {k for k in kind if isinstance(k, str)}
    return own.union(*(jsonld_types(v) for v in node.values()))


def robots_groups(text):
    groups, agents, rules, in_rules = [], set(), [], False
    for line in text.lstrip("\ufeff").splitlines():
        key, colon, value = line.split("#", 1)[0].partition(":")
        key, value = key.strip().lower(), value.strip()
        if not colon:
            continue
        if key == "user-agent":
            if in_rules:
                groups.append((agents, rules))
                agents, rules, in_rules = set(), [], False
            match = re.match(r"[A-Za-z_-]+", value)
            agents.add("*" if value.startswith("*") else (match.group(0) if match else value).lower())
        elif key in ("allow", "disallow") and agents:
            in_rules = True
            if value:
                rules.append((key == "allow", value))
    return groups + ([(agents, rules)] if agents else [])


def robots_allowed(text, token, path):
    """RFC 9309: a bot's own groups replace "*", the longest rule wins, and allow wins a tie."""
    groups = robots_groups(text)
    names = [token.lower()] + (["googlebot"] if token.lower() == "applebot" else []) + ["*"]
    rules = next((r for r in ([x for a, rs in groups if n in a for x in rs] if any(n in a for a, _ in groups)
                              else None for n in names) if r is not None), [])

    def quote(value):
        return urllib.parse.quote(value, safe="/?#[]@!$&'()*+,;=%:~-._")

    best = (-1, True)
    for allow, rule in rules:
        end = "$" if rule.endswith("$") else ""
        body = rule[:-1] if end else rule
        if re.match(".*".join(re.escape(p) for p in quote(body).split("*")) + end, quote(path)):
            best = max(best, (len(rule.encode()), allow))
    return best[1]


class Checker:
    def __init__(self, root, delay):
        self.root, self.delay, self.cache, self.last = root.resolve(), delay, {}, None

    def get(self, url):
        if url in self.cache:
            return self.cache[url]
        if self.last is not None:
            time.sleep(max(0, self.delay - (time.monotonic() - self.last)))
        req = urllib.request.Request(url, headers={"User-Agent": AGENT})
        try:
            try:
                res = OPENER.open(req, timeout=25)
            except urllib.error.HTTPError as err:
                res = err
            with res:
                result = res.status, res.headers, res.read(MAX_BYTES)
        except (OSError, ValueError) as err:
            raise Unverified(f"request failed: {err}") from err
        finally:
            self.last = time.monotonic()
        self.cache[url] = result
        return result

    def follow(self, url):
        hops = 0
        while True:
            status, headers, body = self.get(url)
            target = headers.get("Location") if status in (301, 302, 303, 307, 308) else None
            if not target:
                return url, hops, status, headers, body
            url, hops = urllib.parse.urljoin(url, target), hops + 1
            if hops > MAX_HOPS:
                raise Unverified(f"more than {MAX_HOPS} redirects")

    def run(self, check):
        """Return (true or false, what was observed)."""
        kind, expect = check["kind"], check.get("expect")
        if kind.startswith("file_"):
            path = (self.root / check["file"]).resolve()
            if not path.is_relative_to(self.root):
                raise Unverified("file is outside --root")
            if not path.is_file():
                raise Unverified("file not found")
            found = squash(str(expect)) in squash(path.read_text(encoding="utf-8", errors="replace"))
            return found == (kind == "file_contains"), "present" if found else "absent"

        url = check["url"]
        if kind.startswith("robots_"):
            parts = urllib.parse.urlsplit(url)
            _, _, status, _, body = self.follow(f"{parts.scheme}://{parts.netloc}/robots.txt")
            if status in REFUSED or status >= 500:
                raise Unverified(f"robots.txt answered {status} to this script")
            path = (parts.path or "/") + (f"?{parts.query}" if parts.query else "")
            allowed = status != 200 or robots_allowed(body.decode("utf-8", "replace"), str(expect), path)
            return allowed == (kind == "robots_allows"), "allowed" if allowed else "blocked"

        if kind == "status":
            status = self.get(url)[0]
            if status in REFUSED:
                raise Unverified(f"answered {status} to this script, which proves nothing about real crawlers")
            return status == expect, status
        final, hops, status, headers, body = self.follow(url)
        if kind == "redirect_hops":
            return hops == expect, hops
        if kind == "final_url":
            return comparable(final) == comparable(urllib.parse.urljoin(url, str(expect))), final
        if status in REFUSED:
            raise Unverified(f"answered {status} to this script")
        html = body.decode(headers.get_content_charset() or "utf-8", "replace")
        page = Page(html)
        if kind == "canonical":
            seen = sorted({comparable(urllib.parse.urljoin(final, c)) for c in page.canonicals})
            return seen == ([] if expect is None else [comparable(urllib.parse.urljoin(url, expect))]), seen or "none"
        if kind == "noindex":
            header = headers.get_all("X-Robots-Tag") or []
            seen = any(re.search(r"\b(noindex|none)\b", v, re.I) for v in page.robots + header)
            return seen == expect, seen
        if kind == "title":
            return squash(page.title) == squash(expect), (page.title or "none").strip()
        if kind.startswith("jsonld_"):
            types = set()
            for block in page.jsonld:
                try:
                    types |= jsonld_types(json.loads(block))
                except ValueError:
                    pass
            return (expect in types) == (kind == "jsonld_type"), ", ".join(sorted(types)) or "none"
        haystack = html if kind.startswith("html_") else " ".join(page.text)
        found = squash(str(expect)) in squash(haystack)
        return found == kind.endswith("_contains"), "present" if found else "absent"


def known_sources():
    """Source IDs listed beside this script, or None when the skill's references are missing."""
    refs = Path(__file__).resolve().parent.parent / "references"
    for name in ("source-library.md", "sources.md"):
        if (refs / name).is_file():
            return set(re.findall(r"^(?:### |\| )([A-Z]-\d{2})\b", (refs / name).read_text(encoding="utf-8"), re.M))
    return None


def strings(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for key, value in node.items():
            if key != "checks":
                yield from strings(value)
    elif isinstance(node, list):
        for value in node:
            yield from strings(value)


def shape_errors(f):
    errors = [f"missing {key}" for key in REQUIRED if not f.get(key)]
    if f.get("severity") and f["severity"] not in SEVERITIES:
        errors.append(f"severity must be one of {', '.join(sorted(SEVERITIES))}")
    if f.get("confidence") and f["confidence"] not in CONFIDENCE:
        errors.append(f"confidence must be one of {', '.join(sorted(CONFIDENCE))}")
    if not isinstance(f.get("sources", []), list):
        errors.append("sources must be a list")
    checks = f.get("checks", [])
    if not isinstance(checks, list):
        return errors + ["checks must be a list"]
    for n, c in enumerate(checks, 1):
        if not isinstance(c, dict) or c.get("kind") not in KINDS:
            errors.append(f"check {n}: kind must be one of {', '.join(sorted(KINDS))}")
        elif "expect" not in c or (c["expect"] in (None, "") and c["kind"] != "canonical"):
            errors.append(f"check {n}: missing expect")
        elif c["kind"].startswith("file_"):
            if not isinstance(c.get("file"), str):
                errors.append(f"check {n}: missing file")
        elif not re.match(r"https?://[^/]", str(c.get("url", ""))):
            errors.append(f"check {n}: url must start with http:// or https://")
    if not checks and not f.get("manual_evidence"):
        errors.append("needs checks, or manual_evidence that says what was looked at, where and when")
    return errors


def claim_errors(f, sources):
    """Problems with what a finding says, whatever its checks return."""
    errors, warnings = [], []
    for source in f.get("sources") or []:
        if sources is not None and source not in sources and not str(source).startswith("https://"):
            errors.append(f"source {source} is not in this skill's source list")
    for text in strings(f):
        for match in PROMISE.finditer(text):
            if not NEGATED.search(text[:match.start()]):
                errors.append(f"promise: \"{match.group(0)}\"")
    if re.search(r"\d\s*%", str(f.get("impact", ""))) and not f.get("impact_source"):
        errors.append("impact has a percentage but no impact_source")
    claim = f"{f.get('title', '')}. {f.get('evidence', '')}"
    sample = f.get("sample")
    if AI_CLAIM.search(claim) and f.get("confidence") == "confirmed":
        runs = sample.get("runs") if isinstance(sample, dict) else None
        if not isinstance(runs, int) or runs < 3 or not all(sample.get(k) for k in ("platform", "question", "date")):
            errors.append("AI answer claim needs sample: platform, question, date, cited, and at least 3 runs")
    if INDEX_CLAIM.search(claim) and f.get("confidence") == "confirmed" \
            and not ENGINE_DATA.search(str(f.get("manual_evidence", ""))):
        errors.append("index claim needs manual_evidence from URL Inspection, Search Console or Bing")
    if RISKY.search(str(f.get("fix", ""))) and f.get("needs_approval") is not True:
        errors.append("the fix touches indexing, redirects, removal or deployment: set needs_approval to true")
    if any(c.get("kind") in ("text_lacks", "html_lacks") for c in f.get("checks") or []) \
            and not f.get("rendered_checked"):
        warnings.append("raw HTML only: look at the rendered page before saying that Google cannot see it")
    return errors, warnings


def verify(findings, checker, sources):
    seen, results = set(), []
    for f in findings:
        name = str(f.get("id") or "(no id)")
        errors, warnings, lines, verdict = shape_errors(f), [], [], "INVALID"
        if name in seen:
            errors.append("this id is used twice")
        seen.add(name)
        if not errors:
            errors, warnings = claim_errors(f, sources)
            outcomes = []
            for c in f.get("checks") or []:
                label = f"{c['kind']} {c.get('url') or c.get('file')}"
                try:
                    ok, observed = checker.run(c)
                    outcomes.append("yes" if ok else "no")
                    lines.append(f"{'ok ' if ok else 'NO '} {label}: expected {c['expect']}, observed {observed}")
                except (Unverified, LookupError, TypeError, ValueError) as err:
                    outcomes.append("unknown")
                    lines.append(f"??  {label}: {err}")
            verdict = ("NOT REPRODUCED" if "no" in outcomes else "UNVERIFIED" if "unknown" in outcomes
                       else "REPRODUCED" if outcomes else "BY HAND")
            if verdict == "NOT REPRODUCED":
                errors.append("drop this finding, or correct it and run again")
            if verdict == "UNVERIFIED" and f["confidence"] == "confirmed":
                errors.append("could not be tested, so confidence cannot be confirmed")
        results.append({"id": name, "title": f.get("title", ""), "verdict": verdict, "checks": lines,
                        "errors": errors, "warnings": warnings})
    return results


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("report", nargs="?", help="JSON file with a findings list")
    ap.add_argument("--root", type=Path, default=Path("."), help="folder that file checks are relative to")
    ap.add_argument("--delay", type=float, default=1.0, help="seconds between requests (default 1)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--example", action="store_true", help="print an example report and stop")
    args = ap.parse_args()
    if args.example:
        print(json.dumps(EXAMPLE, indent=2))
        return 0
    if not args.report:
        ap.error("give a findings file, or --example")
    try:
        data = json.loads(Path(args.report).read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        ap.error(f"cannot read {args.report}: {err}")
    findings = data.get("findings") if isinstance(data, dict) else data
    if not isinstance(findings, list) or not all(isinstance(f, dict) for f in findings):
        ap.error("the file needs a findings list of objects")

    results = verify(findings, Checker(args.root, args.delay), known_sources())
    failed = sum(bool(r["errors"]) for r in results)
    if args.json:
        print(json.dumps({"ready": not failed, "results": results}, indent=2, ensure_ascii=False))
        return 1 if failed else 0
    for r in results:
        print(f"\n{r['verdict']:15} {r['id']} {r['title']}")
        for line in r["checks"]:
            print(f"  {line}")
        for e in r["errors"]:
            print(f"  FIX  {e}")
        for w in r["warnings"]:
            print(f"  note {w}")
    counts = {}
    for r in results:
        counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1
    print("\nSelf-check: " + (", ".join(f"{n} {v.lower()}" for v, n in counts.items()) or "no findings"))
    print(f"NOT READY: correct {failed} finding(s) and run again" if failed else "READY to report")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

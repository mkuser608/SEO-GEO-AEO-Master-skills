---
name: technical-seo-audit
description: Performs an evidence-based technical SEO audit covering crawling, indexing, robots.txt, sitemaps, canonicals, redirects, status codes, rendering, internal links, faceted navigation and Core Web Vitals. Use when asked to audit a site, explain why pages are not indexed or crawled, check a sitemap or robots.txt, or find technical SEO problems.
license: MIT
compatibility: Needs web access to the audited site. The optional script needs Python 3.9 or later. A browser is needed to check rendering.
metadata:
  version: "1.0.0"
---

# Technical SEO audit

Find what stops important pages from being crawled, rendered, indexed or understood, and prove each finding.

## When to use

- "Audit my site", "why is this page not on Google", "check my robots.txt or sitemap".
- Before and after a migration, redesign or framework upgrade.
- When `seo-monitoring` finds a drop that looks technical.

## Scope

Read-only investigation of public output and, when available, source code and Search Console exports. It does not change anything. Hand approved fixes to `safe-seo-remediation`. For AI crawlers use `ai-search-visibility`, and for page quality use `content-quality-audit`.

## Inputs

- **Required:** the site's address.
- **Helpful:** Search Console and Bing Webmaster Tools exports, server or CDN logs, the repository, and the pages that earn money.
- State which of these you did not have. They limit what you can conclude.

## Procedure

Work in this order, because a failure early on makes later checks meaningless.

1. **Map the site.** Find the preferred host, page templates, robots.txt and sitemaps. Pick 3 to 5 URLs per template, always including the most valuable ones.
2. **Collect raw facts:**
   ```bash
   python3 scripts/seo_probe.py https://example.com/ https://example.com/some-page
   python3 scripts/seo_probe.py --sitemap https://example.com/sitemap.xml --limit 25
   ```
   Without Python, collect the same facts with `curl -sIL` and by viewing the page source.
3. **Eligibility gate.** For each important URL: not blocked, HTTP 200, no `noindex`, has content (`G-01`). Failures here are P0.
4. **Host and URL variants.** Test http and https, www and non-www, trailing slash, letter case and a tracking parameter. Each should reach one canonical URL in one hop.
5. **robots.txt and sitemaps.** Apply [references/checks.md](references/checks.md) sections 2 and 3. Read the live file, because a CDN may add rules to it (`C-03`).
6. **Canonicals and duplicates.** Compare the raw HTML, rendered HTML, headers and sitemap. Look for parameters, filters and near-identical templates.
7. **Error handling.** Request a nonexistent URL on every template. Expect 404 or 410, not 200 with an error message.
8. **Rendering.** Compare raw and rendered HTML with [references/rendering-and-performance.md](references/rendering-and-performance.md).
9. **Internal links.** Compare sitemap URLs with crawled links. A URL in the sitemap with no internal link is an orphan.
10. **Pagination and filters.** Check that deeper items are reachable and that filter URLs do not multiply without limit (`G-22`, `G-40`).
11. **Performance.** Use field data first. Label each number as field or lab.
12. **Confirm with the engines** where access exists: URL Inspection, Page indexing report, Manual actions, Bing Site Explorer.
13. **Write findings.** One finding per root cause, not per URL.

Be polite to the server: about one request per second, a clear user agent, and stop on 429 or repeated 5xx.

## Policy references

`G-01`, `G-12` to `G-24`, `G-35`, `G-36`, `G-38` to `G-40`, `B-01`, `S-01`, `S-02`.

## Output

A summary of at most ten lines, then findings in this form:

```markdown
### TECH-01 Filter pages return 200 with no results (P1)
- **URLs:** /listings?type=x and 412 others (list attached)
- **Observed:** HTTP 200, "0 results", self-canonical, no noindex
- **Evidence:** command and output, or screenshot
- **Guideline:** G-22, empty filter combinations should return 404
- **Impact:** crawl waste and soft 404s. Size not measured, no log access
- **Fix:** …
- **Risk of the fix:** low | medium | high, and why
- **Validate by:** …
- **Confidence:** confirmed | likely | needs access
```

Severity: **P0** blocks access, rendering or indexing of important pages. **P1** is a significant quality or architecture problem. **P2** is a meaningful improvement. **P3** is optional. The repository's `AUDIT_TEMPLATE.md` holds the full report.

## Validation

- Every finding can be reproduced from the evidence given.
- Each P0 and P1 was checked twice, with a different tool or request.
- Checks that passed, and checks that could not run, are listed.
- Nothing is called "not indexed" from a `site:` search alone.

## Common failures

- **A firewall blocked the audit, not Googlebot.** A 403 for a script proves nothing about real crawlers. Confirm in logs or URL Inspection.
- **Judging a JavaScript page from raw HTML.** Check the rendered DOM first.
- **Reporting `noindex` as an error** on login, cart, search or thank-you pages, where it is right.
- **Crawl budget advice for a small site.** See the thresholds in `G-21`.
- **Lab scores presented as user experience.** Lighthouse is a lab tool and cannot measure INP.

## Safety

- Read-only. No form submissions, logins or write requests.
- Do not load-test, and do not probe for security holes. Report an apparent compromise without exploring it.
- Do not change robots.txt, noindex, canonicals, sitemaps or redirects from this skill.
- Do not predict traffic gains.

## References

- [checks.md](references/checks.md): every check, how to run it, and what passes
- [rendering-and-performance.md](references/rendering-and-performance.md): JavaScript SEO and Core Web Vitals
- [sources.md](references/sources.md): the official page behind each source ID used in this skill

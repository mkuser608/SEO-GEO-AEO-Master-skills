# Technical checks

Each check has a method and a pass condition. IDs refer to the source registry.

## 1. Eligibility and status codes

| Check | Method | Pass |
| :- | :- | :- |
| Important URL returns 200 | `curl -s -o /dev/null -w '%{http_code}\n' URL` | 200 without login or cookies (`G-01`) |
| No unintended noindex | Read meta robots and the `X-Robots-Tag` header | Absent on pages meant for search (`G-12`) |
| noindex can be seen | Test the URL against robots.txt | A noindex URL is not blocked (`G-12`) |
| Missing page | Request a random path on each template | 404 or 410, not 200 or a redirect to the homepage (`G-23`) |
| Server errors | Logs, Search Console crawl stats | No repeated 5xx or 429 (`G-23`) |

What codes mean to Google (`G-23`): 301 and 308 are strong signals for the target, 302 and 307 weak ones. 4xx codes other than 429 are treated alike, and the URL drops from the index over time. 429 and 5xx slow crawling. 522 is a CDN code for an origin that did not answer, so treat it as a 5xx.

## 2. robots.txt

| Check | Pass |
| :- | :- |
| Status | 200, or an intended 404. A lasting 5xx can stop crawling (`G-13`, `S-01`) |
| Format | Plain text at the host root, under 500 KiB, not an HTML page |
| Per host | Each subdomain has its own file |
| Rules | Important URLs, CSS, JavaScript and images are allowed |
| Group logic | A bot with its own group ignores the `*` group. Rules meant for all must be repeated there |
| Sitemap line | Absolute URL that returns 200 |
| Live against source | The served file matches the repository. A CDN may prepend rules (`C-03`) |

The longest matching path wins, and allow wins a tie. `Disallow` stops crawling, not indexing. `Noindex` and `Crawl-delay` in robots.txt do nothing for Google.

## 3. Sitemaps

| Check | Pass |
| :- | :- |
| Limits | At most 50,000 URLs and 50 MB uncompressed per file (`G-15`, `S-02`) |
| Format | Valid UTF-8 XML, absolute URLs, W3C dates. A time has a time zone |
| URLs | Canonical, indexable and 200. No redirects, 404s or noindex |
| `lastmod` | Matches real content changes. Identical dates on every URL suggest build time |
| Index files | A sitemap index lists sitemaps, not other index files |
| Coverage | Valuable pages are present, and low-value ones are absent |

Compare three sets: URLs in the sitemap, URLs found by links, and URLs that get impressions. The differences are the findings.

## 4. Canonicals and duplicates

- One canonical per page, absolute, in the raw HTML `head`, pointing to a 200 indexable URL (`G-14`).
- The canonical, internal links, sitemap, hreflang and redirects all agree.
- JavaScript does not change the canonical (`G-16`).
- Paginated pages each have their own canonical (`G-40`).
- Test for duplicates: parameters, letter case, trailing slash, print views, sort orders, session IDs, staging hosts and IP addresses.

## 5. Redirects

- Permanent moves use 301 or 308 in one hop (`G-19`). Bing advises 302 only for changes shorter than two days (`B-01`).
- No loops. Google follows up to 10 hops, but each hop costs time.
- The destination answers the same need. Mass redirects to the homepage may become soft 404s (`G-20`).

## 6. Links and architecture

- Navigation uses `<a href>` (`G-17`).
- Each valuable page has at least one contextual internal link and is reachable within a few clicks.
- No internal links to redirects, 404s or non-canonical URLs.
- Anchor text says what the target is.
- Paid links carry `sponsored`, and user links carry `ugc` (`G-18`).

## 7. Filters, search and pagination

- Decide which filter pages deserve indexing. Prevent crawling of the rest (`G-22`).
- Empty combinations return 404.
- Internal search results are not indexable.
- Calendars, sort orders and endless combinations do not create crawl traps.
- Items past page one have crawlable links. Google does not click "load more" (`G-40`).

## 8. International

Only for sites with several languages or regions: reciprocal hreflang, self-reference, valid codes, fully qualified URLs (`G-39`).

## 9. Environment and security signals

- Staging and preview hosts need authentication. robots.txt alone does not keep them private.
- HTTPS everywhere, with no mixed content.
- Search Console shows no manual action or security issue (`G-33`).

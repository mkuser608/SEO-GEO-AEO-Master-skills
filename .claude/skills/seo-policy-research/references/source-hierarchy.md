# Source hierarchy

When two sources disagree, the higher level wins. Within a level, the newer page wins.

| Level | Source | How to describe it |
| :- | :- | :- |
| 1 | Official policy or requirement (spam policies, technical requirements, crawler documentation) | "Google requires" or "Bing prohibits" |
| 2 | Official guidance, help pages and official blog posts | "Google recommends" |
| 3 | Published standards (RFCs, sitemaps.org, Schema.org) | "The standard says". A platform may implement it differently |
| 4 | Dated statements by named platform staff | "A Google employee said in March 2026" |
| 5 | Drafts, previews and announced features that are not live | "Announced, not in force until …" |
| 6 | Research papers and controlled tests | "One study found", with its method and limits |
| 7 | Industry data, case studies and tool vendors | "Vendor data suggests" |
| 8 | Unsourced posts and AI-generated articles | Not evidence. Use them only to find a better source |

## Settling conflicts

1. Check that both sources discuss the same platform, region and date.
2. Prefer the page that defines the rule over a page that mentions it.
3. If a platform's own pages disagree, report both and prefer the more specific and newer one. For example, Bing's guidelines still describe NOARCHIVE as a grounding control, while its newer FAQ (`B-02`) says that ends on 1 March 2027.
4. If a standard and a platform differ, follow the platform for that platform. RFC 9309 has no `Crawl-delay`. Anthropic supports it and Google does not.

## Labels

- **Mandatory:** ignoring it can block eligibility or lead to a penalty.
- **Recommended:** official advice without a stated consequence.
- **Experimental:** draft, preview, or supported by research alone.
- **Unknown:** no reliable source found.

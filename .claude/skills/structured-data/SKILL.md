---
name: structured-data
description: Audits, writes and validates Schema.org JSON-LD and checks that business entities are described consistently. Use when asked about schema markup, rich results, JSON-LD errors, Organization, LocalBusiness, Product, Review, Breadcrumb, Article or accommodation markup, FAQ schema, or structured data manual actions.
license: MIT
compatibility: Needs web access to check live pages. Google's and Schema.org's validators need a browser. The self-check script needs Python 3.9 or later.
metadata:
  version: "1.1.0"
---

# Structured data and entities

Describe what is really on the page, in the most specific true type, and promise only the results a platform documents.

## When to use

- "Add schema", "why are my stars gone", "is our JSON-LD valid?"
- A structured data manual action or Search Console error.
- Business name, address or identity differs between places.

## Scope

Covers JSON-LD, Microdata and RDFa, Google's rich result rules, and entity consistency. Page content itself belongs to `content-quality-audit`.

## Inputs

- **Required:** sample URLs per template.
- **For writing markup:** the real data source for each value. Do not write a value whose source you cannot name.
- **Helpful:** Search Console enhancement reports, Business Profile, repository.

## Procedure

1. **Extract** all markup from raw and rendered HTML. `seo_probe.py` in `technical-seo-audit` lists the types.
2. **Parse it.** Fix JSON errors first.
3. **Compare every value with the visible page.** Price, rating, count, address, hours, author, date, availability. A mismatch is the most serious finding (`G-27`).
4. **Check the type.** Use the most specific one that is true, and connect items with `@id`.
5. **Check the feature still exists** in Google's [search gallery](https://developers.google.com/search/docs/appearance/structured-data/search-gallery). FAQ rich results ended in May 2026.
6. **Check required and recommended properties** on the feature's own page.
7. **Check reviews.** A business cannot get stars from reviews about itself that it controls, and incentives must be disclosed (`G-29`).
8. **Look for duplicates,** such as a plugin and a template both printing `Organization`.
9. **Check the entity.** Legal name, brand name, address, phone and profile links agree across the site, markup and public profiles.
10. **Write or correct the markup** from [references/patterns.md](references/patterns.md), generated from the same data that renders the page.

## Policy references

`G-27` general guidelines, `G-28` supported features, `G-29` reviews, `G-30` local business, `G-31` vacation rental, `G-42` Business Profile eligibility, `S-05` lodging model, `B-01` Bing's rule that markup must match visible content.

## Output

```markdown
| Template | Type | Valid | Matches page | Google feature | Issue | Action |
```

Then complete corrected JSON-LD for each template, with a note on where every value comes from.

## Self-check

Do this before showing any result. It takes minutes and removes most wrong findings.

1. Write the findings to a file and test them again, following [references/self-check.md](references/self-check.md):
   ```bash
   python3 scripts/verify_findings.py findings.json
   ```
2. Drop what is not reproduced. Lower the confidence of what could not be tested.
3. Try to disprove what is left:

| Before you say | Rule out |
| :- | :- |
| "Markup does not match the page" | The value is visible in another form, such as a formatted price, or appears after rendering |
| "Markup is missing" | A script adds it after loading. Check the rendered page |
| "Google requires this property" | It is recommended, or belongs to another feature. Open the feature's own page |
| "This earns a rich result" | The feature ended, or is limited by site type or country. Check the search gallery today |
| Your own corrected JSON-LD | A value came from an example and not from the page. Trace each one to its source, then parse the block |

4. End with the self-check line, including what you could not check.

## Validation

- [Rich Results Test](https://search.google.com/test/rich-results) for Google features, and [Schema.org validator](https://validator.schema.org/) for syntax and vocabulary.
- Test a live URL after deployment, not just the snippet.
- Compare three random pages per template with their markup by hand. Validators cannot see lies.
- Watch the Search Console report for the feature for two to four weeks.

## Common failures

- **Valid but false.** `InStock` on a sold item passes every validator.
- **`AggregateRating` on the company's own homepage** from its own testimonials.
- **Promising a rich result.** Valid markup does not guarantee one (`G-27`).
- **Markup for a feature that ended.** Leaving accurate FAQ markup is harmless but gives no Google rich result.
- **Vacation rental markup on an ordinary rental site.** It needs Hotel Center access (`G-31`).
- **Adding schema for AI answers.** Google says it is not required and that no AI-specific markup exists (`G-03`).

## Safety

- Never mark up content that visitors cannot see.
- Never invent ratings, reviews, authors, prices, awards or `sameAs` profiles.
- Never claim a business type, licence or address that is not true.
- Escape `<` as `\u003c` when placing data in a script element, so that user content cannot break out.

## References

- [patterns.md](references/patterns.md): JSON-LD for common pages, with rules for each
- [self-check.md](references/self-check.md): how to test findings again before reporting
- [sources.md](references/sources.md): the official page behind each source ID used in this skill

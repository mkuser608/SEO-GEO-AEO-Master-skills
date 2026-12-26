---
name: segment-growth
description: Helps a website become more useful and visible in its own industry or niche, by studying its customers, real competitors and Search Console data, then planning content, proof, local presence and authority worth earning. Use when asked how to grow, beat competitors, rank better in a segment, find content opportunities or topics, or build an SEO growth plan for rentals, local business, ecommerce, SaaS, publishers, jobs or other niches.
license: MIT
compatibility: Works best with a Search Console export and web access. The scripts need Python 3.9 or later.
metadata:
  version: "1.2.0"
---

# Segment growth

Find where a site can honestly become the better answer for its customers, and plan the work that gets it there.

## When to use

- "How do we grow in our niche?", "why do competitors rank above us?", "what should we publish?"
- The technical problems are fixed and the site still does not grow.
- A new site needs to choose where to start.

## Scope

Plans growth: which customers and searches to serve, what to build, which proof to add, and how to measure it. Audits belong to the other skills. If important pages cannot be crawled or indexed, start with `technical-seo-audit`, because nothing here helps a page that search engines cannot use.

## Inputs

- **Required:** the site, what it sells or offers, where, and to whom.
- **Ask the owner once:** What do you know, own or do that competitors do not? Which customers are worth most? What can you really deliver, and where? How many hours a week can someone give this?
- **Strongly recommended:** a Search Console export of 3 months or more, and the brand names to leave out.
- **Helpful:** sales or support questions, call notes, site search terms, reviews, competitors the owner loses to.

Without Search Console data the plan rests on search results and the owner's answers. Say so in the plan.

## Procedure

1. **Name the segment narrowly.** Who, what, where: "PG rooms for women working in Whitefield", not "real estate". Read the matching part of [references/segment-playbooks.md](references/segment-playbooks.md).
2. **Check the gate.** Key pages are crawlable, indexable and honest. If not, stop and hand over.
3. **Find the demand you can prove:**
   ```bash
   python3 scripts/find_opportunities.py Queries.csv --brand "your brand"
   ```
   Add the questions customers really ask. Do not state search volumes that no tool gave you.
4. **Group the searches by the decision behind them.** One need, one page. Rewording a question does not need another page, since Google's systems match meaning and not only words (`G-03`, `G-50`).
5. **Study who wins today** with [references/competitor-gap.md](references/competitor-gap.md). Look at the live results for 10 to 20 important searches, in the customer's language and place. Note the kind of page that wins and what it gives the reader.
6. **Decide where to compete.** Prefer searches where the business can truly serve the need and has something others lack. Leave out those dominated by a kind of site you are not.
7. **Find the advantage.** For each chosen need, name the first-hand fact, data, tool, photo, price or expert that will make the page better. Google expects non-commodity content like this to matter more for its AI features than any other suggestion in its guide (`G-03`). If there is no advantage, do not build the page. Get the advantage first.
8. **Plan the work** in this order: improve pages that already appear, complete what customers need to decide, add missing pages, then promote them. Improve before you add.
9. **Plan authority** from the same assets with `domain-authority`, and local presence from the playbook.
10. **Set the measure.** Pick a baseline, a small group of pages to change first, and a comparable group to leave alone. Follow up with `seo-monitoring`.

## Policy references

`G-02` spam policies, `G-03` AI features and non-commodity content, `G-09` people-first content, `G-10` generative AI content, `G-28` rich results, `G-31` vacation rentals, `G-42` and `G-44` to `G-46` Business Profile, `G-47` reviews, `G-48` and `G-49` ecommerce, `G-50` ranking systems, `G-51` and `G-52` Search Console data, `G-53` jobs, `G-54` Discover, `B-01` Bing, `E-01` and `E-02` research on AI citations.

## Output

1. **Segment in one sentence,** and what was not known.
2. **Where you stand:** non-brand clicks, best groups of searches, and strongest competitors by type.
3. **Opportunities,** at most ten, best first:

```markdown
### GROW-01 Total monthly cost on every room page
- **Customer need:** know the full cost before calling
- **Evidence:** 14 queries with "deposit" or "food included", positions 6 to 15, export of 2026-12-20
- **Best result today:** URL, and what it gives the reader
- **Our advantage:** real prices from our own listings
- **Work:** who does what, hours
- **Basis:** official (`G-03`) | our data | suggestion to test
- **Measure:** non-brand clicks to these 12 pages, compared with 12 unchanged pages
- **Confidence:** likely, and why
```

4. **First 30 days,** sized to the hours available, then the next 60.
5. **Not worth doing,** with reasons. This saves as much time as the plan.

## Self-check

Do this before showing the plan.

1. Test claims about pages again, following [references/self-check.md](references/self-check.md):
   ```bash
   python3 scripts/verify_findings.py findings.json
   ```
2. Give every recommendation one of three labels: **official**, with a source ID, **our data**, with the file and period, or **suggestion to test**. Remove anything that fits none.
3. Try to disprove what is left:

| Before you say | Rule out |
| :- | :- |
| "People search for this" | You guessed. Show the export, the live results or a customer's question |
| "Competitors rank because of this" | You only saw that they have it. Call it a difference, not a cause |
| "This is a content gap" | The business cannot serve the need, or the site already covers it under another name |
| "A better title will fix the clicks" | The results page shows a map, an ad or an AI answer above everything |
| "This works in your industry" | It comes from a blog, or from another kind of business. The study in `E-01` covers B2B software only |
| "We need more pages" | Existing pages could answer it better |

4. End with the self-check line, including what you could not check.

## Validation

- Each opportunity names a customer need, evidence, an advantage and a measure.
- The owner confirmed that every advantage is true.
- No numbers are invented: no search volumes, traffic forecasts or competitor revenue without a source.
- The plan fits the hours available.

## Common failures

- **Copying the leader.** A copy gives nobody a reason to prefer it.
- **A page for every place or keyword.** Without real differences this can be doorway or scaled content abuse (`G-02`).
- **Chasing the biggest search first.** A narrow search that you can serve completely is a better start.
- **Judging too early.** One change is hard to isolate (`G-51`). Compare equal periods and unchanged pages.
- **Counting brand searches as growth.** Separate them.

## Safety

- Never promise rankings, traffic, revenue or AI citations, and give no date for them.
- Never invent prices, reviews, experience, credentials, local facts or data.
- Never suggest rewards for Google reviews, or asking only happy customers (`G-46`).
- For health, money, legal or safety topics, a qualified person must review the content before it is published.
- Do not publish, message anyone or change a business profile. Draft for the owner.

## References

- [segment-playbooks.md](references/segment-playbooks.md): ten segments, with official guidance kept apart from ideas to test
- [competitor-gap.md](references/competitor-gap.md): how to study search results without fooling yourself
- [self-check.md](references/self-check.md): how to test findings again before reporting
- [sources.md](references/sources.md): the official page behind each source ID used in this skill

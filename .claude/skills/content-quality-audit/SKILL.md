---
name: content-quality-audit
description: Evaluates whether pages are useful, original and trustworthy, and finds thin, duplicate, doorway, scaled, outdated or cannibalizing content. Use for content audits, location or programmatic page reviews, pruning or consolidation decisions, E-E-A-T questions, search intent and topical coverage analysis, or after a core update loss.
license: MIT
compatibility: Works best with web access and Search Console data. The self-check script needs Python 3.9 or later.
metadata:
  version: "1.2.0"
---

# Content quality audit

Decide, page by page or template by template, what to keep, improve, merge or retire, and show why.

## When to use

- "Audit our content", "should we delete these pages", "are our city pages doorway pages?"
- Several pages compete for the same query.
- Traffic fell and technical causes are ruled out.

## Scope

Covers usefulness, originality, accuracy, trust, intent and overlap. It recommends actions and does not carry them out. Removal, redirects and noindex go through `safe-seo-remediation`. To plan what to build next, use `segment-growth`.

## Inputs

- **Required:** the site or a list of URLs, and who the pages are for.
- **Needed before any removal advice:** clicks, impressions and queries for at least 12 months, backlinks, and internal links.
- **Helpful:** who writes the content, how it is made, and which facts come from the business itself.

## Procedure

1. **Group pages by template and purpose.** Sample at least five per group: best, worst and average performers. Review small groups in full.
2. **Name the reader's task** for each group in one sentence. Look at the current results for its main query to see which kind of page serves that task.
3. **Read each sampled page as that reader.** Can they finish the task? What would they still have to look up?
4. **Test for added value.** List the facts on the page that come from first-hand knowledge or original work. If the list is empty, the page is a commodity.
5. **Measure sameness.** Compare main content between pages from one template, leaving out navigation. Note what changes besides the place or keyword.
6. **Check accuracy and trust:** prices, availability, dates, contact details, named authors where readers expect them, sources for claims, and honest reviews.
7. **Check overlap.** Find queries where two or more URLs trade places. Overlap is a problem only when the pages serve the same intent.
8. **Test against the spam policies** (`G-02`, `B-01`) with [references/quality-signals.md](references/quality-signals.md). For city, area or listing pages, use [references/location-pages.md](references/location-pages.md).
9. **Classify every page or group** with exactly one action.
10. **Find gaps.** List questions real customers ask that no page answers, and who could answer them.

## Actions

| Action | Use when |
| :- | :- |
| KEEP | Useful and healthy |
| IMPROVE | Serves a real need but lacks facts, clarity or accuracy |
| CONSOLIDATE | Two or more pages serve one intent |
| REMOVE FROM INDEX | Useful to visitors but not as a search result |
| REDIRECT | Replaced by a closely relevant page |
| REMOVE | No purpose, no replacement, and data shows no value |
| INVESTIGATE | Evidence is missing |

Without performance and link data, REMOVE and REDIRECT are not available. Use INVESTIGATE.

## Policy references

`G-02` spam policies, `G-03` non-commodity content, `G-09` people-first content, `G-10` generative AI content, `G-06` facts and dates, `B-01` Bing guidelines.

## Output

```markdown
| URL or group | Reader's task | Action | Evidence | Clicks 12 mo | Links | What to change | Risk |
```

Then the three to five changes that matter most, content gaps, and what could not be judged.

## Self-check

Do this before showing any result. It takes minutes and removes most wrong page decisions.

1. Write the page decisions to a file and test them again, following [references/self-check.md](references/self-check.md):
   ```bash
   python3 scripts/verify_findings.py findings.json
   ```
2. Drop what is not reproduced. Lower the confidence of what could not be tested.
3. Try to disprove what is left:

| Before you say | Rule out |
| :- | :- |
| "Thin page" | It is short because the task is small, and it finishes the task |
| "Duplicate content" | You compared menus and footers. Compare the main text only, and quote what matches |
| "Doorway page" | It leads to real local stock, prices or staff. Check the definition in `G-02` feature by feature |
| "Cannibalization" | The two URLs serve different intents, or trade places only on a few impressions |
| "No value, remove it" | You have no 12 months of clicks and links. The answer is INVESTIGATE |
| "Written by AI" | You cannot know, and it is not the test. Judge the value |

4. End with the self-check line, including what you could not check.

## Validation

- A second reader could reach the same action from the evidence shown.
- Every "duplicate" claim quotes or measures the overlap.
- Every policy claim names the policy and the page feature that meets its definition.
- No action rests on word count, a tool's score or an AI-detector result alone.

## Common failures

- **Mistaking short for thin.** A two-line answer can finish the task. Google has no preferred word count (`G-09`).
- **Condemning a template.** Templates are fine when the data differs in ways that matter.
- **Pruning to lift authority.** Deleting pages does not raise quality by itself, and it can lose traffic and links.
- **Judging by who wrote it.** AI assistance is not a violation. Many pages without added value are (`G-10`).
- **Calling normal overlap cannibalization.** Check intent first.

## Safety

- Never recommend deleting a whole directory because it uses a template.
- Never invent experience, reviews, authors, statistics or credentials to improve a page.
- Never copy or lightly rewrite a competitor's page.
- Never change a published date without a substantial change to the content.
- For health, money, safety or legal topics, ask for review by a qualified person.

## References

- [quality-signals.md](references/quality-signals.md): questions and policy tests
- [location-pages.md](references/location-pages.md): city, area and listing pages
- [self-check.md](references/self-check.md): how to test findings again before reporting
- [sources.md](references/sources.md): the official page behind each source ID used in this skill

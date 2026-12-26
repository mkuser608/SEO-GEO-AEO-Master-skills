---
name: seo-monitoring
description: Monitors search and AI visibility after changes, detects regressions and diagnoses traffic drops using baselines, Search Console, Bing Webmaster Tools, analytics and logs. Use when asked why traffic fell, to set up SEO monitoring, to compare before and after a release, to track ChatGPT, Copilot or AI Overviews referrals, or to report SEO results.
license: MIT
compatibility: Needs exports or access to Search Console, Bing Webmaster Tools, analytics or logs. The self-check script needs Python 3.9 or later.
metadata:
  version: "1.2.0"
---

# SEO monitoring

Notice real problems early, ignore noise, and explain changes with evidence.

## When to use

- "Our traffic dropped", "did that release help?", "set up SEO monitoring".
- After any change made with `safe-seo-remediation`.
- For a weekly or monthly report.

## Scope

Baselines, checks, comparison, diagnosis and reports. Fixes go to other skills, and growth plans to `segment-growth`. This skill describes checks to run. Scheduling them needs a tool the person already has, such as CI or a monitoring service.

## Inputs

- **Required:** at least one of Search Console, Bing Webmaster Tools, analytics or server logs.
- **Needed for before and after:** a baseline from before the change, and the date it went live.
- **Helpful:** change log, business calendar, list of the 20 to 100 URLs that matter most.

If nobody has data, start the baseline today and say that past changes cannot be judged.

## Procedure

### A. Set up

1. Choose the key URLs: top earners, and two or three per template.
2. Save the baseline with `MONITORING_TEMPLATE.md` or the fields in [references/metrics.md](references/metrics.md).
3. Set checks by speed of harm: availability and accidental noindex daily, index and crawl reports weekly, trends monthly.
4. Agree who receives an alert and what they do.

### B. Regular check

1. Test the key URLs for status, canonical, robots, title and main text. `seo_probe.py --json` in `technical-seo-audit` gives comparable output.
2. Compare with the last run and list differences.
3. Check robots.txt, sitemaps and AI crawler access for changes nobody planned.
4. Review the trend reports. Compare like with like: same weekdays, same season, complete days only.

### C. Diagnose a drop

Follow the order, and stop when the evidence is clear.

1. **Is it real?** Rule out tracking changes, consent banners, incomplete days and Search Console data anomalies.
2. **How big, since when?** Use 16 months to see seasonality.
3. **Where?** Split by engine, search type, country, device, template, page, and brand against non-brand queries.
4. **Impressions or clicks?** Fewer clicks at steady impressions suggests a changed results page or AI answers. Fewer impressions suggests indexing, ranking or demand.
5. **Technical?** Status codes, noindex, robots.txt, canonicals, CDN rules, releases near the date.
6. **Manual action or security issue?** Read both reports.
7. **Known update?** Check Google's [ranking updates](https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history). Overlap in time is not proof.
8. **Demand?** Compare with Google Trends and competitors.
9. **Name the cause with a confidence level,** and what would confirm it.

## Policy references

`G-34` traffic drops, `G-07` generative AI report, `G-08` identifying traffic, `B-06` and `B-07` Bing AI Performance, `O-02` ChatGPT referrals, `G-33` manual actions, `C-02` Cloudflare change of September 2026.

## Output

```markdown
**Status:** Healthy | Watch | Act now
**Period:** compared with …
**What changed:** three lines at most, with numbers
**Why:** cause, confidence, evidence
**Action:** who does what, by when
**Not known:** missing data
```

Attach the table of key URLs, and note releases and updates on the chart.

## Self-check

Do this before showing any result. It takes minutes and removes most wrong conclusions.

1. Write the conclusions to a file and test them again, following [references/self-check.md](references/self-check.md):
   ```bash
   python3 scripts/verify_findings.py findings.json
   ```
2. Drop what is not reproduced. Lower the confidence of what could not be tested.
3. Try to disprove what is left:

| Before you say | Rule out |
| :- | :- |
| "Traffic fell" | The last days are incomplete, a holiday moved, or tracking changed |
| "A page or template lost clicks" | The total is so small that a few clicks explain it. Give absolute numbers |
| "The update caused it" | It only overlaps in time. Look at which pages and queries moved |
| "Our release helped" | Similar pages that did not change moved as well |
| "AI answers took the clicks" | Impressions fell too, which points to ranking, indexing or demand |

4. End with the self-check line, including what you could not check.

## Validation

- Comparison periods have equal length and the same weekdays.
- Percentages come with absolute numbers. "Down 50%" from 4 clicks is noise.
- Clicks from Search Console and sessions from analytics are not mixed in one trend.
- A result is linked to a change only if the timing, pages and direction all fit.

## Common failures

- **Reading the last two or three days as a drop.** That data is still arriving.
- **Average position as the headline.** New low-ranking queries make it worse while clicks grow.
- **Claiming AI traffic is fully measurable.** Many visits arrive without a referrer.
- **Reporting citation share as rank.** Bing calls it observational (`B-07`).
- **Reacting to a core update with quick edits.** Diagnose first.

## Safety

- Read-only access is enough. Do not ask for owner rights.
- Leave personal data out of exports, logs and shared reports.
- Do not scrape search results for rank checks. Google's policies list automated queries as machine-generated traffic (`G-02`).
- Do not roll back a release on your own. Recommend it with evidence.

## References

- [metrics.md](references/metrics.md): what to record, where it lives, alert levels and AI referrals
- [self-check.md](references/self-check.md): how to test findings again before reporting
- [sources.md](references/sources.md): the official page behind each source ID used in this skill

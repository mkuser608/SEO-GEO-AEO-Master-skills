---
name: safe-seo-remediation
description: Turns SEO audit findings into prioritized, reversible changes with a baseline, approval gates, redirect maps, rollback plans and before-and-after checks. Use when fixing SEO issues, planning URL changes, migrations, redirects, noindex or robots.txt changes, pruning or merging pages, or when asked to implement audit recommendations.
license: MIT
compatibility: Making code changes needs repository access and git. Validation needs web access to a preview or production host. The self-check script needs Python 3.9 or later.
metadata:
  version: "1.2.0"
---

# Safe SEO remediation

Make the fewest changes that solve the proven problems, without losing what already works.

## When to use

- Findings from any audit skill need to be fixed.
- URLs will change, merge or disappear.
- Someone wants to edit robots.txt, noindex, canonicals or sitemaps.

## Scope

Planning, implementing on a branch, validating and recording. It does not find new problems, and it does not deploy.

## Inputs

- **Required:** findings with evidence. If a finding has none, send it back to the audit skill.
- **Required for URL removal or change:** 12 months of clicks and impressions, backlinks, and internal links for those URLs.
- **For code changes:** repository, build and test commands, and how to roll back a deployment.

## Procedure

1. **Check that the finding is still true.** Reproduce it today.
2. **Prioritize** by business value, severity, confidence and risk of the fix. P0 first. Leave out changes that only look impressive.
3. **Record the baseline** for affected URLs: status, title, canonical, robots, structured data, clicks, impressions, index status. Save it as a file with a date.
4. **Find the root cause** and the single place to fix it.
5. **Write the plan** with the repository's `REMEDIATION_TEMPLATE.md`, or the fields under Output.
6. **Pass the approval gate** below.
7. **Implement on a branch.** One cause per commit. Do not touch unrelated code.
8. **Test** with the project's own checks, then compare output for affected URLs and for at least five unaffected ones per template.
9. **Hand over for deployment** with the rollback steps.
10. **Validate in production** the same day. Then watch with `seo-monitoring`.
11. **Log the change:** date, URLs, reason, approver, result. Later drops are impossible to explain without this.

## Approval gate

| May go ahead on a branch | Needs the owner's explicit yes |
| :- | :- |
| Titles, descriptions and headings on a few pages | Any production deployment |
| Correcting structured data to match the page | robots.txt, site-wide noindex or canonical logic |
| Internal links, alt text | Removing, merging or redirecting pages |
| Fixing a broken sitemap entry | URL structure or domain changes |
| Performance fixes without visual change | Disavow files, CDN or firewall rules |
| Adding tests | Removal tools in Search Console or Bing |

The request "fix the SEO" is not approval for the right-hand column. Ask with the exact URLs, the expected effect and the rollback.

## Policy references

`G-12` robots meta, `G-13` robots.txt, `G-14` canonicals, `G-19` redirects, `G-20` site moves, `G-23` status codes, `G-32` disavow, `B-01` Bing redirects and removals, `B-08` IndexNow.

## Output

For each change:

```markdown
### FIX-03 Return 404 for empty filter pages
- **Finding:** TECH-01 (P1)
- **Root cause:** file and line, or setting
- **Change:** what will be different
- **Affected:** 413 URLs, list attached. Clicks in 12 months: 37
- **Depends on:** nothing
- **Risk:** low, because …
- **Rollback:** revert commit abc123 and purge the cache for /listings
- **Validation:** commands and expected results
- **Approval:** name and date, or "not needed"
```

Then a before and after table, and the change log entry.

## Self-check

Do this before showing any result. It takes minutes and removes most wrong changes.

1. Write the changes to a file and test them again, following [references/self-check.md](references/self-check.md):
   ```bash
   python3 scripts/verify_findings.py findings.json
   ```
2. Drop what is not reproduced. Lower the confidence of what could not be tested.
3. Try to disprove what is left:

| Before you say | Rule out |
| :- | :- |
| "The finding is still true" | It was fixed, or came from a cached response. Reproduce it today |
| "This change is safe" | You compared only the URLs you changed. Compare unaffected templates as well |
| "The redirect works" | It adds a hop to an older redirect, or drops the query string |
| "The page has no value" | Check clicks, links and conversions, not only one of them |
| "It is approved" | The approval covered something else. Match it to these exact URLs |
| "We can roll it back" | Caches, search indexes and browsers remember a permanent redirect |

4. End with the self-check line, including what you could not check.

## Validation

- Each finding's original evidence no longer reproduces.
- Unaffected templates are unchanged.
- Redirects reach the final URL in one hop with 301 or 308.
- Changed URLs agree across canonical, sitemap and internal links.
- The rollback was tested, or its steps were read through with the person who would run it.

## Common failures

- **Blocking in robots.txt and adding noindex together.** The crawler can never see the noindex (`G-12`).
- **Removing pages from the sitemap to deindex them.** That does not deindex.
- **Changing many things in one release.** Nobody can tell what worked.
- **Redirecting everything to the homepage** (`G-20`).
- **Shipping staging robots.txt or noindex to production.** Check both right after each deployment.
- **Removing redirects after a few weeks.** Google advises at least one year.

## Safety

- Never delete, redirect or deindex a page before checking its clicks, links and purpose.
- Never treat a whole directory as one decision without sampling it.
- Never deploy to production, change DNS, or submit removals without explicit approval.
- Stop and report if the repository has uncommitted work that is not yours, or if tests already fail.

## References

- [redirects-and-rollback.md](references/redirects-and-rollback.md): choosing the right action, redirect maps, migrations and rollback
- [self-check.md](references/self-check.md): how to test findings again before reporting
- [sources.md](references/sources.md): the official page behind each source ID used in this skill

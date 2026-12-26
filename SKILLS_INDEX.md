# Skills index

## Start from the problem

| You want to | Use | Then |
| :- | :- | :- |
| Check whether SEO advice is true or current | [seo-policy-research](.claude/skills/seo-policy-research/SKILL.md) | |
| Audit a whole site | [technical-seo-audit](.claude/skills/technical-seo-audit/SKILL.md) | content, structured data, AI search |
| Find out why a page is not indexed | [technical-seo-audit](.claude/skills/technical-seo-audit/SKILL.md) | content-quality-audit |
| Appear in ChatGPT, Copilot, Claude, Perplexity or AI Overviews | [ai-search-visibility](.claude/skills/ai-search-visibility/SKILL.md) | content-quality-audit |
| Decide which AI bots to allow | [ai-search-visibility](.claude/skills/ai-search-visibility/SKILL.md) | safe-seo-remediation |
| Review thin, duplicate or location pages | [content-quality-audit](.claude/skills/content-quality-audit/SKILL.md) | safe-seo-remediation |
| Add or repair schema markup | [structured-data](.claude/skills/structured-data/SKILL.md) | |
| Fix SEO in Next.js code | [nextjs-seo-engineering](.claude/skills/nextjs-seo-engineering/SKILL.md) | safe-seo-remediation |
| Review backlinks, or decide on a disavow file | [domain-authority](.claude/skills/domain-authority/SKILL.md) | |
| Grow in your industry, find topics or beat competitors | [segment-growth](.claude/skills/segment-growth/SKILL.md) | content-quality-audit, domain-authority |
| Change URLs, redirects, noindex or robots.txt | [safe-seo-remediation](.claude/skills/safe-seo-remediation/SKILL.md) | seo-monitoring |
| Explain a traffic drop | [seo-monitoring](.claude/skills/seo-monitoring/SKILL.md) | technical-seo-audit |

## What each skill needs and gives

| Skill | Needs at least | Changes your site? | Scripts |
| :- | :- | :- | :- |
| seo-policy-research | A question | No | `check_sources.py` |
| technical-seo-audit | A URL | No | `seo_probe.py` |
| ai-search-visibility | A URL and your training choice | No | `check_ai_crawlers.py` |
| content-quality-audit | URLs. Traffic data before any removal advice | No | |
| structured-data | URLs | Writes markup for you to add | |
| nextjs-seo-engineering | The repository | On a branch | |
| domain-authority | A link export | No | |
| segment-growth | What you offer, where and to whom. Better with a Search Console export | No | `find_opportunities.py` |
| safe-seo-remediation | Findings with evidence | On a branch, after approval where needed | |
| seo-monitoring | Search Console, Bing, analytics or logs | No | |

Every skill also has `verify_findings.py`, which tests findings again before they are reported.

## A full audit in order

1. `seo-policy-research`: check for policy changes since the registry date
2. `technical-seo-audit`
3. `ai-search-visibility`
4. `content-quality-audit`
5. `structured-data`
6. `nextjs-seo-engineering`, if the site uses Next.js
7. `domain-authority`, if link data exists
8. Combine the findings in [AUDIT_TEMPLATE.md](AUDIT_TEMPLATE.md), and run the self-check on all of them
9. `safe-seo-remediation`, with [REMEDIATION_TEMPLATE.md](REMEDIATION_TEMPLATE.md)
10. `segment-growth`, once the urgent faults are fixed
11. `seo-monitoring`, with [MONITORING_TEMPLATE.md](MONITORING_TEMPLATE.md)

One prompt for all of it:

```text
Do a full SEO and AI search audit of https://example.com. Follow the order in SKILLS_INDEX.md,
stay read-only, save the report as AUDIT.md, and list anything you could not check.
```

## Calling a skill by name

Claude Code: `/technical-seo-audit https://example.com`, or `/seo-geo-aeo:technical-seo-audit` when installed as a plugin. Codex: type `$` and choose the skill.

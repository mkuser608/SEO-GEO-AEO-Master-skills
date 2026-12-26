# Changelog

Dates are when this repository changed. Policy dates are in [SOURCE_REGISTRY.md](SOURCE_REGISTRY.md).

## 1.2.0, 2026-12-26

- New skill `segment-growth`: customers, competitors, advantages and a growth plan for one industry
- Playbooks for ten segments, with official guidance kept apart from ideas to test
- `find_opportunities.py` reads a Search Console export and compares a site only with itself
- 11 new sources, on local ranking, Business Profile rules, reviews, ecommerce, ranking systems, Search Console data, jobs and Discover

## 1.1.0, 2026-12-26

- Every skill has a Self-check section with the usual mistakes to rule out
- `verify_findings.py` tests findings again and rejects unsupported claims before they are reported
- `tests/` runs the scripts against a local site with planted faults and false alarms
- [VALIDATION.md](VALIDATION.md) explains how to test the skills
- Fixed: `seo_probe.py` reported a correct homepage canonical as wrong when it had no trailing slash
- Fixed: `seo_probe.py` missed `none`, which means `noindex, nofollow`
- `seo_probe.py` also reports descriptions shared by several pages

## 1.0.0, 2026-12-26

First release.

- Nine skills in the Agent Skills format, each with its own source list
- 78 sources across Google, Bing, OpenAI, Anthropic, Perplexity, Apple, Amazon, Meta, Mistral, Brave, DuckDuckGo, Yahoo, Cloudflare, Next.js and web standards
- `seo_probe.py`, `check_ai_crawlers.py` and `check_sources.py`, which need only Python
- Templates for audits, remediation and monitoring
- Claude Code plugin and marketplace files
- Automatic validation of format, links and registry

### Policy changes to recheck

| When | What |
| :- | :- |
| 2027-02-01 | Bing starts honoring AI Training and AI Grounding preferences |
| 2027-03-01 | NoArchive and NoCache stop counting for training and grounding at Bing |
| Early 2027 | Google plans support for the shared AI training signal |
| 2027-05-20 | The training signal draft expires unless it is renewed |
| 2027-09-30 | Bing's temporary grounding preferences expire |

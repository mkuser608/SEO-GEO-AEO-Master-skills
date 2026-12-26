# Changelog

Dates are when this repository changed. Policy dates are in [SOURCE_REGISTRY.md](SOURCE_REGISTRY.md).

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

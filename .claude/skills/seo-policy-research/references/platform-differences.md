# Platform differences

Checked on 2026-12-26. IDs refer to [source-library.md](source-library.md).

| Topic | Google | Bing and Copilot | ChatGPT | Claude | Perplexity |
| :- | :- | :- | :- | :- | :- |
| Token for search visibility | `Googlebot` | `Bingbot` | `OAI-SearchBot` | `Claude-SearchBot` | `PerplexityBot` |
| Token for training | `Google-Extended` (does not crawl) | None. Uses AI Training preferences (`B-02`) | `GPTBot` | `ClaudeBot` | States that it does not crawl for training |
| Fetches for a user's request | Several, including `Google-Agent`. Generally ignore robots.txt | Not documented on the pages read | `ChatGPT-User`. robots.txt may not apply | `Claude-User`. Honors robots.txt | `Perplexity-User`. Generally ignores robots.txt |
| Stay in search, leave AI answers | Search generative AI control in Search Console, or snippet rules | `ai-grounding` preference per page, from 2027-02-01 | Not offered separately | Not offered separately | Not offered separately |
| `noarchive`, `nocache` | Ignored | Limit Copilot and training until 2027-03-01 | Not documented | Not documented | Not documented |
| `Crawl-delay` | Ignored | Crawl control tool in Webmaster Tools | Not documented | Supported | Not documented |
| Sitemap `priority`, `changefreq` | Ignored | Guidelines mention only `lastmod` | Not documented | Not documented | Not documented |
| IndexNow | Google is not listed in the pages read | Supported and encouraged | Not documented | Not documented | Not documented |
| Owner reporting on AI answers | Generative AI performance report | AI Performance report | None found | None found | None found |
| Published ranking guidance | Yes | Yes | None found | None found | None found |

## Smaller engines

- **Brave Search** has no distinct user agent and skips pages Googlebot cannot crawl (`X-01`).
- **DuckDuckGo** publishes two bots, `DuckDuckBot` for results and `DuckAssistBot` for AI answers (`X-02`, `X-03`).
- **Yahoo** takes site submissions through Bing Webmaster Tools (`X-04`).
- **Apple** falls back to Googlebot's rules when robots.txt names no Applebot group (`X-05`).
- **Amazon:** if robots.txt names other search bots but not `Amzn-SearchBot`, it follows the rules for those bots (`X-06`).

"Not documented" means the official pages listed in the registry do not cover it. It is not proof that the platform ignores the topic.

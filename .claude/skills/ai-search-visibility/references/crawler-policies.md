# Crawler policies

Checked on 2026-12-26. Follow the links before changing a live robots.txt.

## Search and answers

| Token | Platform | Effect of blocking | Documentation |
| :- | :- | :- | :- |
| `Googlebot` | Google Search, AI Overviews, AI Mode | Google cannot crawl the page. Brave also skips it | [Google](https://developers.google.com/crawling/docs/crawlers-fetchers/overview-google-crawlers) |
| `Bingbot` | Bing, Copilot | Bing cannot crawl the page | [Bing](https://www.bing.com/webmasters/help/which-crawlers-does-bing-use-8c184ec0) |
| `OAI-SearchBot` | ChatGPT search | Not shown in search answers. May still appear as a navigational link | [OpenAI](https://developers.openai.com/api/docs/bots) |
| `Claude-SearchBot` | Claude | May reduce visibility in Claude's results | [Anthropic](https://support.claude.com/en/articles/8896518) |
| `PerplexityBot` | Perplexity | Not surfaced in results | [Perplexity](https://docs.perplexity.ai/docs/resources/perplexity-crawlers) |
| `Applebot` | Siri, Spotlight, Safari | Not available there | [Apple](https://support.apple.com/en-us/119829) |
| `DuckAssistBot` | DuckDuckGo AI answers | Leaves AI answers. Normal results are unchanged | [DuckDuckGo](https://duckduckgo.com/duckduckgo-help-pages/results/duckassistbot) |
| `Amzn-SearchBot` | Alexa and Amazon search | Not eligible there | [Amazon](https://developer.amazon.com/amazonbot) |
| `Meta-WebIndexer` | Meta AI | Less likely to be cited | [Meta](https://developers.facebook.com/documentation/sharing/webmasters/web-crawlers) |
| `MistralAI-Index` | Mistral | Not documented | [Mistral](https://docs.mistral.ai/robots) |

## User requests

`ChatGPT-User` (robots.txt may not apply), `Claude-User` (honors robots.txt), `Perplexity-User` (generally ignores it), `MistralAI-User` (follows it), `Google-Agent` (generally ignores it), `Meta-ExternalFetcher` (may bypass it). Blocking these stops an assistant from opening a page that its user asked about.

## Training

| Token | Operator | Note |
| :- | :- | :- |
| `GPTBot` | OpenAI | Independent of `OAI-SearchBot` |
| `ClaudeBot` | Anthropic | Independent of `Claude-SearchBot` |
| `Google-Extended` | Google | A control token, not a crawler. Covers training and grounding of products such as the Gemini app, not Google Search |
| `Applebot-Extended` | Apple | A control token, not a crawler |
| `Meta-ExternalAgent` | Meta | Training and product indexing |
| `Amazonbot` | Amazon | Product improvement, and may be used for training |
| `MistralAI-Training` | Mistral | |

### The shared training signal

An individual Internet-Draft defines one robots.txt group for all participants (`S-03`):

```text
User-agent: __usage_ai-training
Disallow: /
```

Status on 2026-12-26: Bing honors it from 1 February 2027. Google plans support in early 2027. OpenAI says "in the coming months". Anthropic is rolling it out. It states a preference and does not control crawling. `User-agent: *` does not trigger it. Keep the named tokens too until support is live.

## Ready-made policies

Merge these into the existing file and keep its other rules. Remember that a bot with its own group ignores the `*` group, so repeat private paths there.

**A. Search yes, training yes.** Add nothing. Just confirm that nothing blocks the search tokens.

**B. Search yes, training no**

```text
User-agent: *
Disallow: /account/

User-agent: GPTBot
User-agent: ClaudeBot
User-agent: Google-Extended
User-agent: Applebot-Extended
User-agent: Meta-ExternalAgent
User-agent: Amazonbot
User-agent: MistralAI-Training
User-agent: __usage_ai-training
Disallow: /

Sitemap: https://example.com/sitemap.xml
```

For Microsoft training, use the shared signal above, or `<meta name="Bingbot" content="ai-training:disallow">`, from 1 February 2027 (`B-02`). Until then Bing documents `noarchive`, which also removes the page from Copilot.

**C. Classic search yes, AI answers no.** This cannot be done in robots.txt alone.

- Google: Search Console, Settings, Search generative AI, exclude (`G-05`).
- Bing: `<meta name="Bingbot" content="ai-grounding:disallow">` on each page, honored from 1 February 2027. `ai-grounding:disallowextended` allows Microsoft's own products only (`B-02`).
- Others: block their search tokens.

Tell the owner that this gives up visibility and clicks from those features.

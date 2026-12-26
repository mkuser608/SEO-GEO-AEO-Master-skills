# CDN and firewall checks

robots.txt states a wish. The CDN and firewall decide what happens.

## Find out what crawlers receive

1. **Logs first.** Filter by user agent token. Look at status codes, challenge pages and response sizes over 30 days.
2. **Verify the client.** User agents are easy to fake. Compare IPs with the operator's published list, or use reverse then forward DNS for Googlebot (`G-26`) and Applebot (`X-05`).
3. **Probe as a hint.** `check_ai_crawlers.py --probe` shows how the edge treats a user agent coming from your address. A block may be correct, because the IP does not match.
4. **Look for quiet failures:** 200 with a challenge page, much less text than a browser gets, a different canonical, country blocks, or rate limits that return 429.

## Published IP lists

| Operator | Location |
| :- | :- |
| Google | `developers.google.com/static/crawling/ipranges/` (`common-crawlers.json`, `user-triggered-agents.json` and others) |
| OpenAI | `openai.com/searchbot.json`, `gptbot.json`, `chatgpt-user.json`, `adsbot.json` |
| Anthropic | `claude.com/crawling/bots.json` |
| Perplexity | `perplexity.com/perplexitybot.json`, `perplexity-user.json` |
| DuckDuckGo | `duckduckgo.com/duckduckbot.json`, `duckassistbot.json` |
| Mistral | `mistral.ai/mistralai-index-ips.json`, `mistralai-user-ips.json` |
| Bing | Verify Bingbot tool in Bing Webmaster Tools |

Refresh these lists automatically. An allow rule should match both user agent and IP. Matching the user agent alone lets anyone through by copying it.

## Cloudflare

Cloudflare manages AI traffic in three groups: Search, Agent and Training (`C-01`).

| Training setting | Result |
| :- | :- |
| Allow | No restriction |
| **Disallow** | States a no-training preference. Crawlers used for both search and training, such as Googlebot, Bingbot and Applebot, stay allowed for search |
| Block on pages with ads | Blocks on those pages only |
| **Block** | Stops those shared crawlers as well, **including for search** (`C-02`) |

Checks:

- To refuse training and stay in search, choose **Disallow**.
- Older "Block AI bots" settings were migrated automatically in September 2026. Confirm the three values.
- With managed robots.txt on, Cloudflare prepends its own rules (`C-03`). Read the live file.
- Search and Agent settings do not replace custom WAF rules. Check those, Bot Fight Mode and rate limits too.

Documentation: [Block AI bots](https://developers.cloudflare.com/bots/additional-configurations/block-ai-bots/), [the September 2026 change](https://blog.cloudflare.com/accountable-mixed-use-ai-crawlers/), [managed robots.txt](https://developers.cloudflare.com/bots/additional-configurations/managed-robots-txt/).

## Other providers

Look for the same four things: bot management categories, managed rules, rate limits and country rules. Perplexity documents allow rules for AWS WAF and Cloudflare (`P-01`).

## Before changing a rule

Record the current setting, change one rule, watch logs for the verified crawler and for abuse, and know how to undo it. The site's owner approves firewall changes.

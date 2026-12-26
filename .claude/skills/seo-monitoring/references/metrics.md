# Metrics and alerts

## Where each number lives

| Question | Source | Limits |
| :- | :- | :- |
| Clicks, impressions, queries, pages | Search Console Performance | Low-volume queries are hidden. Tables stop at 1,000 rows. Latest days are preliminary |
| Google AI Overviews and AI Mode | Generative AI performance report | May be absent with few impressions. Excludes the Gemini app |
| Index status | Page indexing report, URL Inspection | Reports lag behind live state |
| Crawling | Crawl stats, server or CDN logs | Verify bots before counting them |
| Bing and Copilot | Bing Webmaster Tools: Search Performance, AI Performance | Citations are not clicks. Grounding queries are a sample |
| User experience | Search Console Core Web Vitals, Chrome UX Report | Field data needs enough visits |
| Business result | Analytics, CRM | Depends on consent and tagging |

## AI referrals

| Platform | How to recognize a visit | Source |
| :- | :- | :- |
| ChatGPT | `utm_source=chatgpt.com` in the landing URL | `O-02` |
| Google AI features, UK users only | `googsrc=ai-uk` in the landing URL | `G-08` |
| Google AI features, elsewhere | Not separable in analytics. Use the Search Console report | `G-07` |
| Copilot, Perplexity, Claude, Gemini | Referrer host, when one is sent. Check your own logs for the hosts you receive | no official guarantee |

Group these in one analytics channel. Report it as "at least", because some visits arrive without a referrer. Make sure redirects keep query strings.

## Suggested alert levels

These are starting points and not official thresholds. Adjust them to the site's normal variation.

| Check | How often | Watch | Act now |
| :- | :- | :- | :- |
| Key URLs return 200 | Daily | 1 fails twice | Several fail, or a whole template |
| noindex or canonical on key URLs | Daily and after each release | Any unplanned change | Any key template noindexed |
| robots.txt content | Daily | Any change | Search bots blocked |
| Sitemap | Weekly | URL count moves 10% | Error, or count falls 50% |
| 5xx and 429 to verified bots | Weekly | Above normal | Over 5% of requests |
| Indexed pages | Weekly | 10% fall | 25% fall |
| Clicks, same weekdays | Weekly | 20% fall for 2 weeks | 40% fall in 1 week |
| AI citations and referrals | Monthly | Trend changes | Drop with an access change |

For sites with few clicks, use longer periods instead of percentages.

## Baseline fields

`date, url, template, status, final_url, title, canonical, robots, text_chars, clicks_28d, impressions_28d, bing_clicks_28d, google_ai_impressions_28d, bing_citations_30d, lcp_p75, inp_p75, cls_p75, notes`

## Before and after

Compare the 28 days before a change with the 28 days starting two weeks after it. Show the same comparison for similar pages that did not change. If those moved too, the change is probably not the cause. Without a comparison group, call the result "consistent with", not "caused by".

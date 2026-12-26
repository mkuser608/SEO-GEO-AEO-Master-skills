---
name: ai-search-visibility
description: Audits and improves how AI search engines reach, read and cite a website, including ChatGPT, Google AI Overviews and AI Mode, Copilot, Claude and Perplexity. Use for GEO, AEO or AI visibility requests, checking AI crawlers such as GPTBot or OAI-SearchBot in robots.txt or a CDN, llms.txt questions, or separating AI search from AI training permissions.
license: MIT
compatibility: Needs web access to the audited site. The optional script needs Python 3.9 or later.
metadata:
  version: "1.2.0"
---

# AI search visibility

Make sure AI search engines can reach and read the site, that its facts are clear enough to cite, and that the owner's training choices are respected.

## When to use

- "Why doesn't ChatGPT mention us?", "optimize for AI Overviews", "do GEO or AEO".
- "Which AI bots should I block?", "do I need llms.txt?"
- After a CDN, firewall or robots.txt change.

## Scope

Covers crawler access, snippet and grounding controls, clarity of facts, entity consistency and measurement. General crawling problems belong to `technical-seo-audit`, and deep content review to `content-quality-audit`.

## Inputs

- **Required:** the site's address and 3 to 10 pages that ought to be cited.
- **Ask the owner once:** do you want to appear in AI search answers? Do you allow AI training? These are separate choices. Until they answer, report the current state and change nothing.
- **Helpful:** CDN settings, server logs, Search Console, Bing Webmaster Tools, analytics.

## Procedure

1. **Check rules and access:**
   ```bash
   python3 scripts/check_ai_crawlers.py https://example.com/key-page
   python3 scripts/check_ai_crawlers.py https://example.com/key-page --probe   # own sites only
   ```
   Without Python, read the live robots.txt against [references/crawler-policies.md](references/crawler-policies.md).
2. **Sort crawlers by purpose:** search, user request or training. Compare each with the owner's two answers. A search crawler that is blocked against the owner's wish is P0 for that platform.
3. **Check the CDN and firewall** with [references/cdn-and-waf.md](references/cdn-and-waf.md). robots.txt can allow a bot that the firewall refuses.
4. **Check page controls:** `noindex`, `nosnippet`, `max-snippet`, `data-nosnippet`, `noarchive`, `nocache`. The last two matter to Bing until 1 March 2027, when its new preferences take over (`B-02`).
5. **Check account settings** the site itself cannot show: Google's Search generative AI control (`G-05`), and Bing's temporary AI preferences if the site used NoArchive or NoCache.
6. **Check retrievability.** The answer to the page's main question must be in the raw HTML as text, not only in an image, script or tab that loads on click.
7. **Review facts and entities** on each key page:
   - The main fact is stated outright near the top.
   - Names, addresses, prices and dates are the same across the site and its public profiles.
   - Claims have a visible source, a date or first-hand evidence.
   - The page covers one topic, and its title says which.
8. **Look for a reason to be cited.** List what the site knows first-hand that others do not: own data, prices, photos, inspections, local detail, expert review. If there is nothing, that is the main finding, and `segment-growth` helps to plan what to add.
9. **Measure.** Set a baseline with the reports in step 5's accounts, plus analytics referrals. Then sample real questions, as described below.

### Sampling AI answers

Answers vary between runs, accounts and places. Choose 10 to 20 real customer questions without your brand name. Ask each several times on each platform, and record the date, platform, exact question, whether the site was cited, and which sites were. Report counts such as "cited in 3 of 15 runs", never a single screenshot. Do not automate queries where the platform's terms forbid it (`G-02` covers Google).

## What the evidence supports

- Google says work for its AI features is still SEO, with no special files, markup or chunking (`G-03`).
- Bing asks for explicit facts, consistent names, single-topic pages and key information early (`B-01`).
- OpenAI, Anthropic and Perplexity document access. The pages in the registry publish no ranking advice.
- Research is young. A 2026 survey found no technique with a stable effect on discoverability across platforms (`E-02`).

**llms.txt:** Google Search ignores it, and no platform in the registry documents using it for ranking or citations. It can help developer tools read documentation. Treat it as optional and never as a fix.

## Policy references

`G-02` to `G-08`, `G-12`, `G-13`, `B-01` to `B-07`, `O-01` to `O-03`, `A-01`, `P-01`, `X-01` to `X-08`, `C-01` to `C-03`, `S-01`, `S-03`.

## Output

1. **Access table:** platform, token, purpose, robots.txt result, live result, owner's intent, action.
2. **Findings** with page, evidence, guideline, fix, risk and validation, like those in `technical-seo-audit`.
3. **Citation opportunities:** question, best existing page, missing fact, who can supply it.
4. **Baseline:** what was measured, when and how.

## Self-check

Do this before showing any result. It takes minutes and removes most wrong findings.

1. Write the findings to a file and test them again, following [references/self-check.md](references/self-check.md):
   ```bash
   python3 scripts/verify_findings.py findings.json
   ```
2. Drop what is not reproduced. Lower the confidence of what could not be tested.
3. Try to disprove what is left:

| Before you say | Rule out |
| :- | :- |
| "The AI bot is blocked" | You tested the wrong token, or read a training bot as a search bot. Check the exact token and page |
| "The bot gets in" from robots.txt | The CDN or firewall may still refuse it. Say which of the two you tested |
| "The bot is refused" from a probe | The firewall verifies addresses, so it refused you and not the crawler |
| "ChatGPT does not mention us" | You asked once, were signed in, or used the brand name. Sample again without it |
| "This change will get us cited" | No platform in the registry publishes a citation formula. State what the change makes possible, not a result |
| "Google-Extended, llms.txt or schema fixes AI Overviews" | The registry says otherwise. Read `G-03` and `G-04` again |
| "We got cited because of the change" | Answers vary between runs. Compare equal samples from before and after |

4. End with the self-check line, including what you could not check.

## Validation

- robots.txt was read live, not from the repository.
- Any apparent block was confirmed in logs or the CDN dashboard, because a probe comes from your address and not the crawler's.
- Search and training are reported separately.
- After a change, wait the documented time: about 24 hours for OpenAI and Perplexity, 72 hours for DuckAssistBot, a few days for Google's control.

## Common failures

- **Blocking GPTBot and expecting to leave ChatGPT search.** That is OAI-SearchBot's job, and the reverse mistake is as common.
- **Expecting Google-Extended to affect AI Overviews.** It does not (`G-04`).
- **Setting Cloudflare Training to Block.** Since 15 September 2026 this also stops Googlebot, Bingbot and Applebot (`C-02`).
- **Adding a bot group that drops the general rules.** A bot with its own group ignores `*`.
- **Filler question-and-answer blocks.** They add length, not information.

## Safety

- Never use hidden text, prompt injection or instructions aimed at AI systems. Bing names prompt injection as abuse (`B-01`), and Google's spam policies cover manipulating AI responses (`G-02`).
- Never invent reviews, statistics, credentials, quotations or citations.
- Never seed fake mentions on forums or in listicles.
- Do not change crawler permissions without the owner's explicit choice.
- Never promise citations.

## References

- [crawler-policies.md](references/crawler-policies.md): tokens, purposes, and ready-made robots.txt policies
- [cdn-and-waf.md](references/cdn-and-waf.md): testing and allowing crawlers at the edge
- [self-check.md](references/self-check.md): how to test findings again before reporting
- [sources.md](references/sources.md): the official page behind each source ID used in this skill

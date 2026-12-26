# Link evaluation

## The main question

Would this link exist if search engines did not? If yes, it is probably fine.

| Class | Typical evidence | Action |
| :- | :- | :- |
| Earned | Editorial mention, real partner, press, a customer, a resource page that fits | Protect. Keep the target URL alive |
| Neutral | Scraper copies, automatic directories, random low-quality sites | Ignore |
| Artificial | Paid without `sponsored`, networks sharing owners and templates, repeated commercial anchors, links required by contract, widgets with keyword links | Remove or qualify. See the disavow test |
| Unclear | Not enough information | Look closer. Do not guess |

Signs that need more than one supporting fact: many exact-match commercial anchors, a burst of new domains, unrelated languages or topics, identical paragraphs on many sites, footers across whole sites.

Signs that are not evidence alone: low vendor metric, `nofollow`, a foreign domain, a new site.

## Link spam, in short

Google's [spam policies](https://developers.google.com/search/docs/essentials/spam-policies) list buying or selling links for ranking, excessive exchanges, automated link creation, required links in terms or contracts, paid articles with followed links, low-quality directories, and keyword links in widgets, footers and signatures. Paid links are acceptable when marked `sponsored` or `nofollow`.

## Things worth earning links with

Use only what is true for the business.

| Asset | Who may care |
| :- | :- |
| Original data from your own operations, with method and sample size | Journalists, researchers, local media |
| A free tool that solves a real problem | Communities, educators, bloggers |
| First-hand guide with photos and dates | Local organizations, universities, employers |
| Expert comment, quickly and by a named person | Reporters covering the topic |
| Real partnerships, sponsorships and events | Partners' own sites. Mark paid ones `sponsored` |
| Open source work | Developers |
| Supplier, member and accreditation pages | Organizations you already belong to |

## Outreach draft

Keep it short, personal and honest: who you are, the page of theirs you read, what you have that helps their readers, and an easy way to say no. Do not ask for particular anchor text. Do not offer payment for a followed link.

## Disavow file

Only after the test in SKILL.md. Rules are from [Google's help page](https://support.google.com/webmasters/answer/2648487).

```text
# Removal requested 2026-02-10, no reply. Paid placement in 2023.
domain:spam-network.example
https://another.example/paid-post
```

- UTF-8 or 7-bit ASCII text file, one entry per line, up to 100,000 lines and 2 MB.
- Prefix whole domains with `domain:`. A subpath cannot be disavowed.
- Not available for Domain properties. Use the URL-prefix property.
- A new upload replaces the previous list. It can take weeks to have an effect.

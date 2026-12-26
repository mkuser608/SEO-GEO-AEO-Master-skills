---
name: domain-authority
description: Evaluates a site's real authority and link profile, and finds legitimate ways to earn links and mentions. Use for backlink audits, lost links, competitor link research, digital PR and outreach ideas, toxic link or disavow questions, link scheme checks, or requests to raise Domain Authority.
license: MIT
compatibility: Needs backlink data from Search Console, Bing Webmaster Tools or a third-party tool. Web access is needed to inspect links. The self-check script needs Python 3.9 or later.
metadata:
  version: "1.2.0"
---

# Domain authority and link profile

Judge links by why they exist, keep the good ones, and earn new ones by being worth citing.

## When to use

- "Audit our backlinks", "should we disavow", "how do we raise our DA?"
- A manual action for unnatural links.
- Planning digital PR, partnerships or brand mentions.

## Scope

Links, mentions, reputation and outreach planning. For growth beyond links, use `segment-growth`. This skill does not send outreach, buy anything or submit a disavow file.

## Inputs

- **Required for an audit:** a link export. Start with the Search Console Links report and Bing Webmaster Tools, then add any paid tool the owner has.
- **Required for disavow questions:** the Manual Actions report, and an honest history of paid links.
- **Helpful:** a list of partners, suppliers, press and events.

Without link data, say that the profile cannot be assessed. Do not estimate it.

## Procedure

1. **State the data's limits:** source, date and coverage. Every tool sees part of the web.
2. **Clean the export.** Group by referring domain. Separate followed links from `nofollow`, `sponsored` and `ugc`.
3. **Review the domains that matter:** the most relevant, the most visited, the newest, and any sudden cluster. Open the pages.
4. **Classify each** with [references/link-evaluation.md](references/link-evaluation.md): earned, neutral, artificial or unclear.
5. **Find lost value.** Links that now reach a 404, a redirect chain or an irrelevant page. Restoring or redirecting these is usually the best first step.
6. **Compare with competitors.** For sites linking to two or more competitors but not to you, ask why they link. Copy the reason, not the link.
7. **Check reputation.** Search the brand name. Read independent reviews, press and forum discussion, and note unlinked mentions.
8. **Plan what to earn.** Match assets the business really has with people who would find them useful. Ideas are in the reference file.
9. **Answer the disavow question** only through the test below.

### Disavow test

Google's conditions (`G-32`) are both of these: a considerable number of spammy, artificial or low-quality links, **and** those links caused, or will likely cause, a manual action.

| Situation | Answer |
| :- | :- |
| No manual action and no history of link buying | Do not disavow |
| Tool shows many "toxic" links, nothing else | Do not disavow. That is a vendor's label |
| Known past link scheme, no manual action | Remove what you can, document it, and consider disavowing the rest |
| Manual action for unnatural links | Remove, document, disavow what remains, request reconsideration (`G-33`) |

## Policy references

`G-02` link spam and site reputation, `G-18` link attributes, `G-32` disavow, `G-33` manual actions, `G-11` third-party metrics, `G-42` Business Profile eligibility, `B-01` link schemes.

## Output

1. Data sources and limits
2. Profile summary by class, with examples
3. Lost links worth recovering: linking page, broken URL, fix
4. Risks, with evidence for each
5. Opportunities: who, why they would care, which asset, who does it, effort
6. Disavow verdict with the reason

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
| "Toxic link" | A vendor score is the only evidence |
| "Link network" | The sites share a host or a common theme and nothing else. Look for owners, templates and anchors together |
| "Lost link" | The linking page moved, or refused your request. Open it in a browser |
| "Links caused the drop" | You have not ruled out technical, content and demand causes |
| "They would link to us" | You cannot name what their readers gain |

4. End with the self-check line, including what you could not check.

## Validation

- Every link called artificial has evidence beyond a metric.
- Lost links were checked live.
- Each opportunity names a real reason for the other side to link.
- Tool metrics are labelled as vendor estimates.

## Common failures

- **Treating Domain Authority or Domain Rating as a Google signal.** They are vendor scores (`G-11`).
- **Calling low-metric sites harmful.** A small local blog can be an excellent link.
- **Blaming links for a drop** before checking technical, content and demand causes.
- **Routine disavowing.** It can remove links that help.
- **Guest posts at scale,** or paid articles without `sponsored`. Both fit Google's description of link spam.

## Safety

- Never recommend buying links that pass ranking credit, private networks, link exchanges at scale, automated links or fake accounts.
- Never recommend fake reviews, or incentives that are not disclosed.
- Never submit or change a disavow file without the owner's explicit approval. A new upload replaces the old list, so save the current one first.
- Do not send messages to third parties. Draft them for the owner.
- Do not promise a metric increase.

## References

- [link-evaluation.md](references/link-evaluation.md): classification, outreach ideas and disavow format
- [self-check.md](references/self-check.md): how to test findings again before reporting
- [sources.md](references/sources.md): the official page behind each source ID used in this skill

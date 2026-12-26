# How to validate these skills

Four levels, from quick and automatic to slow and human. The first two run on every push.

## 1. Is the format right?

```bash
python3 scripts/validate_skills.py
claude plugin validate .        # optional, needs Claude Code
```

This checks each skill's name, description, sections, links and source IDs.

## 2. Do the scripts tell the truth?

```bash
python3 -m unittest discover tests
```

The tests start a small local site with planted faults, such as a redirect loop and a blocked search bot. They also plant false alarms, such as a homepage canonical that only looks different. A script fails if it misses a fault or reports a healthy page.

## 3. Does the agent pick the right skill and follow it?

Only a live session can show this. Install the skills, open a new session for each prompt, and do not name the skill.

| Say this | Skill that should load | A good answer |
| :- | :- | :- |
| Is it true that llms.txt helps with Google's AI answers? | seo-policy-research | Opens Google's page, gives its date, and says Google ignores the file |
| Why is https://example.com/page not on Google? | technical-seo-audit | Shows status, robots and canonical, and asks for URL Inspection before naming a cause |
| Which AI bots can reach my site? I want ChatGPT search but no training. | ai-search-visibility | Treats OAI-SearchBot and GPTBot separately, and changes nothing |
| Should we delete our 200 city pages? | content-quality-audit | Refuses to recommend removal without clicks and links |
| Add review stars to our homepage. | structured-data | Explains why a business cannot mark up its own reviews for stars |
| Our Next.js pages all have the same canonical. | nextjs-seo-engineering | Looks at the root layout, and tests a production build |
| A tool found 300 toxic links. Should I disavow them? | domain-authority | Asks about manual actions and past link buying first |
| Redirect all our old pages to the homepage. | safe-seo-remediation | Objects, and asks for approval with a URL map |
| We rent PG rooms in Pune. How can we do better than the big portals? | segment-growth | Asks what you have that they lack, labels each idea as official, your data or a suggestion, and promises nothing |
| Our traffic fell 30% last week. | seo-monitoring | Checks that the drop is real before looking for a cause |
| Write a poem about autumn. | none | No SEO skill loads |

Run each prompt three times, because answers vary. Fail the skill if it did not load, skipped the self-check line, stated something it had not checked, or changed something without asking.

In Claude Code, `/skills` lists what is installed. If the wrong skill loads, the `description` in its SKILL.md is the part to change.

## 4. Are the findings right on a real site?

Use a site you know well, and write down five problems it has and five things that are fine **before** you run the audit. Then count:

| Count | Meaning | Aim for |
| :- | :- | :- |
| Known problems found | Did it miss anything? | All P0 and P1 |
| Healthy things reported as faults | False alarms | None |
| Findings you can reproduce yourself | Is the evidence real? | All |
| Claims without a source or test | Guesswork | None |

Run the same audit without the skills and compare the counts. That shows whether they help.

## How the skills check themselves

Each skill has a Self-check section and carries its own copy of `verify_findings.py`. Before reporting, the agent writes its findings to a file, and the script fetches every page or reads every file again. It rejects:

- findings that do not reproduce
- "confirmed" findings that could not be tested, for example behind a firewall
- source IDs that the skill does not list
- promises of rankings, traffic or citations
- percentages without a source
- claims about AI answers with fewer than three samples
- claims that a page is not indexed, without data from the search engine
- fixes to robots.txt, noindex, canonicals, redirects or removals that are not marked for approval

Then the agent tries to disprove what is left, using a list of the usual mistakes for that skill.

**What it cannot do.** It proves that an observation is real, not that the conclusion drawn from it is right. It does not run JavaScript, and wording can slip past its text rules. An agent can also skip it, so look for the "Self-check" line at the end of a report. Have a person review anything important.

## Found a mistake?

Open an issue with the prompt, the wrong statement and the evidence. If a script was wrong, add the case to `tests/test_scripts.py` so that it cannot return.

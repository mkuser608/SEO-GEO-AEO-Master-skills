<p align="center">
  <img src="assets/banner.svg" alt="SEO, GEO and AEO Master Skills: ten skills that teach your AI agent to audit, fix, grow and monitor search visibility" width="100%">
</p>

<p align="center">
  <a href="https://github.com/mkuser608/SEO-GEO-AEO-Master-skills/actions/workflows/validate.yml"><img src="https://github.com/mkuser608/SEO-GEO-AEO-Master-skills/actions/workflows/validate.yml/badge.svg" alt="Validation status"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-f2b84b" alt="MIT license"></a>
  <a href="SOURCE_REGISTRY.md"><img src="https://img.shields.io/badge/sources-89%20dated-1b382d" alt="89 dated sources"></a>
  <a href="https://agentskills.io/specification"><img src="https://img.shields.io/badge/format-Agent%20Skills-1b382d" alt="Agent Skills format"></a>
</p>

Ask an AI agent for SEO help and you often get advice from three years ago. These ten skills make it check the official page first, show evidence for every finding, and ask before it touches anything risky.

They work in Claude Code, Codex and other tools that read the open [Agent Skills](https://agentskills.io/specification) format.

## Install

**Any supported agent**

```bash
npx skills add mkuser608/SEO-GEO-AEO-Master-skills
```

**Claude Code, as a plugin**

```text
/plugin marketplace add mkuser608/SEO-GEO-AEO-Master-skills
/plugin install seo-geo-aeo@seo-geo-aeo-skills
```

<details>
<summary><b>Copy the folders yourself</b></summary>

```bash
git clone https://github.com/mkuser608/SEO-GEO-AEO-Master-skills.git
cd SEO-GEO-AEO-Master-skills

# Claude Code, for all your projects
mkdir -p ~/.claude/skills && cp -R .claude/skills/* ~/.claude/skills/

# Codex, for all your projects
mkdir -p ~/.agents/skills && cp -R .claude/skills/* ~/.agents/skills/
```

For one project only, copy into that project's `.claude/skills/` or `.agents/skills/`. In the Claude app, zip a single skill folder and upload it in your skill settings.

</details>

## Try it

Ask in plain words. The agent picks the skill.

> Audit example.com for technical SEO problems. Show evidence for each one.

> Which AI crawlers can reach my site? I want to be in ChatGPT search but not in training data.

> Are my city pages doorway pages? Here are ten of them.

> We rent PG rooms in Pune. Here is our Search Console export. Where can we realistically do better than the big portals?

> Our traffic fell 30% last month. Find out why before suggesting fixes.

## The ten skills

| Skill | What you get |
| :- | :- |
| [seo-policy-research](.claude/skills/seo-policy-research/SKILL.md) | A verdict on any SEO claim, with the official page and its date |
| [technical-seo-audit](.claude/skills/technical-seo-audit/SKILL.md) | Crawling, indexing, canonical, sitemap, redirect and speed findings, with proof |
| [ai-search-visibility](.claude/skills/ai-search-visibility/SKILL.md) | What ChatGPT, Google AI, Copilot, Claude and Perplexity can reach and cite |
| [content-quality-audit](.claude/skills/content-quality-audit/SKILL.md) | Keep, improve, merge or retire, decided page by page |
| [structured-data](.claude/skills/structured-data/SKILL.md) | JSON-LD that matches the page, and no promises about retired rich results |
| [nextjs-seo-engineering](.claude/skills/nextjs-seo-engineering/SKILL.md) | Fixes for metadata, soft 404s, sitemaps and rendering in Next.js |
| [domain-authority](.claude/skills/domain-authority/SKILL.md) | An honest link review, and ways to earn links |
| [segment-growth](.claude/skills/segment-growth/SKILL.md) | A growth plan for your own industry, from your data, your customers and your real advantages |
| [safe-seo-remediation](.claude/skills/safe-seo-remediation/SKILL.md) | Fixes with a baseline, approval gate, redirect map and rollback |
| [seo-monitoring](.claude/skills/seo-monitoring/SKILL.md) | Regression checks, and a method for diagnosing traffic drops |

Unsure where to start? The [skills index](SKILLS_INDEX.md) matches problems to skills.

```mermaid
flowchart LR
    R[Policy research] --> A[Audit: technical, AI search, content, schema, links]
    A --> F[Safe remediation]
    F --> G[Segment growth]
    G --> M[Monitoring]
    M -- something changed --> A
```

## Growing in your own segment

Fixing faults removes what holds a site back. Growing takes a reason to choose you. The [segment-growth](.claude/skills/segment-growth/SKILL.md) skill looks for that reason in your Search Console data, your customers' questions and the live results.

It has [playbooks](.claude/skills/segment-growth/references/segment-playbooks.md) for rentals and PGs, local businesses, services that travel, online shops, software, publishers, jobs, health and finance, education, and hotels. Each one keeps official guidance apart from ideas to test, so you always know which is which.

## Is your SEO advice still true?

Checked against official pages on 26 December 2026.

| You may have heard | What the official pages say |
| :- | :- |
| "Add FAQ schema for rich results" | Google [ended FAQ rich results](https://developers.google.com/search/updates) in May 2026 |
| "You need llms.txt for Google's AI answers" | Google Search [ignores it](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide) |
| "Block Google-Extended to leave AI Overviews" | That needs the [Search generative AI control](https://developers.google.com/search/docs/fundamentals/gen-ai-controls) in Search Console |
| "NOARCHIVE keeps you out of Copilot" | Only [until 1 March 2027](https://www.bing.com/webmasters/help/new-ai-preferences-2t1cc16d). New preferences replace it |
| "Blocking GPTBot removes you from ChatGPT search" | [OAI-SearchBot](https://developers.openai.com/api/docs/bots) decides that. GPTBot is for training |
| "Blocking AI training in Cloudflare is safe for SEO" | The Block option now [also stops Googlebot](https://blog.cloudflare.com/accountable-mixed-use-ai-crawlers/). Choose Disallow |

There are more in [outdated advice](.claude/skills/seo-policy-research/references/outdated-advice.md).

## Four scripts you can run on their own

They need Python 3.9 or later and nothing else. They only read.

```bash
# Which search and AI crawlers does robots.txt allow?
python3 .claude/skills/ai-search-visibility/scripts/check_ai_crawlers.py https://example.com/

# Status, redirects, canonical, robots, schema and content of any page
python3 .claude/skills/technical-seo-audit/scripts/seo_probe.py https://example.com/

# Where are the opportunities in a Search Console export?
python3 .claude/skills/segment-growth/scripts/find_opportunities.py Queries.csv --brand "your brand"

# Is an SEO report true? Tests every finding again. Start with --example
python3 .claude/skills/technical-seo-audit/scripts/verify_findings.py findings.json
```

Part of the first script's output for a site that blocks training but not search:

```text
Token                Operator             robots.txt  Group                Purpose
Googlebot            Google               allowed     *                    search
OAI-SearchBot        OpenAI               allowed     *                    search
GPTBot               OpenAI               BLOCKED     GPTBot               training
```

## How these skills behave

- **Official pages first.** Every policy claim points to one of [89 sources](SOURCE_REGISTRY.md), each with its page date and the date it was checked.
- **They check their own work.** Before reporting, each skill tests its findings again with a script and drops what does not reproduce. See [how to validate the skills](VALIDATION.md).
- **Evidence or it is not a finding.** URL, observation, guideline, impact, fix, risk and how to validate.
- **No promises.** Nobody can guarantee rankings, indexing or AI citations.
- **No tricks.** No bought links, hidden text, prompt injection, fake reviews or mass-produced pages.
- **Your site stays yours.** Redirects, noindex, robots.txt, removals and deployments need your explicit yes.

## What is in the repository

```text
.claude/skills/            ten skills, each with SKILL.md and references/
SKILLS_INDEX.md            which skill for which problem
SOURCE_REGISTRY.md         every source, with date and status
AUDIT_TEMPLATE.md          audit report
REMEDIATION_TEMPLATE.md    change plan with approval and rollback
MONITORING_TEMPLATE.md     baseline and regular checks
VALIDATION.md              how to test the skills, with prompts
CHANGELOG.md               what changed
shared/                    self-check files, copied into every skill
scripts/                   validation and registry tools
tests/                     script tests on a local site with planted faults
```

## Questions

**What do GEO and AEO mean?** Generative Engine Optimization and Answer Engine Optimization: being found and cited by AI search. Google says work for its AI features is [still SEO](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide).

**Do I need paid SEO tools?** No. Search Console and Bing Webmaster Tools are free and make the audits far better. Link analysis needs link data from somewhere.

**Will this get me to number one?** No tool can promise that. These skills find and fix real problems, and help you plan content and proof worth ranking. The rest depends on your product, your competitors and the work you put in.

**How do I keep it current?** Ask your agent: "Use seo-policy-research to check for changes since the registry date."

**Can the skills still be wrong?** Yes. The self-check catches findings that do not reproduce, and not every wrong conclusion. Have a person review anything important.

**Can I install just one skill?** Yes. Each one carries its own list of sources.

## Contributing

A changed policy, a dead link or a wrong claim is the most useful thing you can report. See [CONTRIBUTING.md](CONTRIBUTING.md). If this saved you from bad SEO advice, a star helps others find it.

[MIT licensed](LICENSE). This is an independent project, not affiliated with or endorsed by Google, Microsoft, OpenAI, Anthropic, Perplexity or any other company named here.

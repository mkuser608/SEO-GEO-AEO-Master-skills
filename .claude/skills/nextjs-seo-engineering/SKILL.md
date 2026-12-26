---
name: nextjs-seo-engineering
description: Inspects and fixes SEO in Next.js code, including generateMetadata, canonicals, sitemap.ts, robots.ts, rendering mode, streaming and status codes, redirects, dynamic routes and staging noindex. Use when a Next.js site has metadata, indexing, soft 404, duplicate URL, sitemap or rendering problems, or when building SEO into a Next.js app.
license: MIT
compatibility: Needs the site's repository. Building and testing need Node.js and the project's package manager. The self-check script needs Python 3.9 or later.
metadata:
  version: "1.1.0"
---

# Next.js SEO engineering

Fix SEO at its source in the code, in the way that the project's own Next.js version works.

## When to use

- A Next.js site has wrong titles, canonicals, status codes, sitemaps or missing HTML content.
- A new route type is being built and must be indexable.
- After an upgrade between major Next.js versions.

## Scope

Next.js App Router and Pages Router. General site auditing belongs to `technical-seo-audit`. Changes to live indexing behavior also follow `safe-seo-remediation`.

## Inputs

- **Required:** the repository, and the production address.
- **Helpful:** the build log, hosting and CDN settings, a list of route types with their data source.

## Procedure

1. **Establish the facts.** Read `package.json` and the lockfile for the installed version, then `next.config.*`. Note App or Pages Router, `output`, `trailingSlash`, `basePath`, `i18n`, `cacheComponents` and hosting. Do not assume a version.
2. **Read the documentation for that version.** Conventions change. In v16 `middleware` was renamed to `proxy`, and the sitemap `id` became a promise (`N-03`).
3. **List the routes.** For each: rendering mode from the `next build` route table, metadata source, canonical, whether it should be indexed, and what happens when data is missing.
4. **Compare code with output.** Request one real and one nonexistent URL per route from a production build:
   ```bash
   npm run build && npm start
   curl -sI http://localhost:3000/some/route
   curl -s  http://localhost:3000/some/route | grep -iE '<title|canonical|name="robots"'
   ```
   `next dev` behaves differently, so do not judge from it.
5. **Check the known traps** in [references/patterns.md](references/patterns.md): shallow metadata merging, inherited canonicals, streamed 404s, fake `lastModified`, client-only content, preview hosts.
6. **Check URL normalization.** One host, one protocol, one trailing slash rule, one letter case, redirected in a single hop.
7. **Fix in the smallest place** that solves the cause, usually one shared helper and not thirty routes.
8. **Add a test** for each fixed behavior, such as status code, canonical and robots per route type.
9. **Validate** the production build, then the preview deployment, then production.

## Policy references

`N-01` to `N-04` Next.js, `G-12` robots meta, `G-14` canonicals, `G-15` sitemaps, `G-16` JavaScript SEO, `G-19` redirects, `G-23` status codes, `B-01` rendering advice from Bing.

## Output

- A route table: route, rendering, indexable, metadata source, canonical, missing-data status, problem.
- One change per cause, with file and line, reason, test and rollback.
- A before and after comparison of the response for each affected route.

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
| "The canonical is inherited" | The page sets its own. Read the production response, not only the layout |
| "The page returns 200 for missing data" | You tested `next dev`, or an old build. Rebuild, then test again |
| "Content is missing from the HTML" | React puts `<!-- -->` between values, so a plain text search misses it |
| "This API works like this" | That is another major version. Check the installed version's documentation |
| "My fix works" | You tested one route. Test a healthy route of each type too, and a missing slug |

4. End with the self-check line, including what you could not check.

## Validation

- Type check, lint, tests and production build pass.
- For each route type: status, title, description, one absolute canonical, robots, h1, main text and internal links are in the HTTP response.
- A nonexistent slug gives a 404, or a documented streamed 200 with `noindex`.
- `/robots.txt` and `/sitemap.xml` return the right content on production, and preview hosts are closed.
- The head is correct for a browser user agent and for a bot user agent.

## Common failures

- **Setting `alternates.canonical: '/'` in the root layout.** Every route that does not override it then points to the homepage.
- **A child `openGraph` or `robots` object wiping out the parent's.** Merging is shallow (`N-01`).
- **`notFound()` after streaming begins.** The status stays 200 (`N-02`).
- **`permanentRedirect()` in a streamed response.** It becomes a client-side meta tag, not a 308 (`N-04`).
- **`lastModified: new Date()`.** It reports changes that did not happen.
- **Fetching the main content in `useEffect`.** It is missing from the HTML.
- **Swallowing API errors.** A failed request renders an empty page with 200. Throw instead, so that an error status is sent when possible.
- **An environment variable missing at build time,** which turns canonicals into localhost URLs.

## Safety

- Work on a branch. Never deploy to production from this skill.
- Do not upgrade Next.js or add an SEO package as part of a fix unless asked.
- Get explicit approval before changing `robots`, site-wide `noindex`, canonical logic or bulk redirects.
- Do not serve different content to bots. Detecting bots to change content is cloaking (`G-02`).
- Never print environment secrets in logs or reports.

## References

- [patterns.md](references/patterns.md): code patterns and traps with fixes
- [self-check.md](references/self-check.md): how to test findings again before reporting
- [sources.md](references/sources.md): the official page behind each source ID used in this skill

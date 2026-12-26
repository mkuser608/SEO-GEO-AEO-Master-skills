# Rendering and performance

## Compare raw and rendered HTML

1. Save the raw response: `curl -s URL > raw.html`.
2. Save the rendered DOM from a browser. In developer tools, copy `document.documentElement.outerHTML`.
3. Compare these items. Each should be in the raw HTML and be the same after rendering.

| Item | Why it matters |
| :- | :- |
| Title, description, canonical, robots | Conflicts confuse engines. Google may skip rendering when the raw HTML has noindex (`G-16`) |
| Main text, prices, availability | Bing warns that content it cannot reliably render may not be indexed or used for grounding (`B-01`) |
| Internal links | Only `<a href>` is dependable (`G-17`) |
| Structured data | Must match visible content |

Google renders JavaScript but still recommends server-side or pre-rendering (`G-16`). The AI crawler documentation in the registry does not promise JavaScript rendering, so put essential facts in the raw HTML.

Also check: content that appears only after a click or scroll, API calls that robots.txt blocks, console and hydration errors, and routes that use `#`.

To see Google's own view, use URL Inspection or the Rich Results Test.

## Core Web Vitals

| Metric | Good, at the 75th percentile | Usual causes of a miss |
| :- | :- | :- |
| LCP | 2.5 s or less | Slow server response, large hero image, render-blocking files, lazy-loaded hero |
| INP | 200 ms or less | Long JavaScript tasks, heavy hydration, third-party scripts |
| CLS | 0.1 or less | Images without dimensions, late banners, font swaps |

Source: `G-36`. Measure mobile and desktop separately.

**Field data** comes from real users: the Chrome UX Report, PageSpeed Insights' field section, Search Console or your own monitoring. **Lab data** comes from one simulated visit. Use field data to decide whether there is a problem and lab data to find the cause. If a URL has no field data, say so.

Core Web Vitals are used by Google's ranking systems, but good scores do not guarantee rankings (`G-35`). Fix poor templates because users suffer, and do not chase a perfect lab score.

## Report format

```markdown
| Template | Source | Device | LCP | INP | CLS | Period or date |
| Product | Field (CrUX, origin) | Mobile | 3.4 s | 180 ms | 0.02 | last 28 days |
| Product | Lab (Lighthouse) | Mobile | 4.1 s | n/a, TBT 350 ms | 0.00 | 2026-01-15 |
```

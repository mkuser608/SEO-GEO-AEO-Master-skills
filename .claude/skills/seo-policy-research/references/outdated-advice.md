# Outdated or unsupported advice

Checked on 2026-12-26. Recheck an entry before relying on it.

| Advice you will still hear | What official sources say | Source |
| :- | :- | :- |
| Add FAQ schema to win FAQ rich results | Google ended FAQ rich results in May 2026 and removed the documentation in June | `G-28`, `G-41` |
| Add llms.txt to rank in Google's AI answers | Google Search ignores it. Other services may use it | `G-03` |
| Add special AI schema | No special markup exists for Google's AI features | `G-03` |
| Split content into small chunks for AI | Google has no such requirement and no ideal page length | `G-03` |
| Block Google-Extended to leave AI Overviews | That token does not control AI Overviews or AI Mode. Use the Search generative AI control | `G-04`, `G-05` |
| Use NOARCHIVE to stay out of Copilot | It stops counting for training and grounding after 1 March 2027 | `B-02` |
| Block GPTBot to leave ChatGPT search | GPTBot covers training. OAI-SearchBot decides search eligibility | `O-01` |
| Turn on Cloudflare's Block for AI training. Search is unaffected | Since 15 September 2026, Block also stops Googlebot, Bingbot and Applebot. Use Disallow | `C-02` |
| Set sitemap priority and changefreq | Google ignores both | `G-15` |
| Add rel=next and rel=prev for Google | Google no longer uses them | `G-40` |
| Point every paginated page's canonical to page one | Give each page its own canonical | `G-40` |
| Block duplicates in robots.txt to consolidate them | Blocked URLs can still be indexed. Use redirects or canonicals | `G-14` |
| Put noindex in robots.txt | Google supports four fields there, and noindex is not one | `G-13` |
| Disavow toxic links every month | Only for links that caused, or will likely cause, a manual action | `G-32` |
| Redirect all deleted pages to the homepage | Google may treat it as a soft 404 | `G-20` |
| Write at least 1,500 words | Google has no preferred word count | `G-09` |
| Update the date to look fresh | Google lists this as a warning sign | `G-09`, `G-06` |
| Raise your E-E-A-T score | E-E-A-T is not a ranking factor and has no score | `G-09` |
| Raise Domain Authority | It is a vendor metric. Third parties cannot see Google's ranking data | `G-11` |
| GEO raises visibility by 40% | A relative gain in one fixed five-document test, not a general result | `E-02` |

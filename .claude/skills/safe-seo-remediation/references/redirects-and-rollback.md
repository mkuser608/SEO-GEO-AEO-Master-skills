# Redirects, removals and rollback

## Choose the right action for a page

1. Does it serve visitors today? If not, go to 4.
2. Should it appear in search? If yes, **keep or improve** it.
3. If it helps visitors but not searchers (account, cart, internal search), use **noindex** and allow crawling.
4. Is there a page that satisfies the same need? If yes, **301 or 308** to it.
5. Was it a duplicate that must stay reachable? Use **rel=canonical**.
6. Otherwise return **404 or 410**. Google treats 4xx codes other than 429 alike, and Bing asks for 404.

| Goal | Right tool | Wrong tool |
| :- | :- | :- |
| Remove a page from Google | noindex, 404, or login | robots.txt, sitemap removal |
| Hide something urgently | Search Console Removals (about 6 months) plus a permanent fix | Removals alone |
| Merge duplicates | Redirect or canonical | noindex, robots.txt |
| Save crawling on useless URLs | robots.txt | noindex |
| Keep something private | Authentication | robots.txt |

## Redirect map

| old_url | new_url | code | reason | clicks_12m | links | same intent? | approved_by |
| :- | :- | :- | :- | :- | :- | :- | :- |
| /hostels/lake-road | /rooms/lake-road | 301 | new URL pattern | 420 | 6 | yes | |

Test the map before release:

- Each old URL returns one hop, the right code and the right target.
- No target is itself redirected, missing or noindexed.
- No loops, and no pattern that catches URLs it should not.
- Query strings survive where they matter. Google's UK `googsrc` parameter and campaign tags are lost if redirects drop them (`G-08`).

## Migration checklist

Based on [Google's site move guide](https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes).

**Before:** full crawl and exports saved, URL map complete, new site tested behind authentication, analytics and Search Console ready, a quiet date chosen, rollback agreed.

**Release:** redirects live, staging noindex and robots.txt removed, canonicals and internal links use new URLs, new sitemap submitted, Change of Address used for a domain change (including all subdomain variants), IndexNow sent for changed URLs.

**After:** check the top 100 URLs the same day, watch 404s and 5xx daily for two weeks, compare old and new URLs weekly, keep redirects for at least one year. Expect fluctuation while engines recrawl.

## Rollback plan

Write it before the change.

```markdown
- **Trigger:** what we would see, for example 5% of checked URLs return 5xx, or an important template shows noindex
- **Who decides:** name
- **Steps:** exact commands or settings, in order
- **Caches:** which CDN, framework and browser caches must be purged
- **Time to restore:** estimate, and when it was last tested
- **Cannot be undone:** anything that survives a rollback
```

Things that survive a rollback: browsers may cache 301 and 308 redirects for a long time, engines need a recrawl to see a restored page, and deleted data needs a backup. If in doubt, test a redirect as 302 for a day, then make it permanent.

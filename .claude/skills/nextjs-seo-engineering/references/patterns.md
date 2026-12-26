# Next.js SEO patterns

Written for the App Router in Next.js 16 and checked against the documentation on 2026-12-26. Read the documentation for the installed version before copying.

## One source for the site address

```ts
// lib/site.ts
const raw = process.env.NEXT_PUBLIC_SITE_URL
if (!raw) throw new Error('NEXT_PUBLIC_SITE_URL is not set')

export const SITE_URL = new URL(raw).origin
export const absoluteUrl = (path: string) => new URL(path, SITE_URL).toString()
```

Failing the build is better than shipping canonicals that point to localhost.

## Metadata per route

```tsx
// app/layout.tsx
import type { Metadata } from 'next'
import { SITE_URL } from '@/lib/site'

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: { default: 'Example Rentals', template: '%s | Example Rentals' },
  // No canonical here: child routes would inherit it.
}
```

```tsx
// app/rooms/[slug]/page.tsx
import type { Metadata } from 'next'
import { notFound } from 'next/navigation'
import { getRoom } from '@/lib/rooms' // wrap in React cache() so it runs once per request

type Props = { params: Promise<{ slug: string }> }

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { slug } = await params
  const room = await getRoom(slug)
  if (!room) notFound()
  return {
    title: room.title,
    description: room.summary,
    alternates: { canonical: `/rooms/${room.slug}` },
    openGraph: { title: room.title, description: room.summary, images: [room.image] },
  }
}
```

**Shallow merging.** If a page sets `openGraph: { title }`, it loses the layout's `openGraph.images`. Keep shared fields in a variable and spread them. The same applies to `robots`.

**Streaming metadata.** Since v15.2 metadata may arrive after the first HTML for browsers and for bots that run JavaScript. HTML-limited bots get it in the `head`. The default list includes Bingbot, Twitterbot and Slackbot. Next.js advises against adding Googlebot, because it reads streamed metadata. For another bot that needs it, set `htmlLimitedBots`, which replaces the default list instead of extending it, so copy the default entries too.

## Real 404s

Streaming fixes the status at 200 as soon as it starts. A `loading.tsx` or a `Suspense` fallback starts it, and so does the prerendered shell when Cache Components are on. After that, `notFound()` adds a `noindex` tag but cannot change the status.

| Situation | Do this |
| :- | :- |
| All valid slugs are known at build time | `generateStaticParams` with `export const dynamicParams = false`. Not available with Cache Components |
| Slugs change, no streaming before the check | Await the lookup and call `notFound()` before any fallback renders |
| The route streams, and a real 404 matters | Check the slug in `proxy.ts` with a fast lookup, then rewrite or return a 404 |
| The route streams, and `noindex` is enough | Accept it, and document it so that nobody reports it again |

Always confirm with `curl -sI`.

## Redirects

Put known redirects in `next.config`, where they run before rendering:

```ts
// next.config.ts
import type { NextConfig } from 'next'

const config: NextConfig = {
  async redirects() {
    return [{ source: '/hostels/:slug', destination: '/rooms/:slug', permanent: true }]
  },
}
export default config
```

`permanent: true` sends a 308, which Google treats as permanent, like a 301. Hosting platforms limit the number of configured redirects, so keep a large map in a data store and look it up in `proxy.ts`. Avoid stacking host, slash and path redirects into a chain.

## Sitemap

```ts
// app/sitemap.ts
import type { MetadataRoute } from 'next'
import { absoluteUrl } from '@/lib/site'
import { listIndexableRooms } from '@/lib/rooms'

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const rooms = await listIndexableRooms() // same rule that decides noindex
  return rooms.map((room) => ({
    url: absoluteUrl(`/rooms/${room.slug}`),
    lastModified: room.contentUpdatedAt, // a real change, not new Date()
  }))
}
```

- Google ignores `priority` and `changeFrequency`, so leave them out.
- Above 50,000 URLs use `generateSitemaps`. From v16 `id` is a promise: `const id = Number(await props.id)`.
- `generateSitemaps` creates `/…/sitemap/[id].xml` files. The documentation mentions no index file, so list each sitemap in robots.txt or serve your own index.
- Decide how often the file refreshes, and check the build output to see whether it is static.
- If the data source fails, throw. An empty sitemap served with 200 is worse than an error.

## robots.ts and preview hosts

```ts
// app/robots.ts
import type { MetadataRoute } from 'next'
import { absoluteUrl } from '@/lib/site'

export default function robots(): MetadataRoute.Robots {
  return {
    rules: [{ userAgent: '*', allow: '/', disallow: ['/account/', '/api/'] }],
    sitemap: absoluteUrl('/sitemap.xml'),
  }
}
```

Before blocking `/api/`, check that no page needs those endpoints to render its content.

Close preview and staging hosts with authentication. As a second layer, send `X-Robots-Tag: noindex` from those hosts. Decide by host or by an explicit deployment variable, because `NODE_ENV` is `production` in every production build, including previews. Then check that production does not send the header.

## Content in the HTML

- Fetch main content in Server Components. A Client Component is also rendered on the server, but data fetched in `useEffect` is not.
- `dynamic(..., { ssr: false })` removes a component from the HTML. Use it only for things search does not need.
- Use `<Link href>`, which renders a real `<a href>`. `router.push` in a click handler is not a link.
- Keep tab and accordion text in the DOM.
- For "load more", also render links to `?page=2` with their own canonical.
- Give images dimensions or `sizes`, load the main image early and lazy-load the rest.

## Filters and search parameters

Decide which combinations are indexable in one function, and use it for the canonical, robots and sitemap:

```ts
export function indexability(filters: Record<string, string>, resultCount: number) {
  const allowed = Object.keys(filters).every((key) => key === 'type')
  return { index: allowed && resultCount > 0, follow: true }
}
```

Reading `searchParams` makes a route render at request time. For filter pages you want indexed, prefer path segments.

## Pages Router

The same rules apply. Use `next/head` with a `key` on each tag to avoid duplicates, `getStaticProps` or `getServerSideProps` for content, `notFound: true` for a real 404, and `redirect: { destination, permanent: true }` for a 308.

## Documentation

- [generateMetadata](https://nextjs.org/docs/app/api-reference/functions/generate-metadata)
- [loading.js, status codes](https://nextjs.org/docs/app/api-reference/file-conventions/loading)
- [proxy.js](https://nextjs.org/docs/app/api-reference/file-conventions/proxy)
- [sitemap.xml](https://nextjs.org/docs/app/api-reference/file-conventions/metadata/sitemap)
- [htmlLimitedBots](https://nextjs.org/docs/app/api-reference/config/next-config-js/htmlLimitedBots)
- [dynamicParams](https://nextjs.org/docs/app/api-reference/file-conventions/route-segment-config/dynamicParams)
- [permanentRedirect](https://nextjs.org/docs/app/api-reference/functions/permanentRedirect)

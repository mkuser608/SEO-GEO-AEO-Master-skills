# JSON-LD patterns

All values are placeholders. Replace each from real data, or delete the property.

## Organization, on the homepage or About page

```json
{
  "@context": "https://schema.org",
  "@type": "Organization",
  "@id": "https://example.com/#organization",
  "name": "Example Rentals",
  "legalName": "Example Rentals Private Limited",
  "url": "https://example.com/",
  "logo": "https://example.com/logo.png",
  "contactPoint": {
    "@type": "ContactPoint",
    "contactType": "customer support",
    "telephone": "+00-0000-000000",
    "email": "support@example.com"
  },
  "sameAs": ["https://www.linkedin.com/company/example"]
}
```

Use `sameAs` only for profiles the organization controls or that are clearly about it.

## LocalBusiness, on the page of a real place

`name` and `address` are required by Google ([documentation](https://developers.google.com/search/docs/appearance/structured-data/local-business)).

```json
{
  "@context": "https://schema.org",
  "@type": "Hostel",
  "@id": "https://example.com/hostels/lake-road#place",
  "name": "Lake Road Hostel",
  "url": "https://example.com/hostels/lake-road",
  "image": ["https://example.com/img/lake-road-front.jpg"],
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "12 Lake Road",
    "addressLocality": "Example City",
    "addressRegion": "Example State",
    "postalCode": "000000",
    "addressCountry": "IN"
  },
  "geo": { "@type": "GeoCoordinates", "latitude": 12.34567, "longitude": 76.54321 },
  "telephone": "+00-0000-000000",
  "parentOrganization": { "@id": "https://example.com/#organization" }
}
```

A marketplace that lists other people's properties is not itself a hostel. Describe the property as the business and the marketplace as the `Organization`.

## Accommodation unit with an offer

Schema.org models the business, the unit and the offer separately, and puts the price on the offer ([lodging guide](https://schema.org/docs/hotels.html)). This is valid vocabulary, not a promise of a Google rich result.

```json
{
  "@context": "https://schema.org",
  "@type": ["Accommodation", "Product"],
  "@id": "https://example.com/rooms/881#room",
  "name": "Single room, Lake Road",
  "image": ["https://example.com/img/881-1.jpg"],
  "containedInPlace": { "@id": "https://example.com/hostels/lake-road#place" },
  "amenityFeature": [
    { "@type": "LocationFeatureSpecification", "name": "Wi-Fi", "value": true }
  ],
  "offers": {
    "@type": "Offer",
    "url": "https://example.com/rooms/881",
    "businessFunction": "http://purl.org/goodrelations/v1#LeaseOut",
    "availability": "https://schema.org/InStock",
    "priceSpecification": {
      "@type": "UnitPriceSpecification",
      "price": "9500",
      "priceCurrency": "INR",
      "unitCode": "MON"
    }
  }
}
```

Typing the unit as `Product` can bring it into Google's product checks. If Search Console then reports product issues you cannot satisfy honestly, use `Accommodation` alone. Google's `VacationRental` feature is limited to sites with Hotel Center access ([documentation](https://developers.google.com/search/docs/appearance/structured-data/vacation-rental)).

## BreadcrumbList

```json
{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    { "@type": "ListItem", "position": 1, "name": "Hostels", "item": "https://example.com/hostels" },
    { "@type": "ListItem", "position": 2, "name": "Example City" }
  ]
}
```

It should match the breadcrumb that visitors see.

## Article

```json
{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "What a room costs near Example University",
  "image": ["https://example.com/img/costs.jpg"],
  "datePublished": "2026-03-02T09:00:00+05:30",
  "dateModified": "2026-06-10T09:00:00+05:30",
  "author": { "@type": "Person", "name": "Real Name", "url": "https://example.com/team/real-name" },
  "publisher": { "@id": "https://example.com/#organization" }
}
```

`dateModified` changes only when the content does.

## Which type for which page

| Page | Type | Google rich result |
| :- | :- | :- |
| Homepage, About | Organization | Yes, organization details |
| A place customers visit | LocalBusiness subtype | Yes |
| Category or search results | BreadcrumbList. ItemList is optional | Breadcrumb |
| Product for sale | Product with Offer | Yes |
| Room or rental unit | Accommodation, or a subtype such as Room, with Offer | None in general |
| Article or guide | Article | Yes |
| Questions and answers by users | QAPage | Yes |
| Company FAQ | FAQPage if you like | None since May 2026 |
| Author page | ProfilePage | Yes |

## Rendering safely in React or Next.js

```tsx
export function JsonLd({ data }: { data: object }) {
  return (
    <script
      type="application/ld+json"
      dangerouslySetInnerHTML={{ __html: JSON.stringify(data).replace(/</g, '\\u003c') }}
    />
  )
}
```

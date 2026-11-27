import type { MetadataRoute } from 'next'
import { GUIDES } from '@/lib/guides'
import { PHOTOS } from '@/lib/photos'
import { SITE } from '@/lib/site'
import { TABS } from '@/lib/tabs'

const UPDATED = new Date('2026-11-15')

// 이미지 사이트맵: 검색에 올릴 제품 사진은 큰 워터마크를 넣은 공개 사진(/images/…)뿐이다(lib/photos.ts)
const PHOTO_URLS = [...new Set(Object.values(PHOTOS).map((p) => `${SITE.url}${p.pub}`))]
const PHOTO_PAGES = new Set(['/products', '/handbook'])

export default function sitemap(): MetadataRoute.Sitemap {
  return [
    { url: SITE.url, lastModified: UPDATED, changeFrequency: 'monthly', priority: 1 },
    ...TABS.filter((t) => t.href !== '/').map((t) => ({
      url: `${SITE.url}${t.href}`,
      lastModified: UPDATED,
      changeFrequency: 'monthly' as const,
      priority: 0.9,
      ...(PHOTO_PAGES.has(t.href) ? { images: PHOTO_URLS } : {}),
    })),
    { url: `${SITE.url}/guide`, lastModified: UPDATED, changeFrequency: 'monthly', priority: 0.8 },
    ...GUIDES.map((g) => ({
      url: `${SITE.url}/guide/${g.slug}`,
      lastModified: UPDATED,
      changeFrequency: 'yearly' as const,
      priority: 0.7,
    })),
  ]
}

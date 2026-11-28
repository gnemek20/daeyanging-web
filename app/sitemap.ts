import type { MetadataRoute } from 'next'
import { GUIDES } from '@/lib/guides'
import { PHOTOS } from '@/lib/photos'
import { SITE } from '@/lib/site'
import { TABS } from '@/lib/tabs'

const UPDATED = new Date('2026-11-15')

// 이미지 사이트맵: 검색에 올릴 제품 사진은 큰 워터마크를 넣은 공개 사진(/images/…)뿐이다(lib/photos.ts)
const PHOTO_URLS = [...new Set(Object.values(PHOTOS).map((p) => `${SITE.url}${p.pub}`))]
// 검색용 사진이 실제로 놓인 페이지만(제품 목록). 가이드의 사진은 깨끗한 화면용이라 검색에서 막는다
const PHOTO_PAGES = new Set(['/products'])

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

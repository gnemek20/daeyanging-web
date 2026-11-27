import type { MetadataRoute } from 'next'
import { SITE } from '@/lib/site'

export default function robots(): MetadataRoute.Robots {
  return {
    rules: {
      userAgent: '*',
      allow: '/',
      disallow: [
        // 대시보드와 내부 수집 주소는 검색에서 뺀다
        '/dashboard',
        '/api/',
        // 사이트 화면용 제품 사진(작은 워터마크)이 실리는 주소: 이미지 검색에는 큰 워터마크 사진(/images/…)만 걸리게
        '/_next/image',
        '/_next/static/media/*.jpg',
      ],
    },
    sitemap: `${SITE.url}/sitemap.xml`,
    host: SITE.url,
  }
}

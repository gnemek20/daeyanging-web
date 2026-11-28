import type { Metadata } from 'next'
import Gallery from '@/components/Gallery'
import { GALLERY } from '@/lib/gallery'
import { OG_BASE, SITE, jsonLd } from '@/lib/site'

export const metadata: Metadata = {
  title: '제품',
  description:
    '메탈·비슬론·나일론·콘실 지퍼와 슬라이더·손잡이, 테이프 인쇄, 방수 지퍼. 모든 제품은 컬러와 규격을 맞춤으로 제작합니다.',
  alternates: { canonical: '/products' },
  openGraph: { ...OG_BASE, url: '/products', title: '제품 | 대양ING' },
}

// 제품 사진 목록(구조화 데이터): 검색에는 큰 워터마크를 넣은 공개 사진(/images/…)을 올리고,
// 사진마다 만든 곳 · 저작권 · 문의 주소를 단다 — Google 이미지 검색이 사진 옆에 "대양ING"과 문의 링크를 보여 준다
const galleryLd = {
  '@context': 'https://schema.org',
  '@type': 'ImageGallery',
  name: '대양ING 제품 사진',
  url: `${SITE.url}/products`,
  associatedMedia: GALLERY.map((g) => ({
    '@type': 'ImageObject',
    contentUrl: `${SITE.url}${g.photo.pub}`,
    thumbnailUrl: `${SITE.url}${g.photo.pub.replace('/images/', '/images/640/')}`,
    name: g.title,
    description: g.photo.alt,
    creator: { '@type': 'Organization', name: SITE.name, url: SITE.url },
    creditText: `${SITE.name} (daeyanging.com)`,
    copyrightHolder: { '@type': 'Organization', name: SITE.name, url: SITE.url },
    copyrightNotice: `© ${SITE.name}`,
    acquireLicensePage: `${SITE.url}/contact`,
    license: `${SITE.url}/contact`,
  })),
}

export default function ProductsPage() {
  return (
    <main className="tabpage">
      <h1 className="sr-only">제품</h1>
      <Gallery />
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLd(galleryLd) }} />
    </main>
  )
}

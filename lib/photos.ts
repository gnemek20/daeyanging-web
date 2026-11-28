// 회사가 직접 촬영한 제품 사진. 같은 사진이 두 벌 있다(scripts/watermark-photos.py 가 만든다):
//   assets/photos/<이름>.jpg  자세히 보기 · 가이드 화면용 — 깨끗한 사진 + 오른쪽 아래 작은 "대양ING · daeyanging.com".
//                             정적 import 라 /_next/… 주소로만 실리고, 그 주소는 robots.txt 로 검색에서 뺀다.
//   public/images/<이름>.jpg  제품 목록 · 검색용(pub, 640px 판은 /images/640/) — 아주 연한 막 + 가운데 반투명
//                             "대양ING / daeyanging.com" + 왼쪽 아래 QR(→ 그 제품 문의). 제품 목록 칸에 이 파일을 그대로
//                             싣고(고정 주소) 사이트맵 · 구조화 데이터에도 올린다 — 이미지 검색에 걸리는 사진은 이것뿐이다.
// 깨끗한 원본(워터마크 없음)은 저장소에 두지 않는다(비공개 저장소 daeyanging-legacy 의 site-photos-original/).
// 정적 import 라서 빌드 때 크기와 흐린 미리보기(blurDataURL)가 자동으로 만들어지고,
// next/image 가 화면 폭에 맞는 크기·AVIF/WebP 로 바꿔 내려준다(next.config.ts 의 images).
import type { StaticImageData } from 'next/image'
import companyMetalZippers from '@/assets/photos/company-metal-zippers.jpg'
import coilBlackLogo from '@/assets/photos/coil-black-logo.jpg'
import conceal from '@/assets/photos/conceal.jpg'
import metalAntique from '@/assets/photos/metal-antique.jpg'
import metalBlackSet from '@/assets/photos/metal-black-set.jpg'
import metalBlackSilver from '@/assets/photos/metal-black-silver.jpg'
import metalGrayBronze from '@/assets/photos/metal-gray-bronze.jpg'
import metalTapes from '@/assets/photos/metal-tapes.jpg'
import metalVislonTapes from '@/assets/photos/metal-vislon-tapes.jpg'
import nylon from '@/assets/photos/nylon.jpg'
import pullerCord from '@/assets/photos/puller-cord.jpg'
import pullerLeather from '@/assets/photos/puller-leather.jpg'
import pullerRubber from '@/assets/photos/puller-rubber.jpg'
import pullersAssorted from '@/assets/photos/pullers-assorted.jpg'
import slidersFinishes from '@/assets/photos/sliders-finishes.jpg'
import tapePrint from '@/assets/photos/tape-print.jpg'
import vislonColor from '@/assets/photos/vislon-color.jpg'
import vislonWaterproof from '@/assets/photos/vislon-waterproof.jpg'
import waterproof from '@/assets/photos/waterproof.jpg'

export type Photo = { src: StaticImageData; alt: string; pub: string }

// 사진 화질: next.config.ts 의 images.qualities 에 있는 값만 쓸 수 있다
export const PHOTO_QUALITY = 90

export const PHOTOS = {
  hero: { src: companyMetalZippers, pub: '/images/company-metal-zippers.jpg', alt: '흰 계단 위에 놓인 베이지 테이프 메탈 지퍼 두 줄' },
  metalTapes: { src: metalTapes, pub: '/images/metal-tapes.jpg', alt: '검정·흰색 테이프에 실버·코퍼 메탈 지퍼가 나란히 놓인 모습' },
  tapePrint: { src: tapePrint, pub: '/images/tape-print.jpg', alt: '브랜드 문구가 인쇄된 여러 가지 지퍼 테이프' },
  metal: { src: metalAntique, pub: '/images/metal-antique.jpg', alt: '카키 테이프에 앤틱 브라스 메탈 지퍼' },
  vislon: { src: vislonColor, pub: '/images/vislon-color.jpg', alt: '청록·남색 테이프에 분홍·노랑 이를 단 비슬론 지퍼' },
  nylon: { src: nylon, pub: '/images/nylon.jpg', alt: '파랑·검정 테이프의 나일론 코일 지퍼' },
  conceal: { src: conceal, pub: '/images/conceal.jpg', alt: '겉에서 이가 보이지 않는 남색·초록 콘실 지퍼' },
  waterproof: { src: waterproof, pub: '/images/waterproof.jpg', alt: '물방울이 맺힌 검정·빨강 방수 지퍼' },
  sliders: { src: slidersFinishes, pub: '/images/sliders-finishes.jpg', alt: '골드·실버·블랙 등 여러 마감의 메탈 슬라이더' },
  pullerRubber: { src: pullerRubber, pub: '/images/puller-rubber.jpg', alt: '브랜드 로고가 들어간 러버·테이프 손잡이' },
  pullerLeather: { src: pullerLeather, pub: '/images/puller-leather.jpg', alt: '갈색·검정·카키·남색 가죽 손잡이' },
  pullerCord: { src: pullerCord, pub: '/images/puller-cord.jpg', alt: '파란 테이프에 달린 여러 가지 끈 손잡이' },
  // 아래는 갤러리(제품 화면)에만 쓰는 사진
  pullersAssorted: { src: pullersAssorted, pub: '/images/pullers-assorted.jpg', alt: '삼각·사각 러버 손잡이와 메탈 슬라이더를 늘어놓은 모습' },
  metalVislonTapes: { src: metalVislonTapes, pub: '/images/metal-vislon-tapes.jpg', alt: '남색·카키·베이지 테이프의 메탈 지퍼와 파란 비슬론 지퍼, 건메탈 슬라이더' },
  vislonWaterproof: { src: vislonWaterproof, pub: '/images/vislon-waterproof.jpg', alt: '물방울이 맺힌 검정 코팅 테이프의 비슬론 지퍼와 메탈 슬라이더' },
  metalBlackSet: { src: metalBlackSet, pub: '/images/metal-black-set.jpg', alt: '검정 테이프에 골드·실버·건메탈 이를 단 메탈 지퍼 여러 줄' },
  coilBlackLogo: { src: coilBlackLogo, pub: '/images/coil-black-logo.jpg', alt: '빨간 선이 들어간 검정 테이프 지퍼와 로고가 새겨진 러버 손잡이' },
  metalGrayBronze: { src: metalGrayBronze, pub: '/images/metal-gray-bronze.jpg', alt: '회색 테이프에 브론즈 메탈 이와 검정 슬라이더' },
  metalBlackSilver: { src: metalBlackSilver, pub: '/images/metal-black-silver.jpg', alt: '검정 테이프에 실버 메탈 이와 로고가 새겨진 슬라이더' },
} satisfies Record<string, Photo>

// 맞춤 제작에서 고른 종류의 실물 예시
export const KIND_PHOTOS: Record<'metal' | 'vislon' | 'coil' | 'conceal' | 'water', Photo> = {
  metal: PHOTOS.metal,
  vislon: PHOTOS.vislon,
  coil: PHOTOS.nylon,
  conceal: PHOTOS.conceal,
  water: PHOTOS.waterproof,
}

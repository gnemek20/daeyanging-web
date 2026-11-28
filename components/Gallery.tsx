'use client'

import Image from 'next/image'
import Link from 'next/link'
import { useRef, useState } from 'react'
import { GALLERY, GALLERY_TAGS, tagLabel, type GalleryTag } from '@/lib/gallery'

// 제품 화면의 사진 갤러리: 종류별로 걸러 보고, 누르면 크게(앞뒤 넘기기 · 화살표 키 · 밀어 넘기기).
// 마우스가 있는 화면에서는 사진에 올리면 연한 막과 함께 "이런 지퍼 문의하기 · 자세히 보기"가 뜬다.
// 크게 보기는 <dialog> 의 모달이라 Esc 로 닫히고, 닫으면 누른 사진으로 초점이 돌아간다.
//
// 사진 두 벌(lib/photos.ts):
// - 목록 칸: 검색용 사진(연한 워터마크 + QR)을 고정 주소(/images/…) 그대로 싣는다. Google 은 페이지에 처음부터 있는
//   사진만 모으므로, 이미지 검색에 걸리는 것은 이 사진들이다.
// - 크게 보기: 깨끗한 사진(오른쪽 아래 작은 표시). 눌러야 열려 검색이 모으지 않고, 주소도 robots.txt 로 막혀 있다.
//   서버에서 다시 변환하지 않고(unoptimized) 미리 만든 파일을 바로 받으며, 앞뒤 사진을 미리 받아 두어 넘김이 바로 된다.
//   넘길 때는 같은 <img> 의 주소만 바꾸고, 다음 사진이 그릴 준비(decode)가 된 뒤에 바꿔 끼운다 — 사진을 새로 만들면
//   다 받기 전까지 흐린 미리보기(회색 틀)가 잠깐 비치기 때문.

type Filter = 'all' | GalleryTag

// "이런 지퍼 문의하기": 상담 문의 폼에 이 사진이 참고 제품으로 붙는다(components/ContactForm.tsx)
const askHref = (id: string) => `/contact?ref=${encodeURIComponent(id)}`

// 크게 보기 사진을 미리 받아 그릴 준비까지 해 둔다(한 번 받은 주소는 다시 받지 않는다). 준비가 끝나면 풀리는 약속을 돌려준다
const warmed = new Map<string, Promise<void>>()
const warm = (src: string) => {
  let ready = warmed.get(src)
  if (!ready) {
    const img = new window.Image()
    img.src = src
    ready = img.decode().catch(() => {})
    warmed.set(src, ready)
  }
  return ready
}
// 준비를 기다리되 너무 오래(네트워크가 느릴 때) 붙잡지는 않는다
const readyOrSoon = (src: string) => Promise.race([warm(src), new Promise<void>((r) => setTimeout(r, 400))])

const Gallery = () => {
  const [filter, setFilter] = useState<Filter>('all')
  const [open, setOpen] = useState(0)
  const dlg = useRef<HTMLDialogElement>(null)
  const closeBtn = useRef<HTMLButtonElement>(null)
  const swipe = useRef<number | null>(null)
  const byPointer = useRef(false) // 마우스·손가락으로 열었는지(닫을 때 사진에 초점 테두리를 남기지 않게)
  const target = useRef(0) // 넘기기로 한 사진(준비를 기다리는 동안 여러 번 눌러도 차례대로 넘어가게)

  const items = filter === 'all' ? GALLERY : GALLERY.filter((g) => g.tags.includes(filter))
  const cur = items[Math.min(open, items.length - 1)]
  // 지금 사진 앞뒤 두 장씩 미리
  const warmAround = (i: number) => {
    for (const d of [1, -1, 2, -2]) warm(items[(i + d + items.length) % items.length].photo.src.src)
  }
  const go = (d: number) => {
    const next = (Math.min(target.current, items.length - 1) + d + items.length) % items.length
    target.current = next
    warmAround(next)
    readyOrSoon(items[next].photo.src.src).then(() => {
      if (target.current === next) setOpen(next)
    })
  }

  const show = (i: number, e?: React.MouseEvent) => {
    byPointer.current = (e?.detail ?? 0) > 0 // 키보드(Enter·Space)로 누르면 0
    target.current = i
    setOpen(i)
    warm(items[i].photo.src.src)
    warmAround(i)
    dlg.current?.showModal()
    // 처음 초점은 닫기 단추(맨 앞 링크 '문의하기'에 초점 테두리가 생기지 않게)
    closeBtn.current?.focus()
  }

  return (
    <section className="sec gal" id="gallery" aria-labelledby="gallery-h">
      <div className="wrap">
        <h2 className="h2" id="gallery-h">
          다양한 지퍼를
          <br />
          자유롭게.
        </h2>

        <div className="seg2 gal__seg" role="radiogroup" aria-label="종류">
          {(['all', ...GALLERY_TAGS.map((t) => t.id)] as Filter[]).map((t) => (
            <label key={t} className="seg2__btn">
              <input
                type="radio"
                name="gal-filter"
                value={t}
                checked={filter === t}
                onChange={() => {
                  setFilter(t)
                  setOpen(0)
                  target.current = 0
                }}
              />
              {t === 'all' ? '전체' : tagLabel(t)}
            </label>
          ))}
        </div>

        <ul className="gal__grid">
          {items.map((g, i) => (
            <li key={g.id} className="gal__item" data-tall={g.tall || undefined}>
              <div className="gal__tile" onPointerEnter={() => warm(g.photo.src.src)}>
                {/* eslint-disable-next-line @next/next/no-img-element -- 검색용 사진은 변환 없이 고정 주소 그대로(이미지 검색 색인용) */}
                <img
                  src={g.photo.pub}
                  srcSet={`${g.photo.pub.replace('/images/', '/images/640/')} 640w, ${g.photo.pub} ${g.photo.src.width}w`}
                  sizes="(max-width: 640px) 50vw, (max-width: 1000px) 33vw, 340px"
                  alt={g.photo.alt}
                  width={g.photo.src.width}
                  height={g.photo.src.height}
                  loading={i < 8 ? 'eager' : 'lazy'}
                  decoding="async"
                  style={{ backgroundImage: `url(${g.photo.src.blurDataURL})` }}
                />
                <span className="gal__cap" aria-hidden="true">
                  {g.title}
                </span>
                {/* 사진 전체가 크게 보기 단추(휴대폰은 이것만). 마우스가 있는 화면은 올리면 아래 두 단추가 뜬다 */}
                <button type="button" className="gal__open" onClick={(e) => show(i, e)} aria-label={`${g.title} 크게 보기`} />
                <div className="gal__hover">
                  <Link href={askHref(g.id)} className="gal__act gal__act--ask">
                    이런 지퍼 문의하기 <span aria-hidden="true">→</span>
                  </Link>
                  <button type="button" className="gal__act" onClick={(e) => show(i, e)} tabIndex={-1}>
                    자세히 보기
                  </button>
                </div>
              </div>
            </li>
          ))}
        </ul>
      </div>

      <dialog
        ref={dlg}
        className="gal__dlg"
        aria-label="사진 크게 보기"
        onClick={(e) => {
          // 사진·버튼 밖(어두운 바탕)을 누르면 닫는다
          if (e.target === e.currentTarget) e.currentTarget.close()
        }}
        onClose={() => {
          // 닫으면 브라우저가 누른 사진으로 초점을 돌려준다. 마우스로 열었다면 그 초점을 풀어 테두리가 남지 않게
          if (byPointer.current) requestAnimationFrame(() => (document.activeElement as HTMLElement | null)?.blur())
        }}
        onKeyDown={(e) => {
          if (e.key === 'ArrowRight') go(1)
          else if (e.key === 'ArrowLeft') go(-1)
        }}
        onPointerDown={(e) => {
          swipe.current = e.pointerType === 'mouse' ? null : e.clientX
        }}
        onPointerUp={(e) => {
          if (swipe.current === null) return
          const dx = e.clientX - swipe.current
          swipe.current = null
          if (Math.abs(dx) > 50) go(dx < 0 ? 1 : -1)
        }}
      >
        {cur && (
          <figure className="gal__fig">
            <div className="gal__stage" onClick={(e) => e.target === e.currentTarget && dlg.current?.close()}>
              <Image src={cur.photo.src} alt={cur.photo.alt} unoptimized className="gal__big" />
            </div>
            <figcaption className="gal__info">
              <p className="gal__count" aria-live="polite">
                {Math.min(open, items.length - 1) + 1} / {items.length}
              </p>
              <p className="gal__title">{cur.title}</p>
              <p className="gal__kind">{cur.tags.map(tagLabel).join(' · ')}</p>
              <Link href={askHref(cur.id)} className="gal__cta">
                이런 지퍼 문의하기 <span aria-hidden="true">→</span>
              </Link>
            </figcaption>
          </figure>
        )}
        {items.length > 1 && (
          <>
            <button type="button" className="gal__nav gal__nav--prev" onClick={() => go(-1)} aria-label="이전 사진">
              <svg viewBox="0 0 24 24" aria-hidden="true">
                <path d="M15 5l-7 7 7 7" />
              </svg>
            </button>
            <button type="button" className="gal__nav gal__nav--next" onClick={() => go(1)} aria-label="다음 사진">
              <svg viewBox="0 0 24 24" aria-hidden="true">
                <path d="M9 5l7 7-7 7" />
              </svg>
            </button>
          </>
        )}
        <button ref={closeBtn} type="button" className="gal__close" onClick={() => dlg.current?.close()} aria-label="닫기">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M6 6l12 12M18 6L6 18" />
          </svg>
        </button>
      </dialog>
    </section>
  )
}

export default Gallery

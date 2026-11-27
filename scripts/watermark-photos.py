"""제품 사진 워터마크 만들기.

깨끗한 원본(워터마크 없음)은 저장소에 두지 않는다 — 비공개 저장소 daeyanging-legacy 의
site-photos-original/ 에 있다. 원본 폴더와 Pretendard 글꼴 폴더를 받아 두 가지를 만든다.

  public/images/<이름>.jpg  검색엔진·외부 공유용. 사진 전체에 연한 어두운 막 + 가운데 큰 흰 글씨 "대양ING"
                            + 그 아래 작은 "daeyanging.com". 주소가 그대로라 이미 색인된 사진도 이 모습으로 바뀐다.
  assets/photos/<이름>.jpg  사이트 화면용. 깨끗한 사진 + 오른쪽 아래 작은 "대양ING · daeyanging.com" 표시.
                            공개 폴더 밖이라 고정 주소가 없고, 실리는 주소(/_next/…)는 robots.txt 로 검색에서 뺀다.

실행:  python scripts/watermark-photos.py <원본 폴더> <글꼴 폴더(Pretendard-ExtraBold.otf · -SemiBold.otf)>
글꼴: https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/public/static/ (OFL)
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1])
FONTS = Path(sys.argv[2])
TITLE = '대양ING'
URL = 'daeyanging.com'


def font(weight: str, size: float) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / f'Pretendard-{weight}.otf'), max(8, round(size)))


def spaced(draw: ImageDraw.ImageDraw, xy, text, f, fill, tracking=0.0):
    """자간을 조금 벌려 한 글자씩 쓴다(tracking: 글자 크기 대비)."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=f, fill=fill)
        x += draw.textlength(ch, font=f) + f.size * tracking


def width(draw, text, f, tracking=0.0):
    return sum(draw.textlength(ch, font=f) for ch in text) + f.size * tracking * (len(text) - 1)


def masked(im: Image.Image) -> Image.Image:
    """검색엔진용: 연한 막 + 가운데 큰 글씨."""
    W, H = im.size
    base = im.convert('RGBA')
    # 연한 어두운 막(전체 30%) + 글씨 둘레만 조금 더(가운데로 갈수록 +14%) — 제품은 보이고 글씨는 또렷하게
    veil = Image.new('L', (W, H), 0)
    vd = ImageDraw.Draw(veil)
    vd.ellipse((W * 0.18, H * 0.30, W * 0.82, H * 0.70), fill=255)
    veil = veil.filter(ImageFilter.GaussianBlur(min(W, H) * 0.12))
    alpha = veil.point(lambda v: round(255 * (0.30 + 0.14 * v / 255)))
    shade = Image.new('RGBA', (W, H), (12, 14, 18, 0))
    shade.putalpha(alpha)
    out = Image.alpha_composite(base, shade)

    ts = W * (0.095 if W >= H else 0.14)
    ft = font('ExtraBold', ts)
    fu = font('SemiBold', ts * 0.30)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    tw = width(d, TITLE, ft, -0.01)
    uw = width(d, URL, fu, 0.06)
    t_box = d.textbbox((0, 0), TITLE, font=ft)
    u_box = d.textbbox((0, 0), URL, font=fu)
    th = t_box[3] - t_box[1]
    uh = u_box[3] - u_box[1]
    gap = ts * 0.24
    top = (H - (th + gap + uh)) / 2
    tx, ty = (W - tw) / 2, top - t_box[1]
    ux, uy = (W - uw) / 2, top + th + gap - u_box[1]
    spaced(d, (tx, ty), TITLE, ft, (255, 255, 255, 255), -0.01)
    spaced(d, (ux, uy), URL, fu, (255, 255, 255, 235), 0.06)
    # 글씨 뒤 부드러운 그림자(밝은 사진에서도 또렷하게)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh.putalpha(layer.getchannel('A').point(lambda v: v * 0.55).filter(ImageFilter.GaussianBlur(ts * 0.07)))
    out = Image.alpha_composite(out, sh)
    out = Image.alpha_composite(out, layer)
    return out.convert('RGB')


def corner(im: Image.Image) -> Image.Image:
    """사이트 화면용: 오른쪽 아래 작은 표시(반투명 검정 알약 + 흰 글씨)."""
    W, H = im.size
    base = im.convert('RGBA')
    s = max(W, H) * 0.0185  # 1280px 기준 약 24px
    ft = font('ExtraBold', s)
    fu = font('SemiBold', s * 0.74)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    tw = width(d, TITLE, ft)
    sep = s * 0.55
    uw = width(d, URL, fu, 0.02)
    t_box = d.textbbox((0, 0), TITLE, font=ft)
    padx, pady = s * 0.75, s * 0.42
    h = (t_box[3] - t_box[1]) + pady * 2
    w = tw + sep * 2 + uw + padx * 2
    m = max(W, H) * 0.018
    x1, y1 = W - m, H - m
    x0, y0 = x1 - w, y1 - h
    d.rounded_rectangle((x0, y0, x1, y1), radius=h / 2, fill=(10, 12, 16, 120))
    cy = (y0 + y1) / 2
    spaced(d, (x0 + padx, cy - (t_box[1] + t_box[3]) / 2), TITLE, ft, (255, 255, 255, 240))
    dot_x = x0 + padx + tw + sep
    r = s * 0.09
    d.ellipse((dot_x - r, cy - r, dot_x + r, cy + r), fill=(255, 255, 255, 170))
    u_box = d.textbbox((0, 0), URL, font=fu)
    spaced(d, (dot_x + sep, cy - (u_box[1] + u_box[3]) / 2), URL, fu, (255, 255, 255, 215), 0.02)
    return Image.alpha_composite(base, layer).convert('RGB')


# 사진 파일 안의 저작권 정보(XMP · EXIF): 사진만 따로 돌아다녀도 누가 찍었고 어디로 문의하는지 남는다.
# Google 이미지 검색은 이 값(제작자 · 크레딧 · 저작권 · 라이선스 문의 주소)을 사진 옆에 보여 준다.
XMP = """<?xpacket begin="﻿" id="W5M0MpCehiHzreSzNTczkc9d"?>
<x:xmpmeta xmlns:x="adobe:ns:meta/">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about=""
    xmlns:dc="http://purl.org/dc/elements/1.1/"
    xmlns:photoshop="http://ns.adobe.com/photoshop/1.0/"
    xmlns:xmpRights="http://ns.adobe.com/xap/1.0/rights/"
    xmlns:plus="http://ns.useplus.org/ldf/xmp/1.0/"
    photoshop:Credit="대양ING (daeyanging.com)"
    xmpRights:Marked="True"
    xmpRights:WebStatement="https://daeyanging.com/contact">
   <dc:creator><rdf:Seq><rdf:li>대양ING</rdf:li></rdf:Seq></dc:creator>
   <dc:rights><rdf:Alt><rdf:li xml:lang="x-default">© 대양ING. 대양ING 이 직접 만든 제품 사진입니다. 이런 지퍼 제작 문의: https://daeyanging.com/contact</rdf:li></rdf:Alt></dc:rights>
   <plus:Licensor><rdf:Seq><rdf:li rdf:parseType="Resource"><plus:LicensorName>대양ING</plus:LicensorName><plus:LicensorURL>https://daeyanging.com/contact</plus:LicensorURL></rdf:li></rdf:Seq></plus:Licensor>
  </rdf:Description>
 </rdf:RDF>
</x:xmpmeta>
<?xpacket end="w"?>""".encode('utf-8')


def save(im: Image.Image, path: Path, quality: int) -> None:
    exif = Image.Exif()
    exif[0x013B] = 'DAEYANG ING (daeyanging.com)'  # Artist
    exif[0x8298] = '(c) DAEYANG ING - daeyanging.com/contact'  # Copyright
    exif[0x010E] = 'DAEYANG ING zipper product photo - https://daeyanging.com'  # ImageDescription
    im.save(path, 'JPEG', quality=quality, optimize=True, progressive=True, exif=exif, xmp=XMP)


def main() -> None:
    pub = ROOT / 'public' / 'images'
    site = ROOT / 'assets' / 'photos'
    pub.mkdir(parents=True, exist_ok=True)
    site.mkdir(parents=True, exist_ok=True)
    files = sorted(SRC.glob('*.jpg'))
    if not files:
        raise SystemExit(f'원본 사진이 없습니다: {SRC}')
    for f in files:
        im = Image.open(f).convert('RGB')
        save(masked(im), pub / f.name, 88)
        save(corner(im), site / f.name, 92)
        print(f.name, im.size)


if __name__ == '__main__':
    main()

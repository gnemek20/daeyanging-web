"""제품 사진 워터마크 만들기.

깨끗한 원본(워터마크 없음)은 저장소에 두지 않는다 — 비공개 저장소 daeyanging-legacy 의
site-photos-original/ 에 있다. 원본 폴더와 Pretendard 글꼴 폴더를 받아 두 가지를 만든다.

  public/images/<이름>.jpg       제품 목록 · 검색용. 아주 연한 막 + 가운데 반투명 "대양ING / daeyanging.com"
  public/images/640/<이름>.jpg   (같은 사진의 640px 판, 목록 칸이 작을 때)
                                 + 왼쪽 아래 맞춤 QR(가운데 DY 로고, 반투명 유리 카드) → daeyanging.com/q/<사진 id>
                                 (= 그 제품이 참고 제품으로 붙은 문의 폼). 고정 주소라 검색에 그대로 걸린다.
  assets/photos/<이름>.jpg       자세히 보기용. 깨끗한 사진 + 오른쪽 아래 작은 "대양ING · daeyanging.com".
                                 공개 폴더 밖이라 /_next/… 주소로만 실리고, 그 주소는 robots.txt 로 검색에서 뺀다.

실행:  pip install pillow segno
       python scripts/watermark-photos.py <원본 폴더> <글꼴 폴더(Pretendard-ExtraBold · -SemiBold .otf)>
글꼴: https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/public/static/ (OFL)
QR 가운데 로고: scripts/qr-logo.png (lib/logo.ts 의 DY 로고를 남색으로 그린 것)
"""

import sys
from pathlib import Path

import segno
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageStat

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1])
FONTS = Path(sys.argv[2])
LOGO = Image.open(ROOT / 'scripts' / 'qr-logo.png').convert('RGBA')
TITLE = '대양ING'
TAGLINE = '지퍼, 의류 부자재 제조'  # "대양ING" 위의 작은 부가 글씨(무엇을 하는 회사인지)
URL = 'daeyanging.com'
NAVY = (38, 54, 122)

# 파일 → 제품 화면 사진 id(lib/gallery.ts). QR 은 daeyanging.com/q/<id> → 그 제품을 참고 제품으로 단 문의 폼
REF = {
    'company-metal-zippers.jpg': 'metal-beige',
    'vislon-color.jpg': 'vislon-color',
    'pullers-assorted.jpg': 'pullers',
    'metal-vislon-tapes.jpg': 'metal-vislon',
    'nylon.jpg': 'nylon',
    'waterproof.jpg': 'water',
    'metal-antique.jpg': 'metal-antique',
    'tape-print.jpg': 'print',
    'conceal.jpg': 'conceal',
    'metal-black-set.jpg': 'metal-black-set',
    'sliders-finishes.jpg': 'sliders',
    'vislon-waterproof.jpg': 'vislon-water',
    'metal-tapes.jpg': 'metal-tapes',
    'puller-leather.jpg': 'leather',
    'metal-gray-bronze.jpg': 'metal-bronze',
    'puller-rubber.jpg': 'rubber',
    'coil-black-logo.jpg': 'coil-logo',
    'metal-black-silver.jpg': 'metal-silver',
    'puller-cord.jpg': 'cord',
}

# 모든 사진을 긴 변 1280px 로 맞추고(1920px 로 키워 둔 3장 포함), 글씨 · QR 은 사진과 상관없이 같은 px 로 고정한다
# — 넘겨 볼 때 크기가 달라 보이지 않게. 값은 사진 대부분(1280×853)에 쓰던 크기.
LONG_SIDE = 1280
VEIL = 0.10  # 가운데 워터마크 뒤 막 10%
# 글씨 불투명도는 사진마다 65~75%: 글자 뒤가 깔끔하면 옅게, 검은 지퍼가 겹겹이 깔리는 등 복잡하거나 밝으면 진하게
# (text_alpha). 깔끔한 사진(예: metal-antique)이 약 70%가 되도록 맞춘 값.
ALPHA_MIN, ALPHA_MAX = 0.65, 0.75
TITLE_PX = 64  # 가운데 "대양ING"(주소는 이것의 0.34 ≈ 22px)
QR_PX, QR_MARGIN = 154, 26  # 왼쪽 아래 QR 카드 크기 · 가장자리 여백
MARK_PX, MARK_MARGIN = 24, 23  # 자세히 보기용 오른쪽 아래 표시의 글씨 · 여백


def font(weight: str, size: float) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / f'Pretendard-{weight}.otf'), max(8, round(size)))


def spaced(draw: ImageDraw.ImageDraw, xy, text, f, fill, tracking=0.0):
    """자간을 조금 조절해 한 글자씩 쓴다(tracking: 글자 크기 대비)."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=f, fill=fill)
        x += draw.textlength(ch, font=f) + f.size * tracking


def width(draw, text, f, tracking=0.0):
    return sum(draw.textlength(ch, font=f) for ch in text) + f.size * tracking * (len(text) - 1)


def text_alpha(bg: Image.Image, glyphs: Image.Image) -> float:
    """글자 바로 뒤(글자 자리를 조금 넓힌 곳)의 배경을 재서 글씨 불투명도를 ALPHA_MIN~ALPHA_MAX 로 정한다.
    - 복잡함: 테두리(명암이 바뀌는 곳) 평균. 검은 지퍼 · 이빨이 겹겹이 깔리면 크다(15 → 옅게, 60 → 가장 진하게)
    - 밝기: 흰 글씨는 밝은 배경에서 덜 보인다(평균 밝기 100 → 0, 180 → 최대의 70%)"""
    area = glyphs.filter(ImageFilter.MaxFilter(9)).point(lambda v: 255 if v > 0 else 0)
    lum = bg.convert('L')
    edge = ImageStat.Stat(lum.filter(ImageFilter.FIND_EDGES), area).mean[0]
    bright = ImageStat.Stat(lum, area).mean[0]
    clip = lambda v: max(0.0, min(1.0, v))
    score = max(clip((edge - 15) / 45), 0.7 * clip((bright - 100) / 80))
    return ALPHA_MIN + (ALPHA_MAX - ALPHA_MIN) * score


def centre_mark(im: Image.Image) -> Image.Image:
    """아주 연한 막 + 가운데 반투명 "지퍼, 의류 부자재 제조 / 대양ING / daeyanging.com"(옅은 그림자로 밝은 사진에서도)."""
    W, H = im.size
    out = Image.alpha_composite(im.convert('RGBA'), Image.new('RGBA', (W, H), (12, 14, 18, round(255 * VEIL))))
    ts = TITLE_PX
    ft, fu, fg = font('ExtraBold', ts), font('SemiBold', ts * 0.34), font('Bold', ts * 0.3)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    tb, ub, gb = d.textbbox((0, 0), TITLE, font=ft), d.textbbox((0, 0), URL, font=fu), d.textbbox((0, 0), TAGLINE, font=fg)
    th, uh, gh = tb[3] - tb[1], ub[3] - ub[1], gb[3] - gb[1]
    gap = ts * 0.26
    gap_top = ts * 0.24
    top = (H - (gh + gap_top + th + gap + uh)) / 2
    y = top + gh + gap_top

    def write(dr, a):
        spaced(dr, ((W - width(dr, TAGLINE, fg, 0.04)) / 2, top - gb[1]), TAGLINE, fg, (255, 255, 255, a), 0.04)
        spaced(dr, ((W - width(dr, TITLE, ft, -0.01)) / 2, y - tb[1]), TITLE, ft, (255, 255, 255, a), -0.01)
        spaced(dr, ((W - width(dr, URL, fu, 0.06)) / 2, y + th + gap - ub[1]), URL, fu, (255, 255, 255, a), 0.06)

    write(d, 255)  # 먼저 글자 자리만 그려 뒤 배경을 잰다
    a = round(255 * text_alpha(out, layer.getchannel('A')))
    centre_mark.alpha = a / 255  # 실행 기록용
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    write(ImageDraw.Draw(layer), a)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh.putalpha(layer.getchannel('A').point(lambda v: v * 0.35).filter(ImageFilter.GaussianBlur(ts * 0.08)))
    return Image.alpha_composite(Image.alpha_composite(out, sh), layer)


def qr_layer(url: str, px: int) -> Image.Image:
    """맞춤 QR(투명 바탕): 이웃 칸이 이어지는 모양에 모서리만 살짝 둥글게, 둥근 위치 표시, 가운데 DY 로고.
    가장 강한 오류 보정(H, 약 30%까지 복구)이라 가운데를 비워 로고를 넣어도 읽힌다. px = 바깥 여백 포함 폭"""
    q = segno.make(url, error='h', boost_error=False)
    m = [[bool(v) for v in row] for row in q.matrix]
    n = len(m)
    S = 24  # 한 칸을 크게 그린 뒤 줄인다
    quiet = 2
    size = (n + quiet * 2) * S
    finders = [(0, 0), (0, n - 7), (n - 7, 0)]
    lo, hi = n // 2 - 4, n // 2 + 4  # 가운데 9×9 칸은 비우고 로고

    def skip(r, c):
        return any(fr <= r < fr + 7 and fc <= c < fc + 7 for fr, fc in finders) or (lo <= r <= hi and lo <= c <= hi)

    mask = Image.new('L', (size, size), 0)
    d = ImageDraw.Draw(mask)
    for r in range(n):
        for c in range(n):
            if m[r][c] and not skip(r, c):
                x, y = (c + quiet) * S, (r + quiet) * S
                d.rectangle((x, y, x + S - 1, y + S - 1), fill=255)
    # 이어진 칸은 그대로 이어지고 바깥 모서리만 살짝 둥글게(흐렸다가 다시 자른다)
    mask = mask.filter(ImageFilter.GaussianBlur(S * 0.22)).point(lambda v: 255 if v >= 128 else 0)
    d = ImageDraw.Draw(mask)
    for fr, fc in finders:
        x, y = (fc + quiet) * S, (fr + quiet) * S
        d.rounded_rectangle((x, y, x + 7 * S, y + 7 * S), radius=S * 1.6, fill=255)
        d.rounded_rectangle((x + S, y + S, x + 6 * S, y + 6 * S), radius=S * 1.0, fill=0)
        d.rounded_rectangle((x + 2 * S, y + 2 * S, x + 5 * S, y + 5 * S), radius=S * 0.7, fill=255)
    out = Image.new('RGBA', (size, size), NAVY + (0,))
    out.putalpha(mask)
    # 가운데 로고(흰 둥근 칸 위)
    x0 = (lo + quiet) * S
    w = (hi - lo + 1) * S
    pad = S * 0.5
    ImageDraw.Draw(out).rounded_rectangle((x0 + pad, x0 + pad, x0 + w - pad, x0 + w - pad), radius=S * 1.2, fill=(255, 255, 255, 235))
    logo = LOGO.copy()
    logo.thumbnail((round(w * 0.74), round(w * 0.74)), Image.LANCZOS)
    out.alpha_composite(logo, (round(x0 + (w - logo.width) / 2), round(x0 + (w - logo.height) / 2)))
    return out.resize((px, px), Image.LANCZOS)


def with_qr(im: Image.Image, url: str) -> Image.Image:
    """왼쪽 아래에 QR: 뒤 사진을 흐리게 비추는 반투명 흰 유리 카드 위에."""
    W, H = im.size
    px, m = QR_PX, QR_MARGIN
    box = (m, H - m - px, m + px, H - m)
    r = round(px * 0.11)
    round_mask = Image.new('L', (px, px), 0)
    ImageDraw.Draw(round_mask).rounded_rectangle((0, 0, px - 1, px - 1), radius=r, fill=255)
    # 카드 그림자
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 70), (box[0], box[1] + max(2, px // 60)), round_mask)
    out = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(px * 0.04)))
    # 유리: 뒤 사진을 흐리게 + 흰색 74%
    glass = out.crop(box).filter(ImageFilter.GaussianBlur(px * 0.06))
    glass = Image.alpha_composite(glass, Image.new('RGBA', (px, px), (255, 255, 255, 189)))
    edge = Image.new('RGBA', (px, px), (0, 0, 0, 0))
    ImageDraw.Draw(edge).rounded_rectangle((0, 0, px - 1, px - 1), radius=r, outline=(255, 255, 255, 150), width=max(1, px // 110))
    glass = Image.alpha_composite(glass, edge)
    glass.alpha_composite(qr_layer(url, px))
    out.paste(glass, box[:2], round_mask)
    return out


def corner(im: Image.Image) -> Image.Image:
    """자세히 보기용: 오른쪽 아래 작은 표시(반투명 검정 알약 + 흰 글씨)."""
    W, H = im.size
    base = im.convert('RGBA')
    s = MARK_PX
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
    m = MARK_MARGIN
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
    im.convert('RGB').save(path, 'JPEG', quality=quality, optimize=True, progressive=True, exif=exif, xmp=XMP)


def main() -> None:
    pub = ROOT / 'public' / 'images'
    small = pub / '640'
    site = ROOT / 'assets' / 'photos'
    for d in (pub, small, site):
        d.mkdir(parents=True, exist_ok=True)
    files = sorted(SRC.glob('*.jpg'))
    if not files:
        raise SystemExit(f'원본 사진이 없습니다: {SRC}')
    for f in files:
        im = Image.open(f).convert('RGB')
        if max(im.size) != LONG_SIDE:
            k = LONG_SIDE / max(im.size)
            im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        listed = with_qr(centre_mark(im), f'https://daeyanging.com/q/{REF[f.name]}')
        save(listed, pub / f.name, 88)
        w, h = listed.size
        save(listed.resize((640, round(640 * h / w)), Image.LANCZOS), small / f.name, 86)  # 늘 폭 640
        save(corner(im), site / f.name, 90)
        print(f.name, im.size, REF[f.name], f'글씨 {centre_mark.alpha:.0%}')


if __name__ == '__main__':
    main()

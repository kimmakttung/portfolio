"""Draw the five menu screens set into the round table (3d/textures/panel_*.jpg).

    npm install pretendard        # the font, SIL Open Font License
    PRETENDARD=node_modules/pretendard/dist/public/static python 3d/blender/panels.py
"""
import math
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "textures"
FONTS = Path(os.environ["PRETENDARD"])
WIDE, TALL, S = 1024, 340, 2            # final size and supersampling
INK, SOFT, FAINT = (238, 244, 250), (158, 176, 194), (62, 76, 92)
NAV = ["이야기", "CLARIO", "YORIMICHI", "제주신화", "연결"]
# title, one line, chips, accent (one colour per case)
PAGES = [
    ("기획자 이야기", "사람, 문화, 브랜드를 연결하는 김도현", ["부산외국어대학교", "한일문화콘텐츠전공", "JLPT N1"], (214, 48, 58)),
    ("CLARIO", "여러 언어로 보는 대학 생활 안내 사이트", ["청해진 연수 결과물", "2026.12.18 발표 완료"], (92, 170, 232)),
    ("YORIMICHI", "남는 시간과 기분에 맞춘 여행지 추천", ["해커톤 최우수상", "팀 작품"], (240, 162, 84)),
    ("제주신화 IP 기획", "심방이 주인공인 2.5D 픽셀 액션 게임", ["제주 신화", "게임 기획"], (98, 190, 150)),
    ("새로운 연결", "함께할 다음 이야기를 기다립니다", ["GitHub", "연락하기"], (190, 160, 226)),
]


def font(weight, size):
    return ImageFont.truetype(str(FONTS / f"Pretendard-{weight}.otf"), size * S)


def art(draw, page, accent):
    """A small emblem for each section, in the right-hand preview window."""
    x0, y0, x1, y1 = (v * S for v in (668, 74, 984, 300))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    draw.rounded_rectangle((x0, y0, x1, y1), 12 * S, fill=(20, 28, 38), outline=FAINT, width=S)

    def dot(x, y, r, **kw):
        draw.ellipse((cx + (x - r) * S, cy + (y - r) * S, cx + (x + r) * S, cy + (y + r) * S), **kw)
    if page == 0:                       # three overlapping circles: people, culture, brand
        for k in range(3):
            a = math.radians(-90 + 120 * k)
            dot(34 * math.cos(a), 34 * math.sin(a) + 6, 46, outline=SOFT if k else INK, width=2 * S)
        dot(0, 6, 8, fill=accent)
    elif page == 1:                     # speech bubbles
        for x, y, w, colour in ((-92, -66, 104, SOFT), (-6, -26, 104, accent), (-70, 18, 96, INK)):
            box = [cx + x * S, cy + y * S, cx + (x + w) * S, cy + (y + 40) * S]
            draw.rounded_rectangle(box, 14 * S, outline=colour, width=2 * S)
            for k in range(3):
                dot(x + w / 2 - 16 + k * 16, y + 20, 3, fill=colour)
    elif page == 2:                     # a detour from the straight road, ending at a lantern
        draw.line([(cx - 130 * S, cy + 60 * S), (cx + 130 * S, cy + 60 * S)], fill=FAINT, width=3 * S)
        path = [(cx + (-110 + 2.0 * t) * S, cy + (60 - 88 * math.sin(math.pi * t / 200) ** 2) * S)
                for t in range(0, 101, 2)]
        draw.line(path, fill=INK, width=3 * S, joint="curve")
        dot(-10, -44, 20, fill=accent)
        draw.line([(cx - 10 * S, cy - 78 * S), (cx - 10 * S, cy - 64 * S)], fill=SOFT, width=2 * S)
    elif page == 3:                     # Hallasan in pixel steps, with the wind
        for k, w in enumerate((36, 70, 104, 144, 190, 240)):
            y = -40 + k * 18
            draw.rectangle((cx - w / 2 * S, cy + y * S, cx + w / 2 * S, cy + (y + 17) * S),
                           fill=tuple(int(c * (.95 - k * .13)) for c in accent))
        for k in range(3):
            draw.line([(cx + (-120 + k * 26) * S, cy + (-78 + k * 13) * S),
                       (cx + (-10 + k * 40) * S, cy + (-78 + k * 13) * S)], fill=SOFT, width=2 * S)
    else:                               # nodes finding each other
        nodes = [(-100, 30), (-46, -50), (6, 18), (62, -44), (104, 40)]
        points = [(cx + x * S, cy + y * S) for x, y in nodes]
        draw.line(points, fill=SOFT, width=2 * S)
        for k, (x, y) in enumerate(nodes):
            dot(x, y, 13 if k == 2 else 8, fill=accent if k == 2 else INK)


def draw_page(page):
    title, line, chips, accent = PAGES[page]
    image = Image.new("RGB", (WIDE * S, TALL * S), (11, 16, 23))
    draw = ImageDraw.Draw(image)

    def text(x, y, words, weight, size, fill, anchor="ls"):
        draw.text((x * S, y * S), words, fill, font(weight, size), anchor)
        return draw.textlength(words, font(weight, size)) / S
    text(40, 44, "conect labo", "SemiBold", 21, INK)
    x = 984
    for k in reversed(range(5)):        # the site menu, current section lit
        width = draw.textlength(NAV[k], font("Medium", 18)) / S
        text(x, 44, NAV[k], "Medium", 18, INK if k == page else SOFT, "rs")
        if k == page:
            draw.rectangle(((x - width) * S, 53 * S, x * S, 56 * S), fill=accent)
        x -= width + 26
    text(40, 158, title, "Bold", 70, INK)
    text(42, 208, line, "Medium", 29, SOFT)
    x = 40
    for k, chip in enumerate(chips):
        width = draw.textlength(chip, font("SemiBold", 22)) / S + 34
        box = (x * S, 246 * S, (x + width) * S, 290 * S)
        draw.rounded_rectangle(box, 22 * S, fill=accent if k == 0 else (30, 40, 52))
        text(x + width / 2, 268, chip, "SemiBold", 22, (12, 16, 22) if k == 0 and page else INK, "mm")
        x += width + 12
    art(draw, page, accent)
    image.resize((WIDE, TALL), Image.LANCZOS).save(OUT / f"panel_{page + 1:02}.jpg", quality=92)


for number in range(len(PAGES)):
    draw_page(number)

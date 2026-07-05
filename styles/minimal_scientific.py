"""
Style: Minimal Scientific (референс: arxiv preprint / BMJ / Nature / Whoop-Levels technical report).
Pure white + Charcoal + IBM Plex Serif Regular/Bold. Никакой декоративщины.
Формат: 1080x1350 (portrait 4:5, IG feed max).

Не запускай этот файл напрямую - используй `python scripts/render.py --style minimal_scientific`.
"""
from PIL import Image, ImageDraw, ImageFont
import os

# Палитра
PAPER       = (0xFF, 0xFF, 0xFF)   # Paper White - основной фон
OFF_WHITE   = (0xFA, 0xFA, 0xF8)   # Off-White - вторичный фон карточек
CHARCOAL    = (0x1A, 0x1A, 0x1A)   # основной текст
SLATE       = (0x4A, 0x4A, 0x4A)   # вторичный текст
AMBER       = (0xB8, 0x86, 0x2F)   # редкий акцент
BORDER      = (0xE5, 0xE3, 0xDD)   # тонкие линии
LAB_GREEN   = (0x2F, 0x5A, 0x3F)   # значимые биомаркеры

W, H = 1080, 1350
PAD_X, PAD_Y = 88, 96

STYLE_NAME = "minimal_scientific"
DESCRIPTION = "Pure white + Charcoal + IBM Plex Serif. Референс arxiv/BMJ preprint - для нёрдовых научных разборов."


def _fonts_dir():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.abspath(os.path.join(here, "..", "assets", "fonts"))


def F(name, size, wght=None):
    f = ImageFont.truetype(os.path.join(_fonts_dir(), name), size)
    if wght is not None:
        try: f.set_variation_by_axes([100, wght])
        except Exception: pass
    return f


def PSerif(w, s):
    m = {
        "Light":       "IBMPlexSerif-Light.ttf",
        "Regular":     "IBMPlexSerif-Regular.ttf",
        "Italic":      "IBMPlexSerif-Italic.ttf",
        "LightItalic": "IBMPlexSerif-LightItalic.ttf",
        "Medium":      "IBMPlexSerif-Medium.ttf",
        "SemiBold":    "IBMPlexSerif-SemiBold.ttf",
        "Bold":        "IBMPlexSerif-Bold.ttf",
    }
    return F(m[w], s)


def PSans(w, s):
    return F("IBMPlexSans-VF.ttf", s, wght=w)


def PMono(w, s):
    m = {
        "Regular": "IBMPlexMono-Regular.ttf",
        "Medium":  "IBMPlexMono-Medium.ttf",
        "Bold":    "IBMPlexMono-Bold.ttf",
    }
    return F(m[w], s)


def _wrap(text, font, max_w, draw):
    out, cur = [], []
    for w in text.split():
        test = " ".join(cur + [w])
        bb = draw.textbbox((0, 0), test, font=font)
        if bb[2] - bb[0] > max_w and cur:
            out.append(" ".join(cur)); cur = [w]
        else:
            cur.append(w)
    if cur: out.append(" ".join(cur))
    return out


def _text_w(d, text, font):
    bb = d.textbbox((0, 0), text, font=font)
    return bb[2] - bb[0]


def _center_text(d, text, font, y, color, spacing=0):
    tw = _text_w(d, text, font)
    d.text(((W - tw) // 2, y), text, font=font, fill=color, spacing=spacing)


def _hline(d, x1, x2, y, color=BORDER, width=1):
    d.line([(x1, y), (x2, y)], fill=color, width=width)


def _vline(d, x, y1, y2, color=BORDER, width=1):
    d.line([(x, y1), (x, y2)], fill=color, width=width)


def _footer_signed(d, handle):
    """Handle внизу как «signed» подпись Mono."""
    _hline(d, PAD_X, W - PAD_X, H - 96, BORDER, 1)
    f = PMono("Regular", 20)
    tw = _text_w(d, handle, f)
    d.text((PAD_X, H - 76), handle, font=f, fill=SLATE, spacing=6)
    # right side: signed marker
    sig = "signed"
    f_s = PMono("Regular", 20)
    tw_s = _text_w(d, sig, f_s)
    d.text((W - PAD_X - tw_s, H - 76), sig, font=f_s, fill=SLATE, spacing=6)


def _meta_top(d, text="PREPRINT  v1.0  2026"):
    """Верхняя мета-строка над тонкой линией."""
    _hline(d, PAD_X, W - PAD_X, PAD_Y, BORDER, 1)
    f = PMono("Regular", 20)
    _center_text(d, text, f, PAD_Y + 22, SLATE, spacing=10)


# ---------------------------- COVER ----------------------------

def slide_cover(post, sl):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    _meta_top(d, "PREPRINT  v1.0  2026")

    # Eyebrow - как рубрика статьи, слева
    y = 220
    if sl.get("eyebrow"):
        f_eb = PMono("Medium", 22)
        d.text((PAD_X, y), sl["eyebrow"], font=f_eb, fill=CHARCOAL, spacing=12)
        y += 46
        # маленькая линия под eyebrow слева
        eb_w = _text_w(d, sl["eyebrow"], f_eb) + 12 * (len(sl["eyebrow"]) - 1)
        d.line([(PAD_X, y), (PAD_X + min(eb_w, 200), y)], fill=CHARCOAL, width=1)
        y += 40

    # Title - Serif Bold 60pt, по левому краю (как заголовок статьи)
    title = sl["title"]
    y_title = y + 20
    f_t = PSerif("Bold", 68)
    line_h = 84
    for line in title.split("\n"):
        d.text((PAD_X, y_title), line, font=f_t, fill=CHARCOAL)
        y_title += line_h
    y = y_title + 20

    # author line
    if sl.get("credit"):
        f_a = PSerif("Italic", 30)
        d.text((PAD_X, y), f"by {sl['credit']}", font=f_a, fill=SLATE)
        y += 60

    # Тонкая горизонтальная линия
    _hline(d, PAD_X, W - PAD_X, y + 20, BORDER, 1)

    # Abstract box - внизу
    box_x1, box_y1 = PAD_X, H - 340
    box_x2, box_y2 = W - PAD_X, H - 160
    d.rectangle([box_x1, box_y1, box_x2, box_y2], outline=BORDER, width=1)

    # Внутри бокса: caption Mono, потом одно предложение Serif Italic
    f_cap = PMono("Medium", 18)
    d.text((box_x1 + 24, box_y1 + 20), "ABSTRACT", font=f_cap, fill=SLATE, spacing=10)
    _hline(d, box_x1 + 24, box_x1 + 140, box_y1 + 50, BORDER, 1)

    abstract_text = "Разбор темы через призму актуальных данных, клинических рекомендаций и биомаркеров. Читается за 2 минуты."
    f_ab = PSerif("Regular", 22)
    lines = _wrap(abstract_text, f_ab, box_x2 - box_x1 - 48, d)
    ay = box_y1 + 70
    for L in lines:
        d.text((box_x1 + 24, ay), L, font=f_ab, fill=CHARCOAL)
        ay += 32

    _footer_signed(d, post["handle"])
    return img


# ---------------------------- QUOTE ----------------------------

def slide_quote(post, sl):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    _meta_top(d, "KEY FINDING  Section 2")

    # Section marker слева
    f_sec = PMono("Medium", 20)
    d.text((PAD_X, 200), "2.1  Observation", font=f_sec, fill=SLATE, spacing=6)
    _hline(d, PAD_X, PAD_X + 260, 234, BORDER, 1)

    # Тело цитаты - Serif Regular 40pt Charcoal, центрированно
    f_q = PSerif("Regular", 40)
    line_h = 60
    y = 340

    if sl.get("line1"):
        _center_text(d, sl["line1"], f_q, y, CHARCOAL); y += line_h
    if sl.get("line2"):
        _center_text(d, sl["line2"], f_q, y, CHARCOAL); y += line_h + 10

    if sl.get("highlight"):
        highlight = sl["highlight"]
        # wrap highlight если он длинный
        hlines = _wrap(highlight, f_q, W - 2*PAD_X - 40, d)
        for hl in hlines:
            tw = _text_w(d, hl, f_q)
            hx = (W - tw) // 2
            d.text((hx, y), hl, font=f_q, fill=CHARCOAL)
            # тонкая Amber линия снизу как underline
            d.line([(hx, y + line_h - 8), (hx + tw, y + line_h - 8)],
                   fill=AMBER, width=2)
            y += line_h

    if sl.get("line3"):
        # если line3 начинается с ", " или похожее - убрать лидирующую запятую-пробел
        l3 = sl["line3"].lstrip(", ").strip()
        if l3:
            _center_text(d, l3, f_q, y, CHARCOAL); y += line_h

    # Note справа снизу как footnote (Mono мелко)
    if sl.get("note"):
        f_n = PMono("Regular", 18)
        lines = _wrap(sl["note"], f_n, 480, d)
        ny = H - 340
        # маркер сноски
        d.text((W - PAD_X - 500, ny - 26), "* NOTE", font=PMono("Medium", 16),
               fill=SLATE, spacing=8)
        for L in lines:
            d.text((W - PAD_X - 500, ny), L, font=f_n, fill=SLATE)
            ny += 26

    # Footer как «*See Section 3 for details.» - Serif Italic Slate внизу, центрировано
    if sl.get("footer"):
        f_f = PSerif("Italic", 26)
        lines = _wrap(sl["footer"], f_f, W - 2*PAD_X - 100, d)
        fy = H - 190
        for L in lines:
            _center_text(d, L, f_f, fy, SLATE); fy += 36

    _footer_signed(d, post["handle"])
    return img


# ---------------------------- CONTENT ----------------------------

def slide_content(post, sl):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    _meta_top(d, "TABLE 1  Data Section")

    # Eyebrow как "Table 1." Mono Charcoal мелко
    y = 200
    if sl.get("eyebrow"):
        f_eb = PMono("Medium", 20)
        eb = f"Table 1.  {sl['eyebrow']}"
        d.text((PAD_X, y), eb, font=f_eb, fill=CHARCOAL, spacing=8)
        y += 36
        _hline(d, PAD_X, W - PAD_X, y, BORDER, 1)
        y += 30

    # Title - Serif Bold, крупно, по левому краю
    title = sl["title"]
    f_t = PSerif("Bold", 52)
    lines = _wrap(title, f_t, W - 2*PAD_X, d)
    line_h = 66
    for L in lines:
        d.text((PAD_X, y), L, font=f_t, fill=CHARCOAL); y += line_h
    y += 16

    # Body - Serif Regular с приятным line-height
    if sl.get("body"):
        f_b = PSerif("Regular", 24)
        lines = _wrap(sl["body"], f_b, W - 2*PAD_X, d)
        for L in lines:
            d.text((PAD_X, y), L, font=f_b, fill=SLATE); y += 36
        y += 30

    # Figure box - с тонкой Border рамкой
    if sl.get("stat_big"):
        box_top = max(y + 10, 720)
        box_bot = 1140
        box_x1, box_x2 = PAD_X, W - PAD_X
        d.rectangle([box_x1, box_top, box_x2, box_bot], outline=BORDER, width=1)

        # Figure label
        f_fig = PMono("Medium", 16)
        d.text((box_x1 + 24, box_top + 18), "FIGURE 1", font=f_fig,
               fill=SLATE, spacing=10)
        _hline(d, box_x1 + 24, box_x1 + 140, box_top + 44, BORDER, 1)

        # stat_top как caption Mono Slate сверху
        cy = box_top + 68
        if sl.get("stat_top"):
            f_top = PMono("Regular", 18)
            for L in sl["stat_top"].split("\n"):
                _center_text(d, L, f_top, cy, SLATE); cy += 26
            cy += 4

        # stat_big огромной цифрой Serif Bold Charcoal (уменьшил кегль чтобы влезал)
        f_big = PSerif("Bold", 96)
        big_text = sl["stat_big"]
        _center_text(d, big_text, f_big, cy, CHARCOAL)
        # выделяю фиксированный вертикальный слот под цифру (учитываю descender'ы кириллицы)
        cy += 140

        # stat_sub как caption Mono Slate снизу
        if sl.get("stat_sub"):
            f_sub = PMono("Regular", 18)
            for L in sl["stat_sub"].split("\n"):
                _center_text(d, L, f_sub, cy, SLATE); cy += 26

    # Footer Serif Italic Slate + footer_highlight Serif Bold Charcoal
    fy = 1160
    if sl.get("footer_line1"):
        f_f = PSerif("Italic", 20)
        lines = _wrap("Source: " + sl["footer_line1"], f_f, W - 2*PAD_X, d)
        for L in lines[:2]:
            d.text((PAD_X, fy), L, font=f_f, fill=SLATE); fy += 28
        fy += 6

    if sl.get("footer_highlight"):
        f_h = PSerif("Bold", 20)
        lines = _wrap(sl["footer_highlight"], f_h, W - 2*PAD_X, d)
        for L in lines[:1]:
            d.text((PAD_X, fy), L, font=f_h, fill=CHARCOAL); fy += 28

    _footer_signed(d, post["handle"])
    return img


# ---------------------------- CTA ----------------------------

def slide_cta(post, sl):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    _meta_top(d, "ACKNOWLEDGEMENTS")

    # Section header
    y = 240
    f_sec = PMono("Medium", 20)
    d.text((PAD_X, y), "Section 6", font=f_sec, fill=SLATE, spacing=8)
    y += 30
    _hline(d, PAD_X, W - PAD_X, y, BORDER, 1)
    y += 60

    # Title - Serif Regular 40pt Charcoal, по левому краю
    title = sl["title"]
    f_t = PSerif("Regular", 44)
    line_h = 60
    for line in title.split("\n"):
        d.text((PAD_X, y), line, font=f_t, fill=CHARCOAL); y += line_h
    y += 40

    # Body: "For more analyses like this, follow:"
    body_text = "For more analyses like this, follow:"
    f_b = PSerif("Regular", 24)
    d.text((PAD_X, y), body_text, font=f_b, fill=SLATE); y += 60

    # Handle - Mono Bold Charcoal с тонкой Amber линией снизу
    if sl.get("handle"):
        f_h = PMono("Bold", 34)
        handle = sl["handle"]
        d.text((PAD_X, y), handle, font=f_h, fill=CHARCOAL, spacing=4)
        hw = _text_w(d, handle, f_h) + 4 * (len(handle) - 1)
        d.line([(PAD_X, y + 50), (PAD_X + hw, y + 50)], fill=AMBER, width=2)
        y += 80

    # URL - Mono Regular Slate
    if sl.get("url"):
        f_u = PMono("Regular", 22)
        d.text((PAD_X, y), sl["url"], font=f_u, fill=SLATE, spacing=4)
        y += 40

    # Bottom section - как "References" placeholder
    ref_y = H - 260
    _hline(d, PAD_X, W - PAD_X, ref_y, BORDER, 1)
    f_ref = PMono("Medium", 18)
    d.text((PAD_X, ref_y + 20), "REFERENCES", font=f_ref, fill=SLATE, spacing=10)

    f_r = PMono("Regular", 16)
    d.text((PAD_X, ref_y + 60), "[1]  Peer-reviewed literature",
           font=f_r, fill=SLATE, spacing=2)
    d.text((PAD_X, ref_y + 86), "[2]  Clinical guidelines",
           font=f_r, fill=SLATE, spacing=2)
    d.text((PAD_X, ref_y + 112), "[3]  Meta-analyses (PubMed)",
           font=f_r, fill=SLATE, spacing=2)

    _footer_signed(d, post["handle"])
    return img


RENDERERS = {
    "cover":   slide_cover,
    "quote":   slide_quote,
    "content": slide_content,
    "cta":     slide_cta,
}

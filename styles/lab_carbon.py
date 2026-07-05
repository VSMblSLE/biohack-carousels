"""
Style: Lab Carbon (референс: Bryan Johnson Blueprint / Whoop / lab-report эстетика).
Carbon фон + Amber акцент + Lab White текст + IBM Plex Serif/Sans/Mono.
Формат: 1080x1350 (portrait 4:5, IG feed max).

Технический, чистый, evidence-based - НЕ мрачный и НЕ киберпанк.

Не запускай этот файл напрямую - используй `python scripts/render.py --style lab_carbon`.
"""
from PIL import Image, ImageDraw, ImageFont
import os

# Палитра (строго по брендбуку)
CARBON      = (0x0A, 0x0A, 0x0A)   # основной фон
INK_PANEL   = (0x18, 0x1B, 0x22)   # вторичный фон (карточки, callouts)
AMBER_DARK  = (0xB8, 0x86, 0x2F)   # основной акцент
AMBER_LIGHT = (0xD4, 0xB8, 0x3C)   # highlight / active
LAB_WHITE   = (0xF4, 0xF2, 0xEC)   # основной текст
SUB         = (0x8B, 0x84, 0x78)   # вторичный текст

W, H = 1080, 1350
PAD_X, PAD_Y = 80, 96

STYLE_NAME = "lab_carbon"
DESCRIPTION = "Carbon + Amber + IBM Plex. Референс Bryan Johnson / Whoop lab-report."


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
    }
    return F(m[w], s)

def PSans(w, s):
    return F("IBMPlexSans-VF.ttf", s, wght=w)

def PMono(w, s):
    m = {"Regular":"IBMPlexMono-Regular.ttf",
         "Medium":"IBMPlexMono-Medium.ttf",
         "Bold":"IBMPlexMono-Bold.ttf"}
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


def _text_w(d, text, font, spacing=0):
    bb = d.textbbox((0, 0), text, font=font, spacing=spacing)
    return bb[2] - bb[0]


def _hline(d, x1, x2, y, color, width=2):
    d.line([(x1, y), (x2, y)], fill=color, width=width)


def _panel(d, x1, y1, x2, y2, fill=INK_PANEL, accent_left=True):
    """Ink Panel карточка с опциональной Amber полосой слева."""
    d.rectangle([x1, y1, x2, y2], fill=fill)
    if accent_left:
        d.rectangle([x1, y1, x1 + 4, y2], fill=AMBER_DARK)


def _top_meta(d, section, index_str):
    """Верхняя тонкая Amber линия + мета-плашка: /  BIOPROTOCOLS   01 / 09"""
    _hline(d, 0, W, 0, AMBER_DARK, width=3)

    y = PAD_Y - 40
    f = PMono("Medium", 20)
    left = "/  " + section.upper()
    d.text((PAD_X, y), left, font=f, fill=LAB_WHITE, spacing=8)

    right = index_str
    rw = _text_w(d, right, f, spacing=8)
    d.text((W - PAD_X - rw, y), right, font=f, fill=SUB, spacing=8)


def _bottom_meta(d, handle, show_swipe=True):
    """Нижняя мета-плашка: VITALIY - Biohack Protocols + SWIPE >"""
    y_line = H - 90
    _hline(d, PAD_X, W - PAD_X, y_line, AMBER_DARK, width=2)

    y_txt = H - 60
    f = PMono("Medium", 20)
    left = "VITALIY  ·  BIOHACK PROTOCOLS"
    d.text((PAD_X, y_txt), left, font=f, fill=LAB_WHITE, spacing=8)

    if show_swipe:
        right = "SWIPE >"
        rw = _text_w(d, right, f, spacing=10)
        d.text((W - PAD_X - rw, y_txt), right, font=f, fill=AMBER_LIGHT, spacing=10)


def _slide_index(post, sl):
    slides = post.get("slides", [])
    for i, s in enumerate(slides, 1):
        if s is sl:
            return i, len(slides)
    return 1, len(slides)


def _slide_topic(post):
    topic = post.get("topic") or "BIOPROTOCOLS"
    return topic.upper()


def _index_str(post, sl):
    i, total = _slide_index(post, sl)
    return f"{i:02d} / {total:02d}"


# =====================================================================
# COVER
# =====================================================================
def slide_cover(post, sl):
    img = Image.new("RGB", (W, H), CARBON)
    d = ImageDraw.Draw(img)

    _top_meta(d, _slide_topic(post), _index_str(post, sl))

    # Крупный номер слайда в углу (Serif Light, Amber)
    idx_num = f"{_slide_index(post, sl)[0]:02d}"
    f_num = PSerif("Light", 180)
    d.text((PAD_X, 180), idx_num, font=f_num, fill=AMBER_DARK)

    # Тонкая линия под номером
    _hline(d, PAD_X, PAD_X + 220, 400, AMBER_DARK, width=2)

    # Eyebrow (Amber моно caps) под линией
    if sl.get("eyebrow"):
        f_e = PMono("Medium", 22)
        d.text((PAD_X, 420), sl["eyebrow"].upper(), font=f_e, fill=AMBER_LIGHT, spacing=10)

    # Заголовок - огромный Serif Light по левому краю
    title = sl["title"]
    y = 500
    f_t = PSerif("Light", 78)
    for line in title.split("\n"):
        d.text((PAD_X, y), line, font=f_t, fill=LAB_WHITE)
        y += 96

    # Credit italic внизу над мета-плашкой
    if sl.get("credit"):
        f_c = PSerif("LightItalic", 28)
        d.text((PAD_X, H - 200), "/ " + sl["credit"], font=f_c, fill=SUB)

    # Мета-инфо-полоска в правом нижнем углу над BIOHACK PROTOCOLS
    f_meta = PMono("Regular", 18)
    meta_lines = ["EVIDENCE-BASED", "PROTOCOL SERIES"]
    my = H - 240
    for L in meta_lines:
        mw = _text_w(d, L, f_meta, spacing=6)
        d.text((W - PAD_X - mw, my), L, font=f_meta, fill=SUB, spacing=6)
        my += 26

    _bottom_meta(d, post.get("handle", ""))
    return img


# =====================================================================
# QUOTE
# =====================================================================
def slide_quote(post, sl):
    img = Image.new("RGB", (W, H), CARBON)
    d = ImageDraw.Draw(img)

    _top_meta(d, _slide_topic(post), _index_str(post, sl))

    # Eyebrow-тег: KEY INSIGHT
    f_e = PMono("Medium", 22)
    tag = "/  KEY INSIGHT"
    d.text((PAD_X, 200), tag, font=f_e, fill=AMBER_LIGHT, spacing=10)
    _hline(d, PAD_X, PAD_X + 180, 240, AMBER_DARK, width=2)

    # Строки заголовка (Serif Light 52pt)
    y = 300
    f_q = PSerif("Light", 52)

    if sl.get("line1"):
        d.text((PAD_X, y), sl["line1"], font=f_q, fill=LAB_WHITE)
        y += 76
    if sl.get("line2"):
        d.text((PAD_X, y), sl["line2"], font=f_q, fill=LAB_WHITE)
        y += 76

    # Highlight - подчёркнут Amber линией (2px underline)
    if sl.get("highlight"):
        highlight = sl["highlight"]
        # если помещается - на одну строку, иначе wrap
        lines = _wrap(highlight, f_q, W - 2 * PAD_X, d)
        for L in lines:
            d.text((PAD_X, y), L, font=f_q, fill=AMBER_LIGHT)
            hw = _text_w(d, L, f_q)
            # Amber underline (3px)
            d.line([(PAD_X, y + 72), (PAD_X + hw, y + 72)], fill=AMBER_DARK, width=3)
            y += 76
        y += 10

    if sl.get("line3"):
        # line3 в оригинале начинается с запятой - подшлифуем
        L3 = sl["line3"].lstrip(", ").strip()
        if L3:
            d.text((PAD_X, y), L3, font=f_q, fill=LAB_WHITE)
            y += 76

    # Note - Ink Panel карточка с Amber полосой слева
    if sl.get("note"):
        note_font = PSans(400, 24)
        lines = _wrap(sl["note"], note_font, W - 2 * PAD_X - 60, d)

        panel_x1 = PAD_X
        panel_x2 = W - PAD_X
        panel_y1 = 880
        tag_h = 40
        panel_y2 = panel_y1 + 24 + tag_h + len(lines) * 34 + 24

        _panel(d, panel_x1, panel_y1, panel_x2, panel_y2, INK_PANEL, accent_left=True)

        # Мини-тег внутри карточки
        f_tag = PMono("Medium", 18)
        d.text((panel_x1 + 30, panel_y1 + 24), "NOTE", font=f_tag, fill=AMBER_LIGHT, spacing=8)

        ny = panel_y1 + 24 + tag_h + 12
        for L in lines:
            d.text((panel_x1 + 30, ny), L, font=note_font, fill=LAB_WHITE)
            ny += 34

    # Footer - крупный italic
    if sl.get("footer"):
        f_f = PSerif("LightItalic", 34)
        lines = _wrap(sl["footer"], f_f, W - 2 * PAD_X, d)
        fy = H - 250
        for L in lines:
            d.text((PAD_X, fy), L, font=f_f, fill=LAB_WHITE)
            fy += 46

    _bottom_meta(d, post.get("handle", ""))
    return img


# =====================================================================
# CONTENT
# =====================================================================
def slide_content(post, sl):
    img = Image.new("RGB", (W, H), CARBON)
    d = ImageDraw.Draw(img)

    _top_meta(d, _slide_topic(post), _index_str(post, sl))

    # Eyebrow (Amber моно)
    if sl.get("eyebrow"):
        f_e = PMono("Medium", 22)
        d.text((PAD_X, 200), "/  " + sl["eyebrow"].upper(),
               font=f_e, fill=AMBER_LIGHT, spacing=10)
        _hline(d, PAD_X, PAD_X + 220, 240, AMBER_DARK, width=2)

    # Заголовок - Serif Light 66pt по левому краю
    title = sl["title"]
    f_t = PSerif("Light", 66)
    lines = _wrap(title, f_t, W - 2 * PAD_X, d)
    y = 280
    for L in lines:
        d.text((PAD_X, y), L, font=f_t, fill=LAB_WHITE)
        y += 82
    y += 10

    # Body (Sans 26pt, SUB)
    if sl.get("body"):
        f_b = PSans(400, 26)
        lines = _wrap(sl["body"], f_b, W - 2 * PAD_X, d)
        for L in lines:
            d.text((PAD_X, y), L, font=f_b, fill=SUB)
            y += 38
        y += 30

    # STAT block - ОГРОМНЫЕ цифры Serif Light Amber, без круга
    if sl.get("stat_big"):
        stat_y_center = 830

        # stat_top - мелкий caps моно над цифрой
        if sl.get("stat_top"):
            f_top = PMono("Medium", 18)
            ty = stat_y_center - 110
            for L in sl["stat_top"].split("\n"):
                lw = _text_w(d, L.upper(), f_top, spacing=6)
                d.text(((W - lw) // 2, ty), L.upper(), font=f_top,
                       fill=AMBER_LIGHT, spacing=6)
                ty += 26

        # stat_big - огромные Serif Light Amber цифры
        f_big = PSerif("Light", 150)
        big = sl["stat_big"]
        bw = _text_w(d, big, f_big)
        big_y = stat_y_center - 60
        d.text(((W - bw) // 2, big_y), big, font=f_big, fill=AMBER_DARK)

        # Тонкие Amber линии-разделители ПОД stat_big
        line_y = stat_y_center + 120
        d.line([(PAD_X, line_y), (W - PAD_X, line_y)],
               fill=AMBER_DARK, width=2)

        # stat_sub - Sans SUB, центр
        if sl.get("stat_sub"):
            f_sub = PSans(400, 22)
            sy = stat_y_center + 140
            for L in sl["stat_sub"].split("\n"):
                lw = _text_w(d, L, f_sub)
                d.text(((W - lw) // 2, sy), L, font=f_sub, fill=SUB)
                sy += 30

    # Callout плашка внизу с MECHANISM / DATA тегом
    if sl.get("footer_line1"):
        callout_tag = (sl.get("footer_tag") or "MECHANISM").upper()

        f_body = PSans(400, 22)
        lines1 = _wrap(sl["footer_line1"], f_body, W - 2 * PAD_X - 60, d)

        lines2 = []
        if sl.get("footer_highlight"):
            f_hi = PSerif("LightItalic", 24)
            lines2 = _wrap(sl["footer_highlight"], f_hi, W - 2 * PAD_X - 60, d)

        panel_x1 = PAD_X
        panel_x2 = W - PAD_X
        panel_y1 = 1080
        content_h = 40 + len(lines1) * 30
        if lines2:
            content_h += 16 + len(lines2) * 34
        panel_y2 = panel_y1 + content_h + 20

        _panel(d, panel_x1, panel_y1, panel_x2, panel_y2,
               INK_PANEL, accent_left=True)

        # Тег: MECHANISM - ...
        f_tag = PMono("Medium", 18)
        tag_txt = callout_tag + "  ·  DETAIL"
        d.text((panel_x1 + 30, panel_y1 + 16), tag_txt,
               font=f_tag, fill=AMBER_LIGHT, spacing=8)

        ty = panel_y1 + 50
        for L in lines1:
            d.text((panel_x1 + 30, ty), L, font=f_body, fill=LAB_WHITE)
            ty += 30

        if lines2:
            ty += 12
            for L in lines2:
                d.text((panel_x1 + 30, ty), L, font=PSerif("LightItalic", 24),
                       fill=AMBER_LIGHT)
                ty += 34

    _bottom_meta(d, post.get("handle", ""))
    return img


# =====================================================================
# CTA
# =====================================================================
def slide_cta(post, sl):
    img = Image.new("RGB", (W, H), CARBON)
    d = ImageDraw.Draw(img)

    _top_meta(d, _slide_topic(post), _index_str(post, sl))

    # Eyebrow: /  ЗАКРЫТЫЙ КАНАЛ
    f_e = PMono("Medium", 22)
    d.text((PAD_X, 260), "/  ЗАКРЫТЫЙ КАНАЛ", font=f_e, fill=AMBER_LIGHT, spacing=10)
    _hline(d, PAD_X, PAD_X + 260, 300, AMBER_DARK, width=2)

    # Заголовок - крупный Serif Light Lab White по левому краю
    y = 360
    f_t = PSerif("Light", 74)
    for line in sl["title"].split("\n"):
        d.text((PAD_X, y), line, font=f_t, fill=LAB_WHITE)
        y += 92
    y += 40

    # Amber кнопка-плашка с handle
    if sl.get("handle"):
        f_h = PMono("Bold", 34)
        handle = sl["handle"]
        hw = _text_w(d, handle, f_h, spacing=6)

        btn_pad_x = 40
        btn_pad_y = 24
        btn_w = hw + btn_pad_x * 2
        btn_h = 34 + btn_pad_y * 2
        btn_x1 = PAD_X
        btn_x2 = btn_x1 + btn_w
        btn_y1 = y
        btn_y2 = y + btn_h

        d.rectangle([btn_x1, btn_y1, btn_x2, btn_y2], fill=AMBER_DARK)
        d.text((btn_x1 + btn_pad_x, btn_y1 + btn_pad_y - 4),
               handle, font=f_h, fill=CARBON, spacing=6)

        # URL под кнопкой
        if sl.get("url"):
            f_u = PMono("Regular", 22)
            d.text((PAD_X, btn_y2 + 30), "-> " + sl["url"],
                   font=f_u, fill=SUB, spacing=6)

    # Мелкие лейблы над кнопкой (справа сверху)
    f_meta = PMono("Regular", 18)
    meta_lines = ["PROTOCOL LIBRARY", "WEEKLY DROPS"]
    my = 260
    for L in meta_lines:
        mw = _text_w(d, L, f_meta, spacing=6)
        d.text((W - PAD_X - mw, my), L, font=f_meta, fill=SUB, spacing=6)
        my += 26

    _bottom_meta(d, post.get("handle", ""), show_swipe=False)
    return img


RENDERERS = {
    "cover":   slide_cover,
    "quote":   slide_quote,
    "content": slide_content,
    "cta":     slide_cta,
}

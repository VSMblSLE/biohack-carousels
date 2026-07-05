"""
Style: Bold Statement (референс: Bryan Johnson quotes, Naval aphorisms).
Amber full-bleed фон + огромная типографика IBM Plex Serif Italic + Sans CAPS с трекингом.
Для вирусных заявлений, цитат, ключевых чисел, hook-слайдов.
Формат: 1080x1350 (portrait 4:5, IG feed max).

Не запускай этот файл напрямую - используй `python scripts/render.py --style bold_statement`.
"""
from PIL import Image, ImageDraw, ImageFont
import os

# Палитра (Amber-доминантная)
AMBER_DEEP   = (0xB8, 0x86, 0x2F)   # основной full-bleed фон
AMBER_BRIGHT = (0xD4, 0xB8, 0x3C)   # highlight/акцент, ярче deep
CARBON       = (0x0A, 0x0A, 0x0A)   # вся типографика
INK          = (0x18, 0x1B, 0x22)   # вторичные элементы, полоски
LAB_WHITE    = (0xF4, 0xF2, 0xEC)   # редкий контраст (inverted CTA-плашка)

W, H = 1080, 1350
PAD_X, PAD_Y = 70, 70

STYLE_NAME = "bold_statement"
DESCRIPTION = "Amber full-bleed + огромная типографика. Для вирусных заявлений, цитат, ключевых чисел."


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
        "Bold":        "IBMPlexSerif-Bold.ttf",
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


def _wrap(text, font, max_w, draw, spacing=0):
    out, cur = [], []
    for w in text.split():
        test = " ".join(cur + [w])
        bb = draw.textbbox((0, 0), test, font=font, spacing=spacing)
        if bb[2] - bb[0] > max_w and cur:
            out.append(" ".join(cur)); cur = [w]
        else:
            cur.append(w)
    if cur: out.append(" ".join(cur))
    return out


def _text_width(d, text, font, spacing=0):
    bb = d.textbbox((0, 0), text, font=font, spacing=spacing)
    return bb[2] - bb[0]


def _fit_font(d, text, font_factory, start, min_size, max_w, spacing=0):
    """Уменьшаем размер шрифта пока строка не влезет в max_w."""
    size = start
    while size > min_size:
        f = font_factory(size)
        if _text_width(d, text, f, spacing=spacing) <= max_w:
            return f, size
        size -= 4
    return font_factory(min_size), min_size


def _top_bottom_borders(d, color=CARBON, thickness=2):
    """Тонкие Carbon границы сверху и снизу слайда."""
    y_top = 34
    y_bot = H - 34
    d.line([(PAD_X, y_top), (W - PAD_X, y_top)], fill=color, width=thickness)
    d.line([(PAD_X, y_bot), (W - PAD_X, y_bot)], fill=color, width=thickness)


def _meta_top(d, index_txt):
    """Мелкая мета сверху '01 / 04' Mono Bold Carbon."""
    if not index_txt:
        return
    f = PMono("Bold", 20)
    d.text((PAD_X, 54), index_txt, font=f, fill=CARBON, spacing=6)


def _handle_bottom(d, handle):
    """Handle внизу Mono Carbon."""
    if not handle:
        return
    f = PMono("Regular", 20)
    tw = _text_width(d, handle, f, spacing=4)
    d.text((W - PAD_X - tw, H - 74), handle, font=f, fill=CARBON, spacing=4)


def _slide_index(post, sl):
    """Возвращает строку '01 / 04' для мета-плашки."""
    slides = post.get("slides", [])
    total = len(slides)
    if not total:
        return ""
    for i, s in enumerate(slides, 1):
        if s is sl:
            return f"{i:02d} / {total:02d}"
    return ""


def slide_cover(post, sl):
    img = Image.new("RGB", (W, H), AMBER_DEEP)
    d = ImageDraw.Draw(img)

    _top_bottom_borders(d)
    _meta_top(d, _slide_index(post, sl))

    # eyebrow крошечный Mono с трекингом
    if sl.get("eyebrow"):
        f_e = PMono("Bold", 22)
        d.text((PAD_X, 130), sl["eyebrow"], font=f_e, fill=CARBON, spacing=10)
        # тонкая линия под eyebrow
        eb_w = _text_width(d, sl["eyebrow"], f_e, spacing=10)
        d.line([(PAD_X, 172), (PAD_X + eb_w, 172)], fill=CARBON, width=1)

    # ОГРОМНЫЙ Serif Italic Carbon заголовок по левому краю
    title = sl.get("title", "")
    lines = title.split("\n")
    n = len(lines)
    if n <= 2:
        start_size = 140
    elif n == 3:
        start_size = 120
    else:
        start_size = 100

    max_w = W - 2 * PAD_X
    fitted = []
    for line in lines:
        f, size = _fit_font(d, line, lambda s: PSerif("Italic", s),
                            start=start_size, min_size=64, max_w=max_w)
        fitted.append((line, f, size))

    # позиционируем блок по вертикали ниже eyebrow, ближе к центру-верху
    total_h = sum(int(size * 1.05) for _, _, size in fitted)
    y0 = 260
    # если блок слишком высокий, сдвигаем вверх
    if y0 + total_h > H - 220:
        y0 = max(220, H - 260 - total_h)

    y = y0
    for line, f, size in fitted:
        d.text((PAD_X, y), line, font=f, fill=CARBON)
        y += int(size * 1.05)

    # тонкая Carbon линия перед credit
    if sl.get("credit"):
        line_y = H - 150
        d.line([(PAD_X, line_y), (PAD_X + 160, line_y)], fill=CARBON, width=2)
        f_c = PMono("Regular", 22)
        d.text((PAD_X, line_y + 22), sl["credit"], font=f_c, fill=CARBON, spacing=4)

    _handle_bottom(d, post.get("handle"))
    return img


def slide_quote(post, sl):
    img = Image.new("RGB", (W, H), AMBER_DEEP)
    d = ImageDraw.Draw(img)

    _top_bottom_borders(d)
    _meta_top(d, _slide_index(post, sl))

    # склеиваем всю цитату в один блок, чтобы line-height был единый
    # highlight выделяем отдельной строкой в LAB_WHITE-плашке (реальный визуальный акцент)
    line1 = sl.get("line1", "").strip()
    line2 = sl.get("line2", "").strip()
    line3 = sl.get("line3", "").strip()
    highlight = sl.get("highlight", "").strip()

    # чистим ведущие пунктуационные хвосты у line3 (например ", а не...")
    if line3.startswith(","):
        line3 = line3[1:].strip()
    # если line3 продолжает цитату строчной буквой - у line2 срезаем финальную точку,
    # чтобы не получилось "диагноз. а не..."
    if line3 and line3[:1].islower() and line2.endswith("."):
        line2 = line2[:-1]

    # собираем основной текст цитаты (без highlight) в один блок
    main_txt_parts = []
    if line1: main_txt_parts.append(line1)
    if line2: main_txt_parts.append(line2)
    if line3: main_txt_parts.append(line3)
    main_txt = " ".join(main_txt_parts)

    max_w = W - 2 * PAD_X

    # единый размер для всего quote-блока
    f_q, q_size = _fit_font(d, main_txt if len(main_txt) < 40 else main_txt[:40],
                             lambda s: PSerif("Italic", s),
                             start=90, min_size=52, max_w=max_w)
    # автоперенос по max_w
    wrapped_main = _wrap(main_txt, f_q, max_w, d) if main_txt else []

    # highlight отдельным размером помельче + LAB_WHITE подложка
    f_h, h_size = None, 0
    wrapped_h = []
    if highlight:
        f_h, h_size = _fit_font(d, highlight,
                                lambda s: PSerif("Italic", s),
                                start=int(q_size * 0.8), min_size=44,
                                max_w=max_w - 60)
        wrapped_h = _wrap(highlight, f_h, max_w - 60, d)

    line_h_main = int(q_size * 1.15)
    line_h_h = int(h_size * 1.15) if h_size else 0
    gap_between = 34

    total_h = len(wrapped_main) * line_h_main
    if wrapped_h:
        total_h += gap_between + len(wrapped_h) * line_h_h + gap_between

    y = (H - total_h) // 2
    if y < 220:
        y = 220

    # рендер основной цитаты
    # если есть highlight - половина цитаты сверху, потом highlight, потом остаток
    # но проще: сначала все main-строки, потом highlight-плашка
    for line in wrapped_main:
        tw = _text_width(d, line, f_q)
        x = (W - tw) // 2
        d.text((x, y), line, font=f_q, fill=CARBON)
        y += line_h_main

    if wrapped_h:
        y += gap_between - line_h_main // 4
        # рендерим каждую highlight-строку с LAB_WHITE-плашкой сзади
        pad_h = 12
        pad_v = 6
        for line in wrapped_h:
            tw = _text_width(d, line, f_h)
            x = (W - tw) // 2
            # плашка
            box_x1 = x - pad_h
            box_y1 = y - pad_v
            box_x2 = x + tw + pad_h
            box_y2 = y + h_size + pad_v
            d.rectangle([box_x1, box_y1, box_x2, box_y2], fill=LAB_WHITE)
            d.text((x, y), line, font=f_h, fill=CARBON)
            y += line_h_h

    # footer - автор цитаты, справа внизу над границей
    if sl.get("footer"):
        f_f = PSans(600, 22)
        tw = _text_width(d, sl["footer"], f_f, spacing=6)
        d.text((W - PAD_X - tw, H - 108), sl["footer"],
               font=f_f, fill=CARBON, spacing=6)

    _handle_bottom(d, post.get("handle"))
    return img


def slide_content(post, sl):
    """Слайд для главного числа: stat_big - колоссальная цифра."""
    img = Image.new("RGB", (W, H), AMBER_DEEP)
    d = ImageDraw.Draw(img)

    _top_bottom_borders(d)
    _meta_top(d, _slide_index(post, sl))

    # eyebrow сверху
    if sl.get("eyebrow"):
        f_e = PMono("Bold", 22)
        d.text((PAD_X, 130), sl["eyebrow"], font=f_e, fill=CARBON, spacing=10)
        eb_w = _text_width(d, sl["eyebrow"], f_e, spacing=10)
        d.line([(PAD_X, 172), (PAD_X + eb_w, 172)], fill=CARBON, width=1)

    max_w = W - 2 * PAD_X

    # stat_top - мелко над числом
    stat_top = sl.get("stat_top", "")
    stat_big = sl.get("stat_big", "")
    stat_sub = sl.get("stat_sub", "")

    # колоссальная цифра Serif Light Carbon
    if stat_big:
        f_big, big_size = _fit_font(d, stat_big,
                                     lambda s: PSerif("Light", s),
                                     start=300, min_size=140, max_w=max_w)
        big_w = _text_width(d, stat_big, f_big)

        # рассчитываем блок stat_top + big + stat_sub и центрируем по вертикали
        f_top = PSans(600, 24) if stat_top else None
        f_sub = PSans(400, 26) if stat_sub else None

        top_lines = stat_top.split("\n") if stat_top else []
        # разворачиваем sub с автообёрткой
        sub_lines_wrapped = []
        if stat_sub:
            for L in stat_sub.split("\n"):
                sub_lines_wrapped.extend(_wrap(L, f_sub, max_w, d))

        top_block_h = len(top_lines) * 34
        sub_block_h = len(sub_lines_wrapped) * 36
        # реальная высота числа - примерно big_size (у Serif Light)
        big_visual_h = int(big_size * 0.78)

        gap_top = 44
        gap_bot = 60

        total_h = top_block_h + (gap_top if top_block_h else 0) + \
                  big_visual_h + (gap_bot if sub_block_h else 0) + sub_block_h

        y = (H - total_h) // 2 + 20  # чуть ниже геометрического центра

        # stat_top
        for L in top_lines:
            tw = _text_width(d, L, f_top, spacing=8)
            d.text(((W - tw) // 2, y), L,
                   font=f_top, fill=INK, spacing=8)
            y += 34
        if top_block_h:
            y += gap_top

        # число
        d.text(((W - big_w) // 2, y - int(big_size * 0.15)), stat_big,
               font=f_big, fill=CARBON)
        y += big_visual_h + gap_bot

        # stat_sub
        for wl in sub_lines_wrapped:
            tw = _text_width(d, wl, f_sub)
            d.text(((W - tw) // 2, y), wl,
                   font=f_sub, fill=CARBON)
            y += 36
    elif sl.get("title"):
        # fallback: если нет stat_big, но есть title - жарим title крупно по левому краю
        f_t, t_size = _fit_font(d, sl["title"],
                                lambda s: PSerif("Italic", s),
                                start=120, min_size=64, max_w=max_w)
        wrapped = _wrap(sl["title"], f_t, max_w, d)
        y = 320
        for L in wrapped:
            d.text((PAD_X, y), L, font=f_t, fill=CARBON)
            y += int(t_size * 1.05)

    # footer_highlight - Sans Bold трекингом мелко
    if sl.get("footer_highlight"):
        f_h = PSans(700, 20)
        wrapped = _wrap(sl["footer_highlight"], f_h, max_w, d, spacing=6)
        fy = H - 170
        for L in wrapped:
            tw = _text_width(d, L, f_h, spacing=6)
            d.text(((W - tw) // 2, fy), L,
                   font=f_h, fill=CARBON, spacing=6)
            fy += 28

    _handle_bottom(d, post.get("handle"))
    return img


def slide_cta(post, sl):
    img = Image.new("RGB", (W, H), AMBER_DEEP)
    d = ImageDraw.Draw(img)

    _top_bottom_borders(d)
    _meta_top(d, _slide_index(post, sl))

    # title крупным Serif Italic Carbon по левому краю
    title = sl.get("title", "")
    lines = title.split("\n")
    n = len(lines)
    start_size = 130 if n <= 2 else 100
    max_w = W - 2 * PAD_X

    fitted = []
    for line in lines:
        f, size = _fit_font(d, line, lambda s: PSerif("Italic", s),
                            start=start_size, min_size=56, max_w=max_w)
        fitted.append((line, f, size))

    y = 220
    for line, f, size in fitted:
        d.text((PAD_X, y), line, font=f, fill=CARBON)
        y += int(size * 1.05)

    # inverted card - большой прямоугольник Lab White
    card_x1 = PAD_X
    card_x2 = W - PAD_X
    card_y1 = H - 480
    card_y2 = H - 170
    d.rectangle([card_x1, card_y1, card_x2, card_y2], fill=LAB_WHITE)

    # handle Mono Bold + Carbon стрелка
    if sl.get("handle"):
        f_h = PMono("Bold", 44)
        handle_txt = sl["handle"]
        arrow_txt = "->"
        hx = card_x1 + 50
        hy = card_y1 + 70
        # стрелка Sans слева
        f_arrow = PSans(700, 44)
        d.text((hx, hy), arrow_txt, font=f_arrow, fill=CARBON)
        arrow_w = _text_width(d, arrow_txt, f_arrow)
        d.text((hx + arrow_w + 22, hy), handle_txt,
               font=f_h, fill=CARBON, spacing=4)

    # url - Mono помельче
    if sl.get("url"):
        f_u = PMono("Regular", 28)
        d.text((card_x1 + 50, card_y1 + 160), sl["url"],
               font=f_u, fill=CARBON, spacing=4)

    # мелкая метка "FOLLOW" под URL
    f_m = PMono("Bold", 18)
    d.text((card_x1 + 50, card_y1 + 220), "FOLLOW / SUBSCRIBE",
           font=f_m, fill=INK, spacing=8)

    _handle_bottom(d, post.get("handle"))
    return img


RENDERERS = {
    "cover":   slide_cover,
    "quote":   slide_quote,
    "content": slide_content,
    "cta":     slide_cta,
}

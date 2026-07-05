"""
Style: Medical Educator (референс: instagram @food_biochemistry).
Bone + Deep Green + IBM Plex Serif Caps.
«Интегративный врач-эксперт объясняет по науке» - flat line-иконки, checkmarks в кругах,
крупные Serif Bold заголовки в CAPS, callout-плашки с зелёной полосой.
Формат: 1080x1350 (portrait 4:5, IG feed max).

Не запускай этот файл напрямую - используй `python scripts/render.py --style medical_educator`.
"""
from PIL import Image, ImageDraw, ImageFont
import os, math

# Палитра
BONE        = (0xED, 0xE8, 0xDC)   # основной фон - кремово-белый
IVORY       = (0xF7, 0xF3, 0xEA)   # вторичный фон - карточки
DEEP_GREEN  = (0x38, 0x44, 0x3A)   # главный акцент - тёмный лесной зелёный
SAGE        = (0x7A, 0x8A, 0x73)   # вторичный зелёный
INK         = (0x2A, 0x26, 0x20)   # основной текст - тёмная сепия
SUB         = (0x6B, 0x63, 0x57)   # вторичный текст
GOLD        = (0xC4, 0xA0, 0x57)   # редкий highlight

W, H = 1080, 1350
PAD_X, PAD_Y = 80, 96

STYLE_NAME = "medical_educator"
DESCRIPTION = "Bone + Deep Green + IBM Plex Serif Caps. Референс food_biochemistry - интегративный врач-эксперт."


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
    m = {"Regular":"IBMPlexMono-Regular.ttf",
         "Medium":"IBMPlexMono-Medium.ttf",
         "Bold":"IBMPlexMono-Bold.ttf"}
    return F(m[w], s)


# ---------- Text helpers ----------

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


def _center_text(d, text, font, y, color, spacing=0):
    tw = _text_w(d, text, font, spacing=spacing)
    d.text(((W - tw) // 2, y), text, font=font, fill=color)


# ---------- Decorative primitives ----------

def _dotted_line(draw, x1, y1, x2, y2, color, dot_r=2, gap=8):
    dx = x2 - x1; dy = y2 - y1
    dist = math.hypot(dx, dy)
    if dist == 0: return
    steps = int(dist / gap)
    for i in range(steps + 1):
        t = i / max(steps, 1)
        cx = x1 + dx * t; cy = y1 + dy * t
        draw.ellipse([cx-dot_r, cy-dot_r, cx+dot_r, cy+dot_r], fill=color)


def _dotted_rect(draw, x1, y1, x2, y2, color, dot_r=2, gap=10, radius=0):
    # radius не используем в dotted - обычный прямоугольник dotted
    _dotted_line(draw, x1, y1, x2, y1, color, dot_r, gap)
    _dotted_line(draw, x2, y1, x2, y2, color, dot_r, gap)
    _dotted_line(draw, x1, y2, x2, y2, color, dot_r, gap)
    _dotted_line(draw, x1, y1, x1, y2, color, dot_r, gap)


def _dotted_ellipse(draw, x1, y1, x2, y2, color, dot_r=2, gap=8):
    cx = (x1+x2)/2; cy = (y1+y2)/2
    rx = (x2-x1)/2; ry = (y2-y1)/2
    perim = math.pi * (3*(rx+ry) - math.sqrt((3*rx+ry)*(rx+3*ry)))
    steps = max(int(perim / gap), 12)
    for i in range(steps):
        theta = 2 * math.pi * i / steps
        x = cx + rx * math.cos(theta)
        y = cy + ry * math.sin(theta)
        draw.ellipse([x-dot_r, y-dot_r, x+dot_r, y+dot_r], fill=color)


def _rounded_rect(draw, x1, y1, x2, y2, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle([x1, y1, x2, y2], radius=radius,
                           fill=fill, outline=outline, width=width)


# ---------- Icons (PIL primitives) ----------

def icon_check_circle(d, cx, cy, r, color=DEEP_GREEN, width=4):
    """Круг с зелёной галочкой внутри."""
    d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=color, width=width)
    # Галочка: две линии
    s = r * 0.55
    d.line([(cx - s*0.7, cy + s*0.05),
            (cx - s*0.15, cy + s*0.55)], fill=color, width=width)
    d.line([(cx - s*0.15, cy + s*0.55),
            (cx + s*0.7, cy - s*0.55)], fill=color, width=width)


def icon_check_solid(d, cx, cy, r, bg=DEEP_GREEN, tick=BONE, width=5):
    """Залитый круг с белой галочкой внутри."""
    d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=bg)
    s = r * 0.55
    d.line([(cx - s*0.7, cy + s*0.05),
            (cx - s*0.15, cy + s*0.55)], fill=tick, width=width)
    d.line([(cx - s*0.15, cy + s*0.55),
            (cx + s*0.7, cy - s*0.55)], fill=tick, width=width)


def icon_grad_cap(d, cx, cy, size=80, color=DEEP_GREEN, width=4):
    """Graduation cap: трапеция + прямоугольник + кисточка."""
    s = size // 2
    # Верхняя доска (ромб / плоская трапеция)
    top = [
        (cx - s, cy - s*0.15),
        (cx, cy - s*0.55),
        (cx + s, cy - s*0.15),
        (cx, cy + s*0.25),
    ]
    d.polygon(top, outline=color, width=width)
    # Тулья шапки (полукруг снизу)
    d.arc([cx - s*0.55, cy - s*0.15, cx + s*0.55, cy + s*0.7],
          start=0, end=180, fill=color, width=width)
    # Соединения по бокам тульи
    d.line([(cx - s*0.55, cy + s*0.28), (cx - s*0.55, cy + s*0.05)],
           fill=color, width=width)
    d.line([(cx + s*0.55, cy + s*0.28), (cx + s*0.55, cy + s*0.05)],
           fill=color, width=width)
    # Кисточка
    d.line([(cx + s*0.5, cy - s*0.28), (cx + s*0.85, cy + s*0.15)],
           fill=color, width=width)
    d.ellipse([cx + s*0.78, cy + s*0.13, cx + s*0.94, cy + s*0.32],
              fill=color)


def icon_book(d, cx, cy, size=80, color=DEEP_GREEN, width=4):
    """Раскрытая книга."""
    s = size // 2
    # Левая страница
    d.line([(cx, cy - s*0.5), (cx, cy + s*0.5)], fill=color, width=width)
    # Обложка / контур двух страниц
    d.line([(cx - s, cy - s*0.4), (cx, cy - s*0.5)], fill=color, width=width)
    d.line([(cx + s, cy - s*0.4), (cx, cy - s*0.5)], fill=color, width=width)
    d.line([(cx - s, cy - s*0.4), (cx - s, cy + s*0.5)], fill=color, width=width)
    d.line([(cx + s, cy - s*0.4), (cx + s, cy + s*0.5)], fill=color, width=width)
    d.line([(cx - s, cy + s*0.5), (cx, cy + s*0.35)], fill=color, width=width)
    d.line([(cx + s, cy + s*0.5), (cx, cy + s*0.35)], fill=color, width=width)
    d.line([(cx, cy - s*0.5), (cx, cy + s*0.35)], fill=color, width=width)
    # Линии текста
    for i, off in enumerate([-0.1, 0.05, 0.2]):
        d.line([(cx - s*0.75, cy + s*off), (cx - s*0.2, cy + s*off - s*0.05)],
               fill=color, width=max(1, width-2))
        d.line([(cx + s*0.2, cy + s*off - s*0.05), (cx + s*0.75, cy + s*off)],
               fill=color, width=max(1, width-2))


def icon_shield(d, cx, cy, size=80, color=DEEP_GREEN, width=4):
    """Щит с галочкой."""
    s = size // 2
    pts = [
        (cx, cy - s),
        (cx + s*0.85, cy - s*0.6),
        (cx + s*0.85, cy + s*0.05),
        (cx, cy + s),
        (cx - s*0.85, cy + s*0.05),
        (cx - s*0.85, cy - s*0.6),
    ]
    d.polygon(pts, outline=color, width=width)
    # Галочка внутри
    d.line([(cx - s*0.35, cy - s*0.05),
            (cx - s*0.1, cy + s*0.25)], fill=color, width=width)
    d.line([(cx - s*0.1, cy + s*0.25),
            (cx + s*0.4, cy - s*0.3)], fill=color, width=width)


def icon_dumbbell(d, cx, cy, size=80, color=DEEP_GREEN, width=4):
    """Гантель: два круга + прямоугольник."""
    s = size // 2
    r = s * 0.35
    # Левая тяжесть
    d.rounded_rectangle([cx - s, cy - r*1.2, cx - s*0.55, cy + r*1.2],
                        radius=int(r*0.35), outline=color, width=width)
    # Правая тяжесть
    d.rounded_rectangle([cx + s*0.55, cy - r*1.2, cx + s, cy + r*1.2],
                        radius=int(r*0.35), outline=color, width=width)
    # Гриф
    d.rectangle([cx - s*0.55, cy - r*0.35, cx + s*0.55, cy + r*0.35],
                outline=color, width=width)


def icon_flask(d, cx, cy, size=80, color=DEEP_GREEN, width=4):
    """Химическая колба."""
    s = size // 2
    # Горлышко
    d.line([(cx - s*0.25, cy - s*0.8), (cx - s*0.25, cy - s*0.15)],
           fill=color, width=width)
    d.line([(cx + s*0.25, cy - s*0.8), (cx + s*0.25, cy - s*0.15)],
           fill=color, width=width)
    # Верхний ободок
    d.line([(cx - s*0.35, cy - s*0.8), (cx + s*0.35, cy - s*0.8)],
           fill=color, width=width)
    # Тело колбы (треугольник)
    pts = [
        (cx - s*0.25, cy - s*0.15),
        (cx - s*0.85, cy + s*0.75),
        (cx + s*0.85, cy + s*0.75),
        (cx + s*0.25, cy - s*0.15),
    ]
    d.polygon(pts, outline=color, width=width)
    # Уровень жидкости
    d.line([(cx - s*0.55, cy + s*0.3), (cx + s*0.55, cy + s*0.3)],
           fill=color, width=max(1, width-1))
    # Пузырьки
    d.ellipse([cx - s*0.15, cy + s*0.45, cx - s*0.02, cy + s*0.58],
              outline=color, width=max(1, width-2))
    d.ellipse([cx + s*0.1, cy + s*0.55, cx + s*0.2, cy + s*0.65],
              outline=color, width=max(1, width-2))


def icon_arrow_right(d, cx, cy, size=80, color=DEEP_GREEN, width=5):
    """Стрелка вправо для CTA."""
    s = size // 2
    d.line([(cx - s, cy), (cx + s, cy)], fill=color, width=width)
    d.line([(cx + s*0.3, cy - s*0.5), (cx + s, cy)], fill=color, width=width)
    d.line([(cx + s*0.3, cy + s*0.5), (cx + s, cy)], fill=color, width=width)


def icon_send_circle(d, cx, cy, r=40, color=DEEP_GREEN, width=3):
    """Круг с бумажным самолётиком - для handle/Telegram."""
    d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=color, width=width)
    # Простой paper-plane (треугольник + линия)
    s = r * 0.5
    pts = [(cx - s*0.75, cy + s*0.15),
           (cx + s*0.75, cy - s*0.75),
           (cx + s*0.1, cy + s*0.35),
           (cx - s*0.15, cy + s*0.05)]
    d.polygon(pts, outline=color, width=max(1, width-1))
    d.line([(cx - s*0.15, cy + s*0.05), (cx + s*0.75, cy - s*0.75)],
           fill=color, width=max(1, width-1))


# ---------- Layout helpers ----------

def _underline(d, y, width_frac=0.4, color=DEEP_GREEN, thickness=3):
    """Тонкая зелёная линия по центру - '~40% ширины'."""
    w_px = int(W * width_frac)
    x1 = (W - w_px) // 2
    x2 = x1 + w_px
    d.rectangle([x1, y, x2, y + thickness], fill=color)


def _underline_left(d, x1, y, width_px=340, color=DEEP_GREEN, thickness=3):
    d.rectangle([x1, y, x1 + width_px, y + thickness], fill=color)


def _handle_footer(img, d, handle):
    """Handle внизу мелким Sans - `food_biochemistry` стиль."""
    y = H - 60
    r = 9
    d.ellipse([PAD_X, y-r, PAD_X+2*r, y+r], outline=DEEP_GREEN, width=2)
    # Точка внутри - «Instagram-style»
    d.ellipse([PAD_X+r-2, y-2, PAD_X+r+2, y+2], fill=DEEP_GREEN)
    d.text((PAD_X + 32, y - 13), handle,
           font=PSans(500, 24), fill=DEEP_GREEN)


def _split_caps_two_color(d, text, font, y, color_main, color_accent,
                          accent_words=None, center=True, x_left=None):
    """
    Рендер строки CAPS двумя цветами: последние N слов (accent_words) - другим цветом.
    accent_words=None => последнее слово. accent_words=0 => все color_main.
    """
    text_up = text.upper()
    words = text_up.split(" ")
    if accent_words is None:
        accent_n = 1
    else:
        accent_n = accent_words
    accent_n = min(accent_n, len(words))

    main_part = " ".join(words[:len(words) - accent_n])
    accent_part = " ".join(words[len(words) - accent_n:])

    space_w = _text_w(d, " ", font)
    main_w = _text_w(d, main_part, font) if main_part else 0
    accent_w = _text_w(d, accent_part, font) if accent_part else 0
    total_w = main_w + (space_w if main_part and accent_part else 0) + accent_w

    if center:
        x = (W - total_w) // 2
    else:
        x = x_left if x_left is not None else PAD_X

    if main_part:
        d.text((x, y), main_part, font=font, fill=color_main)
        x += main_w + (space_w if accent_part else 0)
    if accent_part:
        d.text((x, y), accent_part, font=font, fill=color_accent)


# ---------- Slide: cover ----------

def slide_cover(post, sl):
    img = Image.new("RGB", (W, H), BONE)
    d = ImageDraw.Draw(img)

    # Eyebrow сверху - mono, tracking
    if sl.get("eyebrow"):
        tag = sl["eyebrow"].upper()
        f = PMono("Medium", 24)
        tw = _text_w(d, tag, f, spacing=10)
        # Маленькая ромашка / точка + текст
        cx0 = (W - tw - 32) // 2
        cy0 = PAD_Y + 32
        d.ellipse([cx0, cy0 - 5, cx0 + 10, cy0 + 5], fill=DEEP_GREEN)
        d.text((cx0 + 24, cy0 - 12), tag, font=f, fill=DEEP_GREEN, spacing=10)

    # Огромный заголовок Serif Bold CAPS, двумя цветами
    title = sl["title"].upper()
    f_t = PSerif("Bold", 88)
    lines = title.split("\n")

    # Считаем общую высоту
    total_h = 0
    line_h = 100
    for _ in lines:
        total_h += line_h
    total_h -= (line_h - 90)

    y0 = 340
    n = len(lines)
    for i, L in enumerate(lines):
        # Последняя строка - Deep Green, остальные Ink
        is_accent = (i == n - 1)
        color = DEEP_GREEN if is_accent else INK
        # Если слишком широко - уменьшаем шрифт для этой строки
        f_use = f_t
        for cand in [88, 80, 72, 64, 58]:
            f_cand = PSerif("Bold", cand)
            if _text_w(d, L, f_cand) <= W - 2*PAD_X - 20:
                f_use = f_cand
                break
        tw = _text_w(d, L, f_use)
        d.text(((W - tw) // 2, y0), L, font=f_use, fill=color)
        y0 += 105

    # Тонкая зелёная underline
    _underline(d, y0 + 20, width_frac=0.4, color=DEEP_GREEN, thickness=3)

    # Credit italic внизу
    if sl.get("credit"):
        f_c = PSerif("Italic", 32)
        credit = sl["credit"]
        tw = _text_w(d, credit, f_c)
        d.text(((W - tw) // 2, H - 220), credit, font=f_c, fill=SUB)

    _handle_footer(img, d, post["handle"])
    return img


# ---------- Slide: quote (checklist) ----------

def slide_quote(post, sl):
    img = Image.new("RGB", (W, H), BONE)
    d = ImageDraw.Draw(img)

    # Заголовок - фиксированный «ГДЕ ДОКАЗАНО ТВЁРДО» стиль.
    header = sl.get("header") or "ГДЕ ДОКАЗАНО ТВЁРДО"
    header = header.upper()

    # Автосайз, чтобы влезло, оставив место справа под иконку
    header_max_w = W - 2*PAD_X - 150
    f_h = PSerif("Bold", 56)
    for cand in [64, 58, 54, 50, 46]:
        f_cand = PSerif("Bold", cand)
        if _text_w(d, header, f_cand) <= header_max_w:
            f_h = f_cand
            break

    # Двухцветный заголовок, выравнивание по левому краю
    header_y = 150
    header_w = _text_w(d, header, f_h)
    header_x = PAD_X + 20
    _split_caps_two_color(d, header, f_h, header_y, INK, DEEP_GREEN,
                          accent_words=1, center=False, x_left=header_x)

    # underline под заголовком (только под ним, не через)
    hy = header_y + f_h.size + 12
    _underline_left(d, header_x, hy, width_px=min(header_w, 380),
                    color=DEEP_GREEN, thickness=3)

    # Иконка справа сверху (shield) - выше заголовка / рядом
    icon_shield(d, W - PAD_X - 50, header_y + f_h.size // 2 + 5,
                size=80, color=DEEP_GREEN, width=4)

    # Собираем чек-лист из line1, line2, highlight, line3
    items = []
    for k in ("line1", "line2", "highlight", "line3"):
        v = sl.get(k)
        if v:
            items.append((k, v))

    f_item = PSans(500, 28)
    f_item_hi = PSans(700, 30)  # highlight - жирнее

    list_x = PAD_X + 30
    list_y = 340
    check_r = 24

    for (k, txt) in items:
        # Круг с галочкой
        icon_check_solid(d, list_x + check_r, list_y + check_r + 4, check_r,
                         bg=DEEP_GREEN, tick=BONE, width=5)
        text_x = list_x + check_r*2 + 26
        max_w = W - PAD_X - text_x - 20
        f_use = f_item_hi if k == "highlight" else f_item
        color_use = DEEP_GREEN if k == "highlight" else INK
        lines = _wrap(txt, f_use, max_w, d)
        ty = list_y + 8
        for L in lines:
            d.text((text_x, ty), L, font=f_use, fill=color_use)
            ty += 38
        list_y += max(90, len(lines) * 38 + 30)

    # Callout Ivory-плашка внизу с зелёной вертикальной полосой слева и graduation cap
    if sl.get("note") or sl.get("footer"):
        note_txt = sl.get("footer") or sl.get("note")
        cx1, cy1 = PAD_X, H - 300
        cx2, cy2 = W - PAD_X, H - 130
        _rounded_rect(d, cx1, cy1, cx2, cy2, radius=14, fill=IVORY)
        # Зелёная полоса слева
        d.rectangle([cx1, cy1, cx1 + 8, cy2], fill=DEEP_GREEN)
        # Иконка graduation cap
        icon_grad_cap(d, cx1 + 70, (cy1 + cy2) // 2, size=76,
                      color=DEEP_GREEN, width=4)
        # Текст
        f_note = PSans(400, 26)
        tx = cx1 + 130
        tmax = cx2 - tx - 30
        lines = _wrap(note_txt, f_note, tmax, d)
        ty = cy1 + 40
        for L in lines:
            d.text((tx, ty), L, font=f_note, fill=INK)
            ty += 38

    _handle_footer(img, d, post["handle"])
    return img


# ---------- Slide: content ----------

def slide_content(post, sl):
    img = Image.new("RGB", (W, H), BONE)
    d = ImageDraw.Draw(img)

    # eyebrow в dotted rounded rectangle (Ivory фон, зелёная dotted обводка)
    if sl.get("eyebrow"):
        tag = sl["eyebrow"].upper() + ":"
        f_e = PMono("Medium", 22)
        tw = _text_w(d, tag, f_e, spacing=10)
        pad_h, pad_v = 26, 12
        bx1 = (W - tw - pad_h*2) // 2
        by1 = 130
        bx2 = bx1 + tw + pad_h*2
        by2 = by1 + f_e.size + pad_v*2 - 4
        _rounded_rect(d, bx1, by1, bx2, by2, radius=(by2-by1)//2, fill=IVORY)
        _dotted_rect(d, bx1, by1, bx2, by2, DEEP_GREEN, dot_r=2, gap=8)
        d.text((bx1 + pad_h, by1 + pad_v - 2), tag,
               font=f_e, fill=DEEP_GREEN, spacing=10)

    # Заголовок - Serif Italic Deep Green (крупно)
    title = sl["title"]
    y = 220
    f_t = PSerif("SemiBold", 60)
    # Автосайз если длинный
    for cand in [64, 58, 52, 48, 44]:
        f_cand = PSerif("SemiBold", cand)
        lines = _wrap(title, f_cand, W - 2*PAD_X - 20, d)
        if len(lines) <= 2:
            f_t = f_cand
            break
    lines = _wrap(title, f_t, W - 2*PAD_X - 20, d)
    for L in lines:
        tw = _text_w(d, L, f_t)
        d.text(((W - tw) // 2, y), L, font=f_t, fill=DEEP_GREEN)
        y += f_t.size + 10

    # underline
    _underline(d, y + 12, width_frac=0.28, color=SAGE, thickness=3)
    y += 40

    # body
    if sl.get("body"):
        f_b = PSans(400, 26)
        blines = _wrap(sl["body"], f_b, W - 2*PAD_X - 40, d)
        by = y + 10
        for L in blines:
            tw = _text_w(d, L, f_b)
            d.text(((W - tw) // 2, by), L, font=f_b, fill=SUB)
            by += 36

    # Круг с dotted border + stat_big
    if sl.get("stat_big"):
        cx, cy = W // 2, 900
        R = 220
        _dotted_ellipse(d, cx-R, cy-R, cx+R, cy+R, DEEP_GREEN, dot_r=3, gap=12)

        if sl.get("stat_top"):
            f_top = PSans(500, 20)
            top_lines = sl["stat_top"].split("\n")
            # Ставим сверху так, чтобы весь блок вместился в круг
            block_h = len(top_lines) * 26
            ty = cy - 90 - block_h
            for L in top_lines:
                tw = _text_w(d, L, f_top)
                d.text(((W - tw) // 2, ty), L, font=f_top, fill=SUB)
                ty += 26

        # Большой stat italic
        f_big = PSerif("Italic", 60)
        # Автосайз чтобы влезло в круг с отступом
        for cand in [64, 58, 52, 46, 40]:
            f_cand = PSerif("Italic", cand)
            if _text_w(d, sl["stat_big"], f_cand) <= R*1.5:
                f_big = f_cand
                break
        tw = _text_w(d, sl["stat_big"], f_big)
        d.text(((W - tw) // 2, cy - f_big.size // 2), sl["stat_big"],
               font=f_big, fill=DEEP_GREEN)

        if sl.get("stat_sub"):
            f_sub = PSans(400, 20)
            sub_lines = sl["stat_sub"].split("\n")
            sy = cy + f_big.size // 2 + 20
            for L in sub_lines:
                tw = _text_w(d, L, f_sub)
                d.text(((W - tw) // 2, sy), L, font=f_sub, fill=SUB)
                sy += 26

    # footer_line1 - Sans
    if sl.get("footer_line1"):
        f_f = PSans(400, 22)
        flines = _wrap(sl["footer_line1"], f_f, W - 2*PAD_X, d)
        fy = 1140
        for L in flines:
            tw = _text_w(d, L, f_f)
            d.text(((W - tw) // 2, fy), L, font=f_f, fill=SUB)
            fy += 30

    # footer_highlight - Serif Italic Deep Green
    if sl.get("footer_highlight"):
        f_h = PSerif("Italic", 26)
        hlines = _wrap(sl["footer_highlight"], f_h, W - 2*PAD_X, d)
        hy = 1230
        for L in hlines:
            tw = _text_w(d, L, f_h)
            d.text(((W - tw) // 2, hy), L, font=f_h, fill=DEEP_GREEN)
            hy += 34

    _handle_footer(img, d, post["handle"])
    return img


# ---------- Slide: cta ----------

def slide_cta(post, sl):
    img = Image.new("RGB", (W, H), BONE)
    d = ImageDraw.Draw(img)

    # Eyebrow - mono с точкой (аналог cover)
    eyebrow = sl.get("eyebrow") or "ПОДРОБНЕЕ"
    f_e = PMono("Medium", 24)
    tw = _text_w(d, eyebrow, f_e, spacing=10)
    cx0 = (W - tw - 32) // 2
    cy0 = PAD_Y + 60
    d.ellipse([cx0, cy0 - 5, cx0 + 10, cy0 + 5], fill=DEEP_GREEN)
    d.text((cx0 + 24, cy0 - 12), eyebrow, font=f_e, fill=DEEP_GREEN, spacing=10)

    # Заголовок Serif Bold CAPS двухцветный
    title = sl["title"].upper()
    lines = title.split("\n")
    y = 380
    n = len(lines)
    for i, L in enumerate(lines):
        # Автосайз
        f_use = None
        for cand in [80, 72, 64, 58, 52]:
            f_cand = PSerif("Bold", cand)
            if _text_w(d, L, f_cand) <= W - 2*PAD_X - 60:
                f_use = f_cand
                break
        if f_use is None:
            f_use = PSerif("Bold", 52)
        color = DEEP_GREEN if i == n - 1 else INK
        tw = _text_w(d, L, f_use)
        d.text(((W - tw) // 2, y), L, font=f_use, fill=color)
        y += f_use.size + 12

    # underline тонкая
    _underline(d, y + 30, width_frac=0.28, color=SAGE, thickness=3)

    # Стрелка вправо - ниже underline, по центру
    arrow_cx = W // 2
    arrow_cy = y + 90
    icon_arrow_right(d, arrow_cx, arrow_cy, size=90,
                     color=DEEP_GREEN, width=5)

    # Handle Sans Bold с иконкой Telegram/Instagram в круге
    if sl.get("handle"):
        f_h = PSans(700, 40)
        handle = sl["handle"]
        tw = _text_w(d, handle, f_h)
        # Кружок + текст рядом
        r = 32
        block_w = r*2 + 20 + tw
        block_x = (W - block_w) // 2
        block_y = y + 210
        icon_send_circle(d, block_x + r, block_y + r, r=r,
                         color=DEEP_GREEN, width=3)
        d.text((block_x + r*2 + 20, block_y + 8), handle,
               font=f_h, fill=INK)

    # URL Mono мелким внизу
    if sl.get("url"):
        f_u = PMono("Regular", 24)
        tw = _text_w(d, sl["url"], f_u, spacing=6)
        d.text(((W - tw) // 2, H - 220), sl["url"],
               font=f_u, fill=SUB, spacing=6)

    _handle_footer(img, d, post["handle"])
    return img


RENDERERS = {
    "cover":   slide_cover,
    "quote":   slide_quote,
    "content": slide_content,
    "cta":     slide_cta,
}

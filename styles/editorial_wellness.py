"""
Style: Editorial Wellness (референс: weda.health, journal-эстетика).
Warm Tan градиент + Ivory белый текст + IBM Plex Serif Italic + dotted decoration.
Формат: 1080x1350 (portrait 4:5, IG feed max).

Не запускай этот файл напрямую - используй `python scripts/render.py --style editorial_wellness`.
"""
from PIL import Image, ImageDraw, ImageFont
import os, math

# Палитра
TAN_BG      = (0x8A, 0x74, 0x5C)
TAN_DEEP    = (0x5C, 0x4C, 0x3B)
IVORY       = (0xF4, 0xEF, 0xE6)
IVORY_SOFT  = (0xEF, 0xE7, 0xD8)
AMBER       = (0xB8, 0x96, 0x6A)
INK         = (0x2A, 0x24, 0x1E)

W, H = 1080, 1350
PAD_X, PAD_Y = 80, 96

STYLE_NAME = "editorial_wellness"
DESCRIPTION = "Warm tan + Serif Italic + dotted decoration. Референс weda.health."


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


def _dotted_line(draw, x1, y1, x2, y2, color, dot_r=2, gap=8):
    dx = x2 - x1; dy = y2 - y1
    dist = math.hypot(dx, dy)
    if dist == 0: return
    steps = int(dist / gap)
    for i in range(steps + 1):
        t = i / max(steps, 1)
        cx = x1 + dx * t; cy = y1 + dy * t
        draw.ellipse([cx-dot_r, cy-dot_r, cx+dot_r, cy+dot_r], fill=color)

def _dotted_rect(draw, x1, y1, x2, y2, color, dot_r=2, gap=10):
    _dotted_line(draw, x1, y1, x2, y1, color, dot_r, gap)
    _dotted_line(draw, x2, y1, x2, y2, color, dot_r, gap)
    _dotted_line(draw, x1, y2, x2, y2, color, dot_r, gap)
    _dotted_line(draw, x1, y1, x1, y2, color, dot_r, gap)

def _dotted_ellipse(draw, x1, y1, x2, y2, color, dot_r=2, gap=8):
    cx = (x1+x2)/2; cy = (y1+y2)/2
    rx = (x2-x1)/2; ry = (y2-y1)/2
    perim = math.pi * (3*(rx+ry) - math.sqrt((3*rx+ry)*(rx+3*ry)))
    steps = int(perim / gap)
    for i in range(steps):
        theta = 2 * math.pi * i / steps
        x = cx + rx * math.cos(theta)
        y = cy + ry * math.sin(theta)
        draw.ellipse([x-dot_r, y-dot_r, x+dot_r, y+dot_r], fill=color)

def _gradient_bg(img, top_color, bottom_color):
    w, h = img.size
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / h
        r = int(top_color[0] * (1-t) + bottom_color[0] * t)
        g = int(top_color[1] * (1-t) + bottom_color[1] * t)
        b = int(top_color[2] * (1-t) + bottom_color[2] * t)
        d.line([(0, y), (w, y)], fill=(r, g, b))

def _frame_bottom_logo(img, d, handle):
    y = H - 60
    r = 10
    d.ellipse([PAD_X, y-r, PAD_X+2*r, y+r], outline=IVORY, width=2)
    d.text((PAD_X + 34, y - 12), handle,
           font=PSerif("LightItalic", 24), fill=IVORY)

def _center_text(d, text, font, y, color):
    bb = d.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    d.text(((W - tw) // 2, y), text, font=font, fill=color)


def slide_cover(post, sl):
    img = Image.new("RGB", (W, H), TAN_BG)
    _gradient_bg(img, (0x94, 0x7E, 0x63), (0x78, 0x64, 0x4E))
    d = ImageDraw.Draw(img)

    if sl.get("eyebrow"):
        tag = sl["eyebrow"]
        f = PMono("Medium", 22)
        bb = d.textbbox((0, 0), tag, font=f)
        tw = bb[2] - bb[0]
        d.text(((W - tw) // 2, PAD_Y + 20), tag, font=f, fill=AMBER, spacing=14)
        _dotted_line(d, (W-tw)//2 - 20, PAD_Y+70, (W+tw)//2 + 20, PAD_Y+70,
                     IVORY, dot_r=2, gap=8)

    title = sl["title"]
    y0 = 340
    for line in title.split("\n"):
        f = PSerif("Italic", 82)
        bb = d.textbbox((0, 0), line, font=f)
        tw = bb[2] - bb[0]
        d.text(((W - tw) // 2, y0), line, font=f, fill=IVORY)
        y0 += 108

    cx, cy = W // 2, y0 + 50
    d.ellipse([cx-6, cy-6, cx+6, cy+6], fill=AMBER)
    _dotted_line(d, cx-140, cy, cx-30, cy, IVORY, dot_r=2, gap=8)
    _dotted_line(d, cx+30, cy, cx+140, cy, IVORY, dot_r=2, gap=8)

    if sl.get("credit"):
        f = PSerif("LightItalic", 30)
        bb = d.textbbox((0, 0), sl["credit"], font=f)
        tw = bb[2] - bb[0]
        d.text(((W - tw) // 2, H - 220), sl["credit"], font=f, fill=IVORY_SOFT)

    _frame_bottom_logo(img, d, post["handle"])
    return img


def slide_quote(post, sl):
    img = Image.new("RGB", (W, H), TAN_BG)
    _gradient_bg(img, (0x8A, 0x74, 0x5C), (0x74, 0x60, 0x4B))
    d = ImageDraw.Draw(img)

    f_q = PSerif("Italic", 52)
    y0 = 200

    if sl.get("line1"):
        _center_text(d, sl["line1"], f_q, y0, IVORY); y0 += 78
    if sl.get("line2"):
        _center_text(d, sl["line2"], f_q, y0, IVORY); y0 += 100

    if sl.get("highlight"):
        highlight = sl["highlight"]
        bb = d.textbbox((0, 0), highlight, font=f_q)
        hw = bb[2] - bb[0]
        hx = (W - hw) // 2
        d.text((hx, y0), highlight, font=f_q, fill=IVORY)
        _dotted_ellipse(d, hx - 30, y0 - 10, hx + hw + 30, y0 + 78,
                        AMBER, dot_r=3, gap=10)
        y0 += 90

    if sl.get("line3"):
        _center_text(d, sl["line3"], f_q, y0, IVORY); y0 += 100

    if sl.get("note"):
        note_font = PSans(400, 24)
        lines = _wrap(sl["note"], note_font, 480, d)
        ny = 780
        for L in lines:
            d.text((PAD_X + 20, ny), L, font=note_font, fill=IVORY_SOFT)
            ny += 34

    if sl.get("footer"):
        f_f = PSerif("Italic", 40)
        lines = _wrap(sl["footer"], f_f, W - 2*PAD_X, d)
        fy = H - 260
        for L in lines:
            _center_text(d, L, f_f, fy, IVORY); fy += 56

    _frame_bottom_logo(img, d, post["handle"])
    return img


def slide_content(post, sl):
    img = Image.new("RGB", (W, H), TAN_BG)
    _gradient_bg(img, (0x94, 0x7E, 0x63), (0x76, 0x62, 0x4C))
    d = ImageDraw.Draw(img)

    if sl.get("eyebrow"):
        tag_txt = "!  " + sl["eyebrow"] + ":"
        f_e = PSerif("Italic", 32)
        bb = d.textbbox((0, 0), tag_txt, font=f_e)
        ex = (W - (bb[2]-bb[0])) // 2
        d.text((ex, 130), tag_txt, font=f_e, fill=IVORY)

    title = sl["title"]
    f_t = PSerif("Italic", 60)
    lines = _wrap(title, f_t, W - 2*PAD_X, d)
    y = 200
    for L in lines:
        _center_text(d, L, f_t, y, IVORY); y += 78

    _dotted_rect(d, PAD_X - 20, 100, W - PAD_X + 20, y + 20,
                 IVORY, dot_r=2, gap=10)

    if sl.get("body"):
        f_b = PSans(400, 28)
        lines = _wrap(sl["body"], f_b, W - 2*PAD_X, d)
        y = y + 80
        for L in lines:
            _center_text(d, L, f_b, y, IVORY_SOFT); y += 40

    if sl.get("stat_big"):
        cx, cy = W // 2, 830
        R = 200
        _dotted_ellipse(d, cx-R, cy-R, cx+R, cy+R, IVORY, dot_r=3, gap=12)

        if sl.get("stat_top"):
            f_top = PSans(400, 22)
            ty = cy - 130
            for L in sl["stat_top"].split("\n"):
                _center_text(d, L, f_top, ty, IVORY_SOFT); ty += 28

        f_big = PSerif("Italic", 64)
        _center_text(d, sl["stat_big"], f_big, cy - 30, IVORY)

        if sl.get("stat_sub"):
            f_sub = PSans(400, 22)
            sy = cy + 50
            for L in sl["stat_sub"].split("\n"):
                _center_text(d, L, f_sub, sy, IVORY_SOFT); sy += 28

    if sl.get("footer_line1"):
        f_f = PSans(400, 22)
        lines = _wrap(sl["footer_line1"], f_f, W - 2*PAD_X, d)
        fy = 1090
        for L in lines:
            _center_text(d, L, f_f, fy, IVORY_SOFT); fy += 32

    if sl.get("footer_highlight"):
        f_h = PSerif("Italic", 30)
        lines = _wrap(sl["footer_highlight"], f_h, W - 2*PAD_X, d)
        fy = 1200
        for L in lines:
            _center_text(d, L, f_h, fy, IVORY); fy += 40

    _frame_bottom_logo(img, d, post["handle"])
    return img


def slide_cta(post, sl):
    img = Image.new("RGB", (W, H), TAN_BG)
    _gradient_bg(img, (0x8A, 0x74, 0x5C), (0x5C, 0x4C, 0x3B))
    d = ImageDraw.Draw(img)

    y = 380
    for L in sl["title"].split("\n"):
        f = PSerif("Italic", 72)
        bb = d.textbbox((0, 0), L, font=f)
        tw = bb[2] - bb[0]
        d.text(((W - tw) // 2, y), L, font=f, fill=IVORY)
        y += 96

    cx, cy = W // 2, y + 30
    d.ellipse([cx-6, cy-6, cx+6, cy+6], fill=AMBER)

    if sl.get("handle"):
        f_h = PMono("Medium", 40)
        bb = d.textbbox((0, 0), sl["handle"], font=f_h)
        tw = bb[2] - bb[0]
        d.text(((W - tw) // 2, cy + 80), sl["handle"], font=f_h, fill=AMBER, spacing=8)

    if sl.get("url"):
        f_u = PMono("Regular", 24)
        bb = d.textbbox((0, 0), sl["url"], font=f_u)
        tw = bb[2] - bb[0]
        d.text(((W - tw) // 2, cy + 150), sl["url"], font=f_u, fill=IVORY_SOFT, spacing=6)

    _frame_bottom_logo(img, d, post["handle"])
    return img


RENDERERS = {
    "cover":   slide_cover,
    "quote":   slide_quote,
    "content": slide_content,
    "cta":     slide_cta,
}

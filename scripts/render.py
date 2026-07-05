"""
Универсальный рендерер карусели.

Использование:
    python scripts/render.py --style editorial_wellness --content examples/perimenopause.py

Или (dev):
    python scripts/render.py --style editorial_wellness --content examples/perimenopause.py --out output/

Выход: PNG-файлы 1080x1350 в папке output/<slug>/
"""
import argparse
import importlib.util
import os
import sys

# Позволяем импортировать styles/ из корня проекта
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, ROOT)

from styles import get_style  # noqa: E402


def _load_content(path):
    """Импортирует .py-файл с переменной POST."""
    spec = importlib.util.spec_from_file_location("content", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, "POST"):
        raise ValueError(f"В {path} нет переменной POST")
    return mod.POST


def main():
    parser = argparse.ArgumentParser(description="Render IG carousel по шаблону.")
    parser.add_argument("--style", required=True,
                        help="Имя стиля (editorial_wellness, ...)")
    parser.add_argument("--content", required=True,
                        help="Путь к .py с переменной POST")
    parser.add_argument("--out", default=None,
                        help="Куда сохранить PNG (default: output/<slug>/)")
    args = parser.parse_args()

    post = _load_content(args.content)
    style = get_style(args.style)

    slug = post.get("slug") or os.path.splitext(os.path.basename(args.content))[0]
    out_dir = args.out or os.path.join(ROOT, "output", f"{slug}_{args.style}")
    os.makedirs(out_dir, exist_ok=True)

    total = len(post["slides"])
    print(f"Style:   {args.style}")
    print(f"Content: {args.content}")
    print(f"Slides:  {total}")
    print(f"Output:  {out_dir}\n")

    for i, sl in enumerate(post["slides"], 1):
        kind = sl.get("kind")
        renderer = style.RENDERERS.get(kind)
        if not renderer:
            print(f"  {i:02d}. skip - unknown kind '{kind}'")
            continue
        img = renderer(post, sl)
        out_path = os.path.join(out_dir, f"{i:02d}_{kind}.png")
        img.save(out_path, "PNG", optimize=True)
        print(f"  {i:02d}. saved: {i:02d}_{kind}.png")

    print(f"\nDONE  ->  {out_dir}")


if __name__ == "__main__":
    main()

# Preview

Все 5 стилей, применённых к одному контенту (`examples/perimenopause.py`).

Хочешь увидеть — открой любую подпапку, смотри `01_cover.png` → `02_quote.png` → `03_content.png` → `04_cta.png`.

| Папка | Стиль | Vibe |
|---|---|---|
| `editorial_wellness/` | Warm tan + Serif Italic + dotted decoration | weda.health, editorial magazine |
| `lab_carbon/` | Carbon + Amber + IBM Plex Serif Light | Bryan Johnson Blueprint, Whoop lab-report |
| `medical_educator/` | Bone + Deep Green + Serif Bold CAPS + checkmark icons | food_biochemistry, интегративный врач |
| `bold_statement/` | Amber full-bleed + огромный Serif Italic Carbon | Вирусные цитаты, ключевые числа, memorable posts |
| `minimal_scientific/` | Pure white + Charcoal Serif + Mono footnotes | arxiv/BMJ preprint, для научных разборов |

Формат каждого PNG: **1080x1350** (portrait 4:5, IG feed max).

Хочешь свой пост в одном из стилей? Копируй `examples/perimenopause.py`, меняй `POST`, запускай:

```
python scripts/render.py --style <название_стиля> --content examples/my_post.py
```

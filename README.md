# biohack-carousels

Генератор Instagram-каруселей для биохакинг-контента. Работает по шаблонам - ты пишешь текст в Python-файле, скрипт рендерит готовые PNG 1080x1350 в разных визуальных стилях.

Идея: не сидеть каждый раз в Canva часами. Один раз настроил бренд-стиль - дальше 20 минут на карусель из 9 слайдов, только контент меняешь.

## Быстрый старт

```bash
# 1. Клонировать
git clone https://github.com/VSMblSLE/biohack-carousels.git
cd biohack-carousels

# 2. Установить зависимость (только Pillow)
pip install -r requirements.txt

# 3. Проверить на встроенном примере
python scripts/render.py --style editorial_wellness --content examples/perimenopause.py

# Результат в output/perimenopause_editorial_wellness/
```

## Как сделать свою карусель

1. Скопируй `examples/perimenopause.py` в новый файл, например `my_post.py`
2. Отредактируй `POST` под свой контент (см. секцию «Схема POST» ниже)
3. Запусти рендер:

```bash
python scripts/render.py --style editorial_wellness --content my_post.py
```

PNG-файлы появятся в `output/<slug>_<style>/`. Заливай их в Instagram carousel в порядке `01_...png → 02_...png → ...`.

## Доступные стили

Все 5 готовы. Превью каждого - в `preview/<style>/`.

| Style | Референс | Vibe | Для каких тем |
|---|---|---|---|
| **editorial_wellness** | weda.health | Тёплый tan градиент, крупный Serif Italic, dotted decoration | Разборы, философские посты о здоровье, женская аудитория |
| **lab_carbon** | Bryan Johnson / Whoop | Carbon + Amber + IBM Plex Serif Light, lab-эстетика | Строгие протоколы, биомаркеры, science-heavy разборы |
| **medical_educator** | food_biochemistry | Bone + Deep Green, Serif Bold CAPS + checkmark icons | Разборы добавок, «как читать анализы», интегративный врач |
| **bold_statement** | Bryan Johnson quotes | Amber full-bleed, огромный Serif Italic Carbon | Вирусные хуки, цитаты, ключевые числа, memorable posts |
| **minimal_scientific** | arxiv / BMJ preprint | Pure white + Charcoal Serif + Mono footnotes | Сложные научные разборы с графиками, для «нёрдов» |

## Схема POST

```python
POST = {
    "slug":   "my-post",              # для имени папки output/
    "handle": "vitaly.biohack",       # твой @ - на всех слайдах в подписи
    "topic":  "ТЕМА В КАПСЕ",         # eyebrow-тег для cover
    "slides": [
        # Каждый слайд - dict с полем "kind":
        {"kind": "cover",   ...},     # обложка карусели
        {"kind": "quote",   ...},     # цитата с highlighted частью
        {"kind": "content", ...},     # разбор темы, с stat в круге
        {"kind": "cta",     ...},     # финальный призыв
    ],
}
```

### Kind: `cover`

```python
{
    "kind":    "cover",
    "eyebrow": "РАЗБОР",              # мелким моно сверху
    "title":   "Заголовок\nв 2-3\nстроки",  # \n = перенос
    "credit":  "Vitaly Biohack",      # italic внизу
}
```

### Kind: `quote`

```python
{
    "kind":      "quote",
    "line1":     "Первая строка",
    "line2":     "продолжение",
    "highlight": "выделенная часть",  # обведётся dotted овалом
    "line3":     "хвост",
    "note":      "Заметка мельче в углу.",
    "footer":    "Крупный italic внизу.",
}
```

### Kind: `content`

```python
{
    "kind":             "content",
    "eyebrow":          "АНАЛИЗ",         # ! АНАЛИЗ: над заголовком
    "title":            "Название",
    "body":             "Подводка мельче.",
    "stat_top":         "Подпись сверху\nстатистики",
    "stat_big":         "в 5-10 раз",     # ключевое число italic
    "stat_sub":         "подпись снизу\nстатистики",
    "footer_line1":     "Пояснение мелким.",
    "footer_highlight": "Ключевой вывод italic.",
}
```

### Kind: `cta`

```python
{
    "kind":   "cta",
    "title":  "Финальный\nпризыв",
    "handle": "@vitaly.biohack",       # amber моно
    "url":    "t.me/vitaly.biohack",   # мелким
}
```

## Работа через Claude Code

В корне проекта есть `CLAUDE.md` с инструкцией для агента. Просто открой этот репозиторий в Claude Code и напиши агенту в чат:

> Сделай карусель про X в стиле editorial_wellness. Вот текст: ...

Агент сам создаст `.py`-файл с контентом в `examples/`, запустит рендер, покажет тебе PNG.

## Технические детали

- Формат: **1080x1350** (portrait 4:5, Instagram feed max)
- Шрифты: **IBM Plex Serif / Sans / Mono** (лежат в `assets/fonts/`, native кириллица)
- Единственная зависимость: **Pillow**
- Работает на Windows / macOS / Linux
- Никакого интернета, никакой Canva, никаких лишних SaaS

## Roadmap

- [x] `editorial_wellness` (weda.health-style)
- [x] `lab_carbon` (Bryan Johnson / Whoop-style)
- [x] `medical_educator` (food_biochemistry-style)
- [x] `bold_statement` (viral quote-style)
- [x] `minimal_scientific` (arxiv/BMJ preprint-style)
- [ ] PDF-guide generator (несколько стилей)
- [ ] Story-версия 1080x1920 для тех же шаблонов

## Лицензия

MIT. Используй как хочешь.

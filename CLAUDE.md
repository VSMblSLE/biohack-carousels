# CLAUDE.md - руководство для агента

Это `biohack-carousels`, генератор Instagram-каруселей 1080x1350 по шаблонам. Пользователь даёт тебе текст поста - ты создаёшь `.py`-файл с контентом, рендеришь через `scripts/render.py`, показываешь готовые PNG.

## Правила общения

- **Отвечай по-русски.**
- Стиль talk-normal: без AI-воды, без «итого/коротко», без длинных тире (только дефис-минус `-`), без тильды (~) как знак «примерно».
- Пользователь не новичок - технические термины ок.

## Архитектура

```
biohack-carousels/
├── assets/fonts/          # IBM Plex TTF (не трогать, лежат в git)
├── styles/                # Один .py на стиль. Каждый экспортирует RENDERERS = {kind: fn}
│   ├── editorial_wellness.py    ← готов (weda.health)
│   ├── lab_carbon.py            ← готов (Bryan Johnson / Whoop)
│   ├── medical_educator.py      ← готов (food_biochemistry)
│   ├── bold_statement.py        ← готов (viral quotes)
│   └── minimal_scientific.py    ← готов (arxiv preprint)
├── examples/              # Готовые POST-словари
├── scripts/render.py      # Универсальный CLI-рендерер
├── output/                # Куда падают PNG (в .gitignore)
└── requirements.txt       # Pillow==*
```

## Как выглядит POST-схема

Каждый пост - Python-файл в `examples/` с переменной `POST = {...}`:

```python
POST = {
    "slug":   "my-topic",             # имя папки в output/
    "handle": "vitaly.biohack",       # подпись бренда на каждом слайде
    "topic":  "ТЕМА",                 # eyebrow для cover
    "slides": [
        {"kind": "cover",   ...},
        {"kind": "quote",   ...},
        {"kind": "content", ...},
        {"kind": "cta",     ...},
    ],
}
```

Полная схема каждого `kind` - в `README.md`, секция «Схема POST». Читай её перед созданием нового контента.

## Типовой поток работы

Пользователь скидывает текст. Твои шаги:

1. **Спроси стиль**, если не указан. Дефолт для биохакинг-разборов - `editorial_wellness`. Для строгих научных - `lab_carbon` (когда будет готов).
2. **Разложи текст по слайдам.** Обычно 4-9 слайдов:
   - слайд 1: cover (заголовок карусели)
   - слайд 2: hook / quote (главный тезис)
   - слайды 3-N: content (разбор по частям)
   - последний: cta (закрытый канал / гайд / handle)
3. **Создай файл** `examples/<slug>.py` с готовым `POST`.
4. **Запусти рендер:**

   ```powershell
   python scripts/render.py --style editorial_wellness --content examples/<slug>.py
   ```

5. **Покажи пользователю** первые 2-3 PNG через Read tool. Если что-то не так - правь POST, не сам PIL-код.
6. **Не редактируй `styles/*.py`** без явной просьбы. Это шаблоны бренда - они стабильны.

## Ключевые правила контента

- **Не выдумывай науку.** Если пользователь даёт текст - используй verbatim. Не добавляй PMID, не пиши «доказано что», если этого нет в источнике.
- **Не инфоцыгань.** Запрещено: «закрытый клуб», «миллион за неделю», «10 потоков», «единственный способ». Стиль автора - lab, evidence-based.
- **Не длинное тире.** Используй только дефис-минус `-`. Средние тире и тильды тоже под запретом. Правило зашито в стиль бренда.
- **Amber highlight - для одного акцента на слайд**, не для двух. Если пользователь просит выделить много - выбери самое важное.

## Что делать при добавлении нового стиля

Если пользователь просит добавить новый стиль:

1. Создай `styles/<name>.py` с той же структурой:
   - Константы палитры (5-7 цветов)
   - Хелперы (шрифты, wrap, decorative shapes)
   - Функции `slide_cover / slide_quote / slide_content / slide_cta`
   - В конце: `RENDERERS = {"cover": slide_cover, ...}`
2. Добавь в `styles/__init__.py` в словарь `AVAILABLE`
3. Обнови README `## Доступные стили` секцию
4. Прогони на `examples/perimenopause.py` чтобы убедиться что базовая тема работает

**Не изобретай новую POST-схему.** Все стили должны принимать одни и те же поля - тогда пользователь пишет контент раз, а применяет к любому стилю.

## Полезные команды

```powershell
# Проверить что всё работает после клонирования
python scripts/render.py --style editorial_wellness --content examples/perimenopause.py

# Быстрая проверка на своих данных
python scripts/render.py --style editorial_wellness --content examples/my.py --out output/quick

# Список стилей (из Python)
python -c "from styles import AVAILABLE; print(list(AVAILABLE))"
```

## Куда НЕ лезть

- `assets/fonts/` - шрифты фиксированы, не заменять
- `output/` - генерируется, в .gitignore
- Существующие `styles/*.py` без запроса пользователя

## Если что-то не работает

- **Ошибка про шрифт** - проверь что `assets/fonts/*.ttf` на месте. Если нет, скачай IBM Plex с https://github.com/IBM/plex/releases
- **PNG получается пустой / чёрный** - убедись что `slides` в POST не пустой и у каждого слайда есть `"kind"`
- **Кириллица квадратами** - шрифт не загрузился, проверь путь в `_fonts_dir()`

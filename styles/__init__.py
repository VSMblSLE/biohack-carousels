"""Registry всех доступных стилей карусели."""
from importlib import import_module

AVAILABLE = {
    "editorial_wellness":  "editorial_wellness",
    # 'lab_carbon':        'lab_carbon',           # placeholder
    # 'medical_educator':  'medical_educator',     # placeholder
    # 'bold_statement':    'bold_statement',       # placeholder
    # 'minimal_scientific':'minimal_scientific',   # placeholder
}

def get_style(name):
    if name not in AVAILABLE:
        raise ValueError(
            f"Стиль '{name}' не найден. Доступные: {list(AVAILABLE.keys())}"
        )
    module_name = AVAILABLE[name]
    return import_module(f"styles.{module_name}")

"""Modelo de características y variantes de la línea de productos AulaStock.

Una sola base de código, dos variantes. Cada variante es un conjunto de
banderas (feature flags) que se valida contra FEATURE_MODEL:

  - mandatory: la característica debe estar activa en todas las variantes.
  - requires:  lista de características que deben estar activas si esta lo está.

Para añadir una característica nueva:
  1. declárela en FEATURE_MODEL,
  2. agregue su bandera en cada variante,
  3. léala en settings.py y úsela en urls.py / plantillas con un condicional,
  4. ejecute `python manage.py validar_variantes`.
"""

FEATURE_MODEL = {
    'ENABLE_INVENTORY': {'label': 'Inventario CRUD', 'mandatory': True, 'requires': []},
    'ENABLE_REPORTS': {'label': 'Reportes por categoría', 'mandatory': False, 'requires': []},
    'ENABLE_EXPORT': {'label': 'Exportación CSV', 'mandatory': False, 'requires': ['ENABLE_REPORTS']},
    'ENABLE_NOTIFICATIONS': {'label': 'Alertas de stock bajo', 'mandatory': False, 'requires': []},
}

# Claves de una variante que no son banderas.
META_KEYS = {'NAME'}

# Variante A: sistema básico (solo el núcleo de inventario).
PRODUCT_A = {
    'NAME': 'AulaStock Básico',
    'ENABLE_INVENTORY': True,
    'ENABLE_REPORTS': False,
    'ENABLE_EXPORT': False,
    'ENABLE_NOTIFICATIONS': False,
}

# Variante B: sistema completo (núcleo + reportes + exportación + alertas).
PRODUCT_B = {
    'NAME': 'AulaStock Completo',
    'ENABLE_INVENTORY': True,
    'ENABLE_REPORTS': True,
    'ENABLE_EXPORT': True,
    'ENABLE_NOTIFICATIONS': True,
}

VARIANTS = {'A': PRODUCT_A, 'B': PRODUCT_B}
DEFAULT_VARIANT = 'B'


def validate_variant(code, cfg, model=FEATURE_MODEL):
    """Devuelve la lista de errores de una variante (vacía si es válida)."""
    errores = []
    for flag in model:
        if flag not in cfg:
            errores.append(f'{code}: falta la bandera {flag}')
    for key in cfg:
        if key not in model and key not in META_KEYS:
            errores.append(f'{code}: bandera desconocida {key}')
    for flag, spec in model.items():
        if flag not in cfg:
            continue
        valor = cfg[flag]
        if not isinstance(valor, bool):
            errores.append(f'{code}: {flag} debe ser True o False')
            continue
        if spec['mandatory'] and not valor:
            errores.append(f'{code}: {flag} es obligatoria y está desactivada')
        if valor:
            for dep in spec['requires']:
                if cfg.get(dep) is not True:
                    errores.append(f'{code}: {flag} requiere {dep}')
    return errores


def validate_all(variants=None, model=FEATURE_MODEL):
    """Valida todas las variantes y que no existan dos con las mismas características."""
    variants = VARIANTS if variants is None else variants
    errores = []
    vistas = {}
    for code, cfg in variants.items():
        errores.extend(validate_variant(code, cfg, model))
        firma = tuple(cfg.get(flag) for flag in model)
        if firma in vistas:
            errores.append(f'{code}: tiene las mismas características que {vistas[firma]}')
        else:
            vistas[firma] = code
    return errores

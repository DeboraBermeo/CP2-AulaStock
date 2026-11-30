# Gestión de la variabilidad en AulaStock

AulaStock es una línea de productos con **una sola base de código** y **dos variantes**. La variante activa se elige con la variable de entorno `PRODUCT_VARIANT` (`A` o `B`). La variante por defecto es `B`.

## Modelo de características

Definido en `project/config_product.py` (`FEATURE_MODEL`):

| Bandera | Característica | Tipo | Requiere |
|---|---|---|---|
| `ENABLE_INVENTORY` | Inventario CRUD | Obligatoria | - |
| `ENABLE_REPORTS` | Reportes por categoría | Opcional | - |
| `ENABLE_EXPORT` | Exportación CSV | Opcional | `ENABLE_REPORTS` |
| `ENABLE_NOTIFICATIONS` | Alertas de stock bajo | Opcional | - |

## Variantes

| Característica | A (AulaStock Básico) | B (AulaStock Completo) |
|---|---|---|
| Inventario CRUD | Sí | Sí |
| Reportes por categoría | No | Sí |
| Exportación CSV | No | Sí |
| Alertas de stock bajo | No | Sí |

## Mecanismo de variabilidad

- Cada variante es un conjunto de banderas (feature flags) en `config_product.py`.
- Los módulos opcionales (`reportes/` y `notificaciones/`) solo se instalan y enrutan si su bandera está activa.
- No existen carpetas ni ramas por variante: ambas salen del mismo repositorio y de la misma imagen Docker.

## Validación automatizada

```powershell
python manage.py validar_variantes
```

El comando comprueba que:

1. No falte ninguna bandera ni exista una desconocida.
2. Todos los valores sean `True` o `False`.
3. Las características obligatorias estén activas.
4. Se cumplan las dependencias (la exportación CSV requiere los reportes).
5. No haya dos variantes idénticas.

## Ejecución local por variante (SQLite)

```powershell
$env:PRODUCT_VARIANT="A"   # o "B"
python manage.py test --settings=project.settings_local -v 2
python manage.py migrate --settings=project.settings_local
python manage.py seed_demo --settings=project.settings_local
python manage.py runserver --settings=project.settings_local
```

Resultados esperados: variante A con 39 pruebas, 8 omitidas; variante B con 39 pruebas, ninguna omitida.

## Cómo añadir una característica nueva

1. Declararla en `FEATURE_MODEL`.
2. Agregar su bandera en cada variante.
3. Condicionar su instalación en `settings.py` y sus rutas en `urls.py` o en las plantillas.
4. Ejecutar `python manage.py validar_variantes`.
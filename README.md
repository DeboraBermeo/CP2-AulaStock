# AulaStock — Línea de productos con CI/CD

Sistema de inventario de equipos de laboratorio (Django + PostgreSQL) que se entrega en **dos variantes a partir de una sola base de código**. Proyecto del Componente Práctico 2 de Gestión de la Configuración de Software (UNEMI).

## Variantes

| Característica | Tipo | A (Básico) | B (Completo) |
|---|---|:-:|:-:|
| Inventario CRUD (`app`) | obligatoria | Sí | Sí |
| Reportes por categoría (`reportes`) | opcional | No | Sí |
| Exportación CSV | opcional, requiere Reportes | No | Sí |
| Alertas de stock bajo (`notificaciones`) | opcional | No | Sí |

- El modelo de características y las variantes están en `project/config_product.py`.
- La variante activa se elige con la variable de entorno `PRODUCT_VARIANT` (`A` o `B`).
- `settings.py` valida la variante al arrancar; con una configuración inválida la app no inicia.
- `python manage.py validar_variantes` imprime la matriz de características y falla si alguna variante incumple el modelo (CI lo ejecuta en el job `validate`).
- Las apps opcionales solo se instalan y sus rutas solo existen si la variante las activa (`project/urls.py`, `reportes/urls.py`).

## Ejecutar en local

**Con Docker** (recomendado, usa PostgreSQL):
```powershell
Copy-Item .env.example .env      # cambia DJANGO_SECRET_KEY y POSTGRES_PASSWORD
docker compose up -d --build --wait
docker compose exec web python manage.py seed_demo
docker compose exec web python manage.py test
```
Abrir http://localhost:8000. Para cambiar de variante, edita `PRODUCT_VARIANT` en `.env` y repite `docker compose up -d --build --wait`.

Las dos variantes a la vez (puertos 8001 y 8002):
```powershell
$env:PRODUCT_VARIANT="A"; $env:APP_PORT="8001"; docker compose -p aulastock_a up -d --build --wait
$env:PRODUCT_VARIANT="B"; $env:APP_PORT="8002"; docker compose -p aulastock_b up -d --build --wait
```

**Sin Docker** (SQLite, solo para revisar rápido):
```powershell
py -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:PRODUCT_VARIANT="A"
python manage.py migrate --settings=project.settings_local
python manage.py test --settings=project.settings_local
python manage.py runserver --settings=project.settings_local
```

## Pipeline (`.github/workflows/ci.yml`)

| Job | Cuándo | Qué hace |
|---|---|---|
| `validate` | siempre | `validar_variantes` + `check` de A y B |
| `test` | tras validate | 39 pruebas con PostgreSQL, matriz A/B, log como artefacto |
| `build` | tras test | imagen Docker + SHA-256 como artefacto descargable |
| `deploy-staging` | tras build | levanta la imagen en el runner para A y B y comprueba `/health/` |
| `deploy-render` | solo push a `main` y todo en verde | dispara el despliegue en Render de A y B y espera a la nueva versión |
| `release` | solo tag `vX.Y.Z` | verifica que el tag = `VERSION` y publica el GitHub Release con artefactos |

Se ejecuta en push a `main`, `develop`, `feature/**`, `fix/**`, en Pull Requests a `main`/`develop` y en tags. Diagrama: `docs/flujo-cicd.png`.

## Estructura
- `project/config_product.py`: modelo de características, variantes y validación.
- `app/`: núcleo (modelo Equipo, CRUD, `/health/`, comandos `seed_demo` y `validar_variantes`).
- `reportes/`, `notificaciones/`: características opcionales.
- `render.yaml`: blueprint de Render (dos servicios desde el mismo repo y Dockerfile).
- `docs/`: modelo de características y diagrama CI/CD (draw.io + PNG).

## Versionado
Versionado semántico en `VERSION` y `CHANGELOG.md`. Ramas: `main` (estable), `develop` (integración), `feature/*` y `fix/*`.

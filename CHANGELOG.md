# Registro de cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y [Versionado Semántico](https://semver.org/lang/es/).

## [Sin publicar]
<!-- Cada Pull Request agrega aquí su cambio. Al publicar v1.1.0, renombrar esta sección a [1.1.0] - AAAA-MM-DD. -->

## [1.0.0] - AAAA-MM-DD
### Añadido
- Inventario CRUD de equipos con Django y PostgreSQL (característica obligatoria).
- Línea de productos con dos variantes, A (básica) y B (completa), elegidas con `PRODUCT_VARIANT`.
- Modelo de características en `project/config_product.py`: obligatorias, opcionales y dependencias.
- Características opcionales: Reportes (`reportes`), Exportación CSV (requiere Reportes) y Alertas de stock bajo (`notificaciones`).
- Validación de variantes: comando `validar_variantes`, comprobación al arrancar y pruebas automatizadas.
- 39 pruebas automatizadas por variante.
- Pipeline de GitHub Actions: validate, test (matriz A/B con PostgreSQL), build (imagen Docker como artefacto), deploy-staging, deploy-render (solo `main`) y release (solo tags).
- Despliegue en Render de las dos variantes desde el mismo repositorio (`render.yaml`).
- Docker y Docker Compose; plantilla de Pull Request.

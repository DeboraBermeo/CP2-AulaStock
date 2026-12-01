# Despliegue continuo de AulaStock

AulaStock publica las variantes A y B desde el mismo repositorio y Dockerfile. La variante que arranca cada servicio se determina con `PRODUCT_VARIANT`.

## Arquitectura CI/CD

El workflow `.github/workflows/ci.yml` ejecuta las etapas en este orden:

1. **validate**: valida el modelo de características y comprueba que las dos variantes arrancan.
2. **test A/B**: ejecuta la suite con PostgreSQL 16 en una matriz; ambas variantes deben finalizar correctamente.
3. **build**: construye una sola imagen Docker común a las dos variantes.
4. **deploy-staging**: levanta esa imagen para A y B en el runner y comprueba `/health/` y la página principal.
5. **deploy-render**: dispara el deploy hook de cada servicio de Render y espera que `/health/` informe estado `ok`, versión esperada y variante correcta.

El flujo es `validate -> test A/B -> build -> deploy-staging -> deploy-render`. `deploy-render` tiene como dependencias directas `validate`, `test`, `build` y `deploy-staging`. Solo se ejecuta en un evento `push` a `main` y cuando todas esas dependencias terminan con éxito. Las pruebas deben pasar en A y B (39 pruebas por variante; A omite las pruebas de características que no incluye).

## Servicios en Render

Se puede crear la base de datos y los dos servicios desde el Blueprint `render.yaml`:

| Servicio | Nombre | `PRODUCT_VARIANT` | Base de datos |
|---|---|---|---|
| Variante A | `aulastock-a` | `A` | `aulastock-db` |
| Variante B | `aulastock-b` | `B` | `aulastock-db` |

Los dos servicios usan el mismo repositorio y Dockerfile, la rama `main` y el health check `/health/`. El Blueprint desactiva el auto-deploy de Render: GitHub Actions lo dispara después de validar y probar el cambio.

Para cada servicio, obtén su **Deploy Hook URL** desde la configuración de Render y copia su URL pública HTTPS. Si configuras los servicios manualmente, establece también `DJANGO_SECRET_KEY` como un valor aleatorio privado y `DATABASE_URL` con la conexión interna a `aulastock-db`. Para B, `LOW_STOCK_THRESHOLD` es opcional y tiene valor predeterminado `5`.

## Configuración en GitHub

En **Settings > Secrets and variables > Actions**, agrega los siguientes valores a nivel de repositorio:

| Tipo | Nombre | Valor |
|---|---|---|
| Secret | `RENDER_DEPLOY_HOOK_A` | Deploy Hook URL del servicio `aulastock-a` |
| Secret | `RENDER_DEPLOY_HOOK_B` | Deploy Hook URL del servicio `aulastock-b` |
| Variable | `RENDER_URL_A` | URL pública HTTPS de `aulastock-a`, sin `/health/` |
| Variable | `RENDER_URL_B` | URL pública HTTPS de `aulastock-b`, sin `/health/` |

Los jobs usan los entornos `render-A` y `render-B`. Si prefieres limitar valores por entorno, créalos en **Settings > Environments** y configura allí el secreto y la variable que correspondan; esos valores de entorno tienen prioridad sobre los del repositorio. No guardes las URL de deploy hook como variables: son credenciales y deben ser Secrets. No se necesita un token personal de GitHub ni un token de API de Render. `DJANGO_SECRET_KEY` y `DATABASE_URL` pertenecen a la configuración de cada servicio en Render; no son necesarios como Actions secrets.

## Verificación

En Actions, comprueba que `validate`, `test (A)`, `test (B)`, `build` y ambos `deploy-staging` terminen correctamente antes de que se habilite `deploy-render`. Para probar el resultado publicado, consulta la URL configurada para cada variante:

```bash
curl --fail https://<servicio-a>.onrender.com/health/
curl --fail https://<servicio-b>.onrender.com/health/
```

Cada respuesta debe incluir `"status": "ok"`, la versión del archivo `VERSION` y el valor esperado de `"variant"` (`A` o `B`). También se puede confirmar la página principal en la URL raíz.

import os
from pathlib import Path
from urllib.parse import unquote, urlparse

from .config_product import DEFAULT_VARIANT, VARIANTS, validate_variant

BASE_DIR = Path(__file__).resolve().parent.parent

# --- Línea de productos: variante activa -----------------------------------
# Se elige con la variable de entorno PRODUCT_VARIANT (A = básico, B = completo).
PRODUCT_VARIANT = os.getenv('PRODUCT_VARIANT', DEFAULT_VARIANT).strip().upper()
if PRODUCT_VARIANT not in VARIANTS:
    raise RuntimeError(f"PRODUCT_VARIANT inválida: {PRODUCT_VARIANT!r}. Use una de {sorted(VARIANTS)}")
_PRODUCT = VARIANTS[PRODUCT_VARIANT]
_ERRORES = validate_variant(PRODUCT_VARIANT, _PRODUCT)
if _ERRORES:
    # La aplicación no arranca con una configuración que incumple el modelo de características.
    raise RuntimeError('Configuración de variante inválida: ' + '; '.join(_ERRORES))
PRODUCT_NAME = _PRODUCT['NAME']
ENABLE_INVENTORY = _PRODUCT['ENABLE_INVENTORY']
ENABLE_REPORTS = _PRODUCT['ENABLE_REPORTS']
ENABLE_EXPORT = _PRODUCT['ENABLE_EXPORT']
ENABLE_NOTIFICATIONS = _PRODUCT['ENABLE_NOTIFICATIONS']
# Una unidad igual o menor a este valor se considera "stock bajo".
LOW_STOCK_THRESHOLD = int(os.getenv('LOW_STOCK_THRESHOLD', '5'))
try:
    APP_VERSION = (BASE_DIR / 'VERSION').read_text().strip()
except OSError:
    APP_VERSION = '0.0.0'

SECRET_KEY = os.environ['DJANGO_SECRET_KEY']
DEBUG = os.getenv('DJANGO_DEBUG', '0') == '1'
ALLOWED_HOSTS = [h.strip() for h in os.getenv('DJANGO_ALLOWED_HOSTS', 'localhost,127.0.0.1,web').split(',') if h.strip()]
CSRF_TRUSTED_ORIGINS = []
# Render define RENDER_EXTERNAL_HOSTNAME automáticamente (p. ej. aulastock-a.onrender.com).
RENDER_EXTERNAL_HOSTNAME = os.getenv('RENDER_EXTERNAL_HOSTNAME')
if RENDER_EXTERNAL_HOSTNAME:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)
    CSRF_TRUSTED_ORIGINS.append(f'https://{RENDER_EXTERNAL_HOSTNAME}')
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

INSTALLED_APPS = ['django.contrib.contenttypes', 'django.contrib.auth', 'django.contrib.sessions', 'django.contrib.messages', 'django.contrib.staticfiles', 'app']
# Apps opcionales: solo se cargan si la variante las incluye.
if ENABLE_REPORTS:
    INSTALLED_APPS.append('reportes')
if ENABLE_NOTIFICATIONS:
    INSTALLED_APPS.append('notificaciones')
MIDDLEWARE = ['django.middleware.security.SecurityMiddleware', 'django.contrib.sessions.middleware.SessionMiddleware', 'django.middleware.common.CommonMiddleware', 'django.middleware.csrf.CsrfViewMiddleware', 'django.contrib.auth.middleware.AuthenticationMiddleware', 'django.contrib.messages.middleware.MessageMiddleware']
ROOT_URLCONF = 'project.urls'
TEMPLATES = [{'BACKEND': 'django.template.backends.django.DjangoTemplates', 'DIRS': [], 'APP_DIRS': True, 'OPTIONS': {'context_processors': ['django.template.context_processors.request', 'django.contrib.messages.context_processors.messages', 'app.context_processors.features']}}]
if ENABLE_NOTIFICATIONS:
    TEMPLATES[0]['OPTIONS']['context_processors'].append('notificaciones.context_processors.stock_bajo')
WSGI_APPLICATION = 'project.wsgi.application'

# --- Base de datos ------------------------------------------------------------
# Render entrega DATABASE_URL; Docker Compose y CI usan las variables POSTGRES_*.
DATABASE_URL = os.getenv('DATABASE_URL')
if DATABASE_URL:
    _url = urlparse(DATABASE_URL)
    DATABASES = {'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': _url.path.lstrip('/'),
        'USER': unquote(_url.username or ''),
        'PASSWORD': unquote(_url.password or ''),
        'HOST': _url.hostname,
        'PORT': str(_url.port or 5432),
        'CONN_MAX_AGE': 60,
    }}
else:
    DATABASES = {'default': {'ENGINE': 'django.db.backends.postgresql', 'NAME': os.getenv('POSTGRES_DB', 'aulastock'), 'USER': os.getenv('POSTGRES_USER', 'aulastock'), 'PASSWORD': os.environ['POSTGRES_PASSWORD'], 'HOST': os.getenv('POSTGRES_HOST', 'db'), 'PORT': os.getenv('POSTGRES_PORT', '5432')}}

LANGUAGE_CODE = 'es-ec'
TIME_ZONE = 'America/Guayaquil'
USE_I18N = True
USE_TZ = True
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

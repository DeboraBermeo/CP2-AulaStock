from django.conf import settings
from django.urls import path

from . import views

app_name = 'reportes'
urlpatterns = [path('', views.resumen, name='resumen')]

# Exportación CSV: subcaracterística opcional de Reportes (ENABLE_EXPORT).
if settings.ENABLE_EXPORT:
    urlpatterns.append(path('exportar/csv/', views.exportar_csv, name='exportar_csv'))

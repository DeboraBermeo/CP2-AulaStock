"""Valida el modelo de características y todas las variantes de AulaStock.

Uso: python manage.py validar_variantes
Termina con código 1 si alguna variante incumple el modelo (el pipeline falla).
"""
from django.core.management.base import BaseCommand, CommandError

from project.config_product import FEATURE_MODEL, VARIANTS, validate_all


class Command(BaseCommand):
    help = 'Valida las variantes de la línea de productos contra el modelo de características.'

    def handle(self, *args, **options):
        flags = list(FEATURE_MODEL)
        cabecera = f"{'Característica':<28}{'Tipo':<13}" + ''.join(f'{c:^5}' for c in VARIANTS)
        self.stdout.write(cabecera)
        self.stdout.write('-' * len(cabecera))
        for flag in flags:
            spec = FEATURE_MODEL[flag]
            tipo = 'obligatoria' if spec['mandatory'] else 'opcional'
            celdas = ''.join(f"{('Sí' if cfg.get(flag) else 'No'):^5}" for cfg in VARIANTS.values())
            self.stdout.write(f"{spec['label']:<28}{tipo:<13}{celdas}")
        errores = validate_all()
        if errores:
            for e in errores:
                self.stderr.write(self.style.ERROR(f'  ✗ {e}'))
            raise CommandError(f'{len(errores)} error(es) en la configuración de variantes')
        self.stdout.write(self.style.SUCCESS(f'OK: {len(VARIANTS)} variantes válidas, {len(flags)} características'))

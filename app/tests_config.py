"""Validación automatizada del modelo de características (se ejecuta en ambas variantes)."""
import copy
from io import StringIO

from django.core.management import call_command
from django.test import SimpleTestCase

from project.config_product import FEATURE_MODEL, VARIANTS, validate_all, validate_variant


class ConfiguracionVariantesTests(SimpleTestCase):
    def test_variantes_reales_son_validas(self):
        self.assertEqual(validate_all(), [])

    def test_nucleo_obligatorio_activo_en_todas(self):
        for flag, spec in FEATURE_MODEL.items():
            if spec['mandatory']:
                for code, cfg in VARIANTS.items():
                    self.assertTrue(cfg[flag], f'{code} debe incluir {flag}')

    def test_rechaza_nucleo_desactivado(self):
        cfg = copy.deepcopy(VARIANTS['A'])
        cfg['ENABLE_INVENTORY'] = False
        self.assertIn('X: ENABLE_INVENTORY es obligatoria y está desactivada', validate_variant('X', cfg))

    def test_rechaza_dependencia_incumplida(self):
        cfg = copy.deepcopy(VARIANTS['A'])
        cfg['ENABLE_EXPORT'] = True  # exportar sin reportes
        self.assertIn('X: ENABLE_EXPORT requiere ENABLE_REPORTS', validate_variant('X', cfg))

    def test_rechaza_bandera_faltante_o_desconocida(self):
        cfg = copy.deepcopy(VARIANTS['B'])
        del cfg['ENABLE_NOTIFICATIONS']
        cfg['ENABLE_PAGOS'] = True
        errores = validate_variant('X', cfg)
        self.assertIn('X: falta la bandera ENABLE_NOTIFICATIONS', errores)
        self.assertIn('X: bandera desconocida ENABLE_PAGOS', errores)

    def test_rechaza_valor_no_booleano(self):
        cfg = copy.deepcopy(VARIANTS['B'])
        cfg['ENABLE_REPORTS'] = 'si'
        self.assertIn('X: ENABLE_REPORTS debe ser True o False', validate_variant('X', cfg))

    def test_rechaza_variantes_duplicadas(self):
        variantes = {'A': VARIANTS['A'], 'C': dict(VARIANTS['A'], NAME='Copia')}
        self.assertIn('C: tiene las mismas características que A', validate_all(variantes))

    def test_comando_validar_variantes(self):
        salida = StringIO()
        call_command('validar_variantes', stdout=salida)
        self.assertIn('OK: 2 variantes válidas', salida.getvalue())

    def test_variante_a_es_subconjunto_de_b(self):
        # Reutilización: B extiende A sin quitarle nada, no es un proyecto aparte.
        for flag in FEATURE_MODEL:
            if VARIANTS['A'][flag]:
                self.assertTrue(VARIANTS['B'][flag], flag)

    def test_comando_falla_con_variante_invalida(self):
        from unittest.mock import patch
        from django.core.management import CommandError
        rotas = {'A': dict(VARIANTS['A'], ENABLE_EXPORT=True)}
        with patch('app.management.commands.validar_variantes.VARIANTS', rotas), \
             patch('app.management.commands.validar_variantes.validate_all', lambda: validate_all(rotas)):
            with self.assertRaises(CommandError):
                call_command('validar_variantes', stdout=StringIO(), stderr=StringIO())

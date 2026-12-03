"""Pruebas del scraper de la SDP (pdd/sdp.py): nombres de archivo reales que la SDP ha publicado."""
from pdd.sdp import _num17, clasificar, corte_del_nombre


def test_corte_del_nombre_con_los_nombres_reales():
    assert corte_del_nombre("avancefisicobcs20240930.xlsx") == "2024-09-30"
    assert corte_del_nombre("02_avancefisico20241231_act20250219.xlsx") == "2024-12-31"   # la fecha de actualización no es el corte
    assert corte_del_nombre("01_avancefisico20251231_0_0.xlsx") == "2025-12-31"
    assert corte_del_nombre("planacciongestioninversion20260930_ver20261027.xlsx") == "2026-09-30"
    assert corte_del_nombre("resumen_ejecutivo_trimestral_bcs_30092024.pdf") == "2024-09-30"    # día-mes-año
    assert corte_del_nombre("infografia_como_va_el_plan_de_desarrollo.pdf") is None


def test_clasificar_tipos_de_archivo():
    assert clasificar("01_avancefisico20260930.xlsx") == "avance"
    assert clasificar("planacciongestioninversion20260930_ver20261027.xlsx") == "gestion"
    # De los tres PDF por entidad de un corte, solo el de gestión-inversión.
    assert clasificar("planacciongestioninversion20260630_entidades.pdf") == "informe"
    assert clasificar("pa_cg_ci_20241231_entidad.pdf") == "informe"
    assert clasificar("componentegestioninversionbcs20240930.pdf") == "informe"
    assert clasificar("planaccioninversion20260630_entidades.pdf") is None
    assert clasificar("pa_cg_20241231_entidad.pdf") is None
    assert clasificar("infografiaavance_pdd_300092026.pdf") is None


def test_numeros_con_coma_decimal():
    assert _num17(595) == "595"
    assert _num17(0.0) == "0"
    assert _num17(49.44) == "49,44"
    assert _num17(None) == ""

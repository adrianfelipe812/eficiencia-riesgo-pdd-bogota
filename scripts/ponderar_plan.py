"""Construye las tablas Silver de niveles del Plan y ponderaciones de la SDP.

Uso, desde la raíz del repositorio:
    python scripts/ponderar_plan.py

Lee la hoja SEGPLAN_Fisico de data/raw/segplan/Tablero_SEGPLAN_Sep2026_Estudiantes.xlsx (ponderación de
cada objetivo, programa y meta) y las hojas PlanDesarrollo, ObjetivoEstratégico y Programa de los Excel
de Avance del Plan en data/raw/avance_plan. Escribe data/silver/avance_plan/ponderacion.csv y
nivel_oficial.csv. Después: construir_gold.py y generar_tablero.py.
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

import pandas as pd  # noqa: E402

from pdd.comun import a_numero, cargar_config, leer_silver  # noqa: E402
from pdd.plan_niveles import guardar_silver_plan  # noqa: E402

if __name__ == "__main__":
    config = cargar_config()
    ponderacion, oficial = guardar_silver_plan(config)
    p = leer_silver(config, "avance_plan/ponderacion.csv")
    o = leer_silver(config, "avance_plan/nivel_oficial.csv")
    print(f"Ponderaciones: {ponderacion.relative_to(RAIZ)} ({len(p)} metas; los pesos suman "
          f"{a_numero(p['peso_pdd']).sum():.6f})")
    print(f"Avance oficial por nivel: {oficial.relative_to(RAIZ)} ({len(o)} filas en "
          f"{o['fecha_corte'].nunique()} cortes: {', '.join(sorted(o['fecha_corte'].unique(), key=lambda f: pd.to_datetime(f, dayfirst=True)))})")

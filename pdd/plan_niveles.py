"""Niveles del Plan y ponderaciones de la SDP (capa Silver).

El Plan se organiza en cuatro niveles: Plan de Desarrollo → Objetivo estratégico (PLAN_NIVEL1) →
Programa (PLAN_NIVEL2) → Meta producto (→ Indicador). La SDP publica el avance de vigencia, el
transcurrido y el del Plan en cada nivel y los agrega con pesos (ponderaciones), no con promedios
simples: el avance de un programa es la suma de las metas por su peso dentro del programa, el de un
objetivo la de sus programas y el del Plan la de sus objetivos.

Fuentes (Bronze, data/raw):
  - avance_plan/<año>/<corte>/*avancefisico*.xlsx: hojas PlanDesarrollo, ObjetivoEstratégico y Programa con el
    avance oficial de cada nivel (los nueve cortes, descargados de las páginas «Avance PDD» de sdp.gov.co).
  - segplan/Tablero_SEGPLAN_Sep2026_Estudiantes.xlsx, hoja SEGPLAN_Fisico: la ponderación de cada
    objetivo, programa y meta (PLAN_NIVEL1_PONDERACION1, PLAN_NIVEL2_PONDERACION2,
    PLAN_META_PRODUCTO_PONDERACION.1, en proporción).

Resultado (Silver, data/silver/avance_plan):
  - ponderacion.csv: una fila por meta con sus tres ponderaciones y su peso en el Plan
    (peso_pdd = objetivo × programa × meta; los 425 pesos suman 1).
  - nivel_oficial.csv: avance oficial de la SDP por corte en los niveles Plan, objetivo y programa.

Con peso_pdd, el avance de cualquier grupo de metas (un sector, una entidad, un programa…) es
Σ peso · avance / Σ peso. Para el Plan completo, un objetivo o un programa, ese cálculo reproduce el
dato oficial (lo comprueba gold_control_calidad).
"""
from pathlib import Path

import pandas as pd

from pdd.comun import RAIZ

PONDERACION = "avance_plan/ponderacion.csv"
NIVEL_OFICIAL = "avance_plan/nivel_oficial.csv"
AVANCES = {"AVANCE_VIGENCIA": "avance_vigencia", "AVANCE_TRANSCURRIDO": "avance_transcurrido", "AVANCE_PLAN": "avance_plan"}


def _ruta(config: dict, clave: str, defecto: str) -> Path:
    ruta = Path(config["rutas"].get(clave, defecto))
    return ruta if ruta.is_absolute() else RAIZ / ruta


def _guardar(tabla: pd.DataFrame, config: dict, relativa: str) -> Path:
    destino = Path(config["rutas"]["silver"]) / relativa
    destino.parent.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(destino, sep="|", index=False, encoding="utf-8-sig", lineterminator="\n", decimal=",")
    return destino


def tabla_ponderacion(config: dict) -> pd.DataFrame:
    origen = _ruta(config, "segplan", "data/raw/segplan/Tablero_SEGPLAN_Sep2026_Estudiantes.xlsx")
    crudo = pd.read_excel(origen, sheet_name="SEGPLAN_Fisico", dtype=str)
    columnas = {"PLAN_CODIGO": "plan_codigo", "PLAN_NOMBRE": "plan_nombre", "PLAN_NIVEL1_CODIGO": "objetivo_codigo",
                "PLAN_NIVEL2_CODIGO": "programa_codigo", "PLAN_META_PRODUCTO_CODIGO": "meta_producto_codigo",
                "PLAN_NIVEL1_PONDERACION1": "ponderacion_objetivo", "PLAN_NIVEL2_PONDERACION2": "ponderacion_programa",
                "PLAN_META_PRODUCTO_PONDERACION.1": "ponderacion_meta"}
    faltan = set(columnas) - set(crudo.columns)
    if faltan:
        raise ValueError(f"A {origen.name} le faltan columnas: {sorted(faltan)}")
    t = crudo[list(columnas)].rename(columns=columnas)
    for c in ["ponderacion_objetivo", "ponderacion_programa", "ponderacion_meta"]:
        t[c] = pd.to_numeric(t[c])
    # La hoja tiene una fila por indicador y entidad: los pesos de la meta deben ser únicos.
    distintos = t.groupby("meta_producto_codigo")[["ponderacion_objetivo", "ponderacion_programa", "ponderacion_meta"]].nunique()
    if (distintos > 1).any().any():
        raise ValueError(f"{origen.name}: hay metas con más de una ponderación")
    t = t.drop_duplicates("meta_producto_codigo").copy()
    t["peso_pdd"] = t["ponderacion_objetivo"] * t["ponderacion_programa"] * t["ponderacion_meta"]
    return t.sort_values(["objetivo_codigo", "programa_codigo", "meta_producto_codigo"]).reset_index(drop=True)


# La SDP cambió los encabezados entre cortes (2024-09: «codigo_componente_n1», «avancevigencia»;
# 2024-12: «avance_vigencia»; desde 2025: «PLAN_NIVEL1_CODIGO», «AVANCE_VIGENCIA»). Se comparan sin
# mayúsculas ni guiones bajos.
SINONIMOS = {
    "codigopd": "plan_codigo", "plancodigo": "plan_codigo", "nombrepd": "plan_nombre", "plannombre": "plan_nombre",
    "codigocomponenten1": "objetivo_codigo", "plannivel1codigo": "objetivo_codigo",
    "nombrecomponenten1": "objetivo_nombre", "plannivel1nombre": "objetivo_nombre",
    "codigocomponenten2": "programa_codigo", "plannivel2codigo": "programa_codigo",
    "nombrecomponenten2": "programa_nombre", "plannivel2nombre": "programa_nombre",
    "avancevigencia": "avance_vigencia", "avancetranscurrido": "avance_transcurrido", "avanceplan": "avance_plan",
}


def _normalizar(hoja: pd.DataFrame) -> pd.DataFrame:
    return hoja.rename(columns={c: SINONIMOS[k] for c in hoja.columns
                                if (k := str(c).lower().replace("_", "")) in SINONIMOS})


def tabla_nivel_oficial(config: dict) -> pd.DataFrame:
    """Avance oficial por nivel de cada Excel de Avance del Plan, sin recalcular nada. El corte se toma de
    la carpeta (data/raw/avance_plan/<año>/<AAAA-MM-DD>/). Hasta 2025 la SDP publicó los avances en
    porcentaje (28,21) y después en proporción (0,2821), a veces mezclados en un mismo archivo: la unidad se
    detecta en cada hoja y todo se lleva a porcentaje, como el resto de Silver."""
    carpeta = _ruta(config, "avance_plan_raw", "data/raw/avance_plan")
    filas = []
    for archivo in sorted(carpeta.glob("*/*/*avancefisico*.xlsx")):
        if archivo.name.startswith("~$"):
            continue
        corte = pd.to_datetime(archivo.parent.name).strftime("%d/%m/%Y")
        hojas = {n: _normalizar(h) for n, h in pd.read_excel(
            archivo, sheet_name=["PlanDesarrollo", "ObjetivoEstratégico", "Programa"], dtype=str).items()}
        for nivel, hoja in [("plan", "PlanDesarrollo"), ("objetivo", "ObjetivoEstratégico"), ("programa", "Programa")]:
            h = hojas[hoja]
            # La unidad se decide por hoja: en marzo de 2025 los niveles vienen en % y las metas en proporción.
            en_proporcion = pd.to_numeric(h[list(AVANCES.values())].stack()).abs().max() <= 1.5
            t = pd.DataFrame({"fecha_corte": corte, "nivel": nivel, "archivo": archivo.name,
                              "plan_codigo": h["plan_codigo"], "plan_nombre": h["plan_nombre"]})
            for c in ["objetivo_codigo", "programa_codigo"]:
                t[c] = h[c].str.zfill(2) if c in h else ""
            for c in ["objetivo_nombre", "programa_nombre"]:
                t[c] = h[c].str.strip() if c in h else ""
            for destino in AVANCES.values():
                valor = pd.to_numeric(h[destino])
                t[destino] = (100 * valor if en_proporcion else valor).round(6)
            filas.append(t)
    orden = ["fecha_corte", "nivel", "archivo", "plan_codigo", "plan_nombre", "objetivo_codigo", "objetivo_nombre",
             "programa_codigo", "programa_nombre", *AVANCES.values()]
    return pd.concat(filas, ignore_index=True)[orden].fillna("")


def guardar_silver_plan(config: dict) -> tuple[Path, Path]:
    return (_guardar(tabla_ponderacion(config), config, PONDERACION),
            _guardar(tabla_nivel_oficial(config), config, NIVEL_OFICIAL))


def avance_ponderado(metas: pd.DataFrame, columna: str) -> float | None:
    """Σ peso · avance / Σ peso sobre las metas con dato (como la SDP agrega sus niveles)."""
    con_dato = metas[metas[columna].notna() & metas["peso_pdd"].notna()]
    peso = con_dato["peso_pdd"].sum()
    return None if peso == 0 else float((con_dato["peso_pdd"] * con_dato[columna]).sum() / peso)

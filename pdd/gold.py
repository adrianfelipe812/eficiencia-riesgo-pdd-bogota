"""Construye las tablas Gold con todos los cortes trimestrales de Silver y su narrativa.

Tablas:
  gold_meta_corte             una fila por meta producto y corte (panel para DEA y para el modelo)
  gold_actividad_corte        una fila por actividad y corte (lo físico y lo financiero del año en curso)
  gold_narrativa_fragmento    cada relato extraído de los PDF, con su clasificación
  gold_barrera_fragmento      cada barrera encontrada en un relato, con la frase que la sustenta
  gold_indicador_corte        indicadores de cada meta por corte, con su avance oficial
  gold_nivel_corte            avance ponderado del Plan, de cada objetivo y de cada programa, frente al oficial
  gold_catalogo_barreras      qué significa cada categoría de barrera
  gold_diccionario            qué significa cada columna
  gold_control_calidad        comprobaciones hechas al construir las tablas
  gold_auditoria_extraccion   por cada PDF: rótulos encontrados, relatos obtenidos y celdas vacías
  gold_auditoria_nlp_resumen  precisión y sensibilidad del clasificador de barreras
  gold_auditoria_nlp          relatos leídos por una persona, comparados uno a uno con el clasificador
"""
import pandas as pd

from pdd.auditoria import evaluar_clasificador
from pdd.barreras import ORDEN_ESTADOS, catalogo_barreras, clasificar_fragmentos
from pdd.comun import a_fecha, a_numero, guardar_csv, leer_silver, razon, ruta_gold
from pdd.dea import calcular_dea
from pdd.diccionario import DICCIONARIO
from pdd.entidades import nombres_normalizados
from pdd.modelo import (agregar_objetivos, asociacion_barreras_eficiencia, comparar_definiciones_riesgo,
                        entrenar_y_evaluar)
from pdd.narrativas import extraer_narrativas
from pdd.plan_niveles import NIVEL_OFICIAL, PONDERACION, avance_ponderado

ID_ACTIVIDAD = ["entidad_codigo", "proyecto_codigo", "proyecto_actividad_codigo"]
CLAVE_META = ["fecha_corte", "meta_producto_codigo"]
CONTEXTO = ["sector_codigo", "sector_nombre", "entidad_codigo", "entidad_sigla", "entidad_nombre",
            "objetivo_codigo", "programa_codigo", "meta_producto_codigo",
            "proyecto_codigo", "proyecto_nombre", "proyecto_actividad_codigo", "proyecto_actividad_nombre"]


def _valor_de_la_vigencia(gi: pd.DataFrame, plantilla: str) -> pd.Series:
    """Gestión-Inversión trae un bloque de columnas por año (VIG1..VIG4). Para cada
    fila toma el bloque que corresponde al año que se está reportando."""
    salida = pd.Series(pd.NA, index=gi.index, dtype="Float64")
    for indice in sorted(gi["indice_vigencia"].unique()):
        filas = gi["indice_vigencia"] == indice
        salida[filas] = a_numero(gi.loc[filas, plantilla.format(i=indice)])
    return salida


def tabla_actividad_corte(config: dict) -> pd.DataFrame:
    gi = leer_silver(config, "gestion_inversion/gestion_inversion.csv")
    anio_a_indice = {anio: i for i, anio in config["plan"]["vigencias"].items()}
    gi["vigencia"] = gi["vigencia"].astype(int)
    gi["indice_vigencia"] = gi["vigencia"].map(anio_a_indice)

    p = "proyecto_actividad_"
    t = gi[CONTEXTO].copy()
    t.insert(0, "fecha_corte", a_fecha(gi["fecha_corte"]))
    t.insert(1, "vigencia", gi["vigencia"])
    # Nombre normalizado de la entidad (Silver: entidades/entidad.csv, de Normalizacion_Entidades.xlsx).
    t.insert(t.columns.get_loc("entidad_nombre") + 1, "entidad_nombre_sigla",
             t["entidad_codigo"].map(nombres_normalizados(config)).astype("string"))
    t["tipo_anualizacion"] = gi[p + "tipo_anualizacion"].str.strip()
    # Una fila es "rezagada" cuando el archivo de un corte trae el seguimiento de un año anterior.
    t["fila_rezagada"] = t["vigencia"] != t["fecha_corte"].dt.year

    t["fisico_programado"] = _valor_de_la_vigencia(gi, p + "magvig{i}_programado")
    t["fisico_entregado"] = _valor_de_la_vigencia(gi, p + "magvig{i}_entregado")
    t["pct_fisico_entregado"] = _valor_de_la_vigencia(gi, p + "magvig{i}_porcentregado").round(2)
    t["recursos_programados"] = _valor_de_la_vigencia(gi, p + "recvig{i}_programado")
    t["recursos_comprometidos"] = _valor_de_la_vigencia(gi, p + "recvig{i}_compromisos_contratado")
    t["recursos_girados"] = _valor_de_la_vigencia(gi, p + "recvig{i}_giros")
    t["pct_compromisos"] = razon(t["recursos_comprometidos"], t["recursos_programados"])
    t["pct_giros"] = razon(t["recursos_girados"], t["recursos_programados"])

    t["fisico_total_programado"] = a_numero(gi[p + "magtotal_programado"])
    t["fisico_total_entregado"] = a_numero(gi[p + "magtotal_entregado"])
    t["pct_fisico_total_entregado"] = a_numero(gi[p + "magtotal_porcentregado"]).round(2)
    t["recursos_total_programados_constantes"] = a_numero(gi[p + "recktotal_programado"])
    t["recursos_total_girados_constantes"] = a_numero(gi[p + "recktotal_giros"])

    t["entrega_cero_con_programacion"] = (t["fisico_programado"] > 0) & (t["fisico_entregado"] == 0)

    # Avance físico año por año del Plan, como lo reporta el corte (bloques VIG1..VIG4): es la tabla
    # «Año / Programación / Ejecución / Avance de la vigencia» de los reportes de la SDP.
    for i, anio in sorted(config["plan"]["vigencias"].items()):
        t[f"fisico_programado_{anio}"] = a_numero(gi[f"{p}magvig{i}_programado"])
        t[f"fisico_entregado_{anio}"] = a_numero(gi[f"{p}magvig{i}_entregado"])
        t[f"pct_fisico_entregado_{anio}"] = a_numero(gi[f"{p}magvig{i}_porcentregado"]).round(2)
    # Compromisos ya adquiridos para años posteriores al reportado (vigencias futuras).
    futuro = pd.Series(0.0, index=gi.index)
    for i in config["plan"]["vigencias"]:
        posterior = gi["indice_vigencia"] < i
        futuro = futuro + a_numero(gi[f"{p}recvig{i}_compromisos_contratado"]).fillna(0).where(posterior, 0)
    t["recursos_comprometidos_vigencias_futuras"] = futuro
    return t.sort_values(["fecha_corte", *ID_ACTIVIDAD]).reset_index(drop=True)


def tabla_nivel_corte(config: dict, meta: pd.DataFrame) -> pd.DataFrame:
    """Avance del Plan, de cada objetivo estratégico y de cada programa en cada corte, agregado como la SDP:
    Σ peso_pdd · avance / Σ peso_pdd. Donde el repositorio tiene el Excel de Avance del Plan, se pone al lado
    el dato oficial de la SDP y la diferencia (en puntos)."""
    filas = []
    niveles = [("plan", ["plan_codigo", "plan_nombre"]),
               ("objetivo", ["plan_codigo", "plan_nombre", "objetivo_codigo", "objetivo_nombre"]),
               ("programa", ["plan_codigo", "plan_nombre", "objetivo_codigo", "objetivo_nombre", "programa_codigo", "programa_nombre"])]
    for nivel, claves in niveles:
        for llave, g in meta.groupby(["fecha_corte", *claves], dropna=False):
            fila = dict(zip(["fecha_corte", *claves], llave), nivel=nivel, n_metas=len(g))
            for columna in ["avance_vigencia", "avance_transcurrido", "avance_plan"]:
                valor = avance_ponderado(g, columna)
                fila[columna] = None if valor is None else round(valor, 4)
            filas.append(fila)
    t = pd.DataFrame(filas)
    for c in ["objetivo_codigo", "objetivo_nombre", "programa_codigo", "programa_nombre"]:
        t[c] = t[c].fillna("")
    oficial = leer_silver(config, NIVEL_OFICIAL)
    oficial["fecha_corte"] = a_fecha(oficial["fecha_corte"])
    clave = ["fecha_corte", "nivel", "objetivo_codigo", "programa_codigo"]
    oficial = oficial[clave + ["avance_vigencia", "avance_transcurrido", "avance_plan"]]
    for c in ["avance_vigencia", "avance_transcurrido", "avance_plan"]:
        oficial[c] = a_numero(oficial[c])
    t = t.merge(oficial.rename(columns={c: f"{c}_oficial" for c in ["avance_vigencia", "avance_transcurrido", "avance_plan"]}),
                on=clave, how="left")
    dif = pd.concat([(t[c] - t[f"{c}_oficial"]).abs() for c in ["avance_vigencia", "avance_transcurrido", "avance_plan"]], axis=1)
    t["diferencia_max_puntos"] = dif.max(axis=1, skipna=False).round(4)
    orden = ["fecha_corte", "nivel", "plan_codigo", "plan_nombre", "objetivo_codigo", "objetivo_nombre", "programa_codigo",
             "programa_nombre", "n_metas", "avance_vigencia", "avance_transcurrido", "avance_plan", "avance_vigencia_oficial",
             "avance_transcurrido_oficial", "avance_plan_oficial", "diferencia_max_puntos"]
    t["_n"] = t["nivel"].map({"plan": 0, "objetivo": 1, "programa": 2})
    return t.sort_values(["fecha_corte", "_n", "objetivo_codigo", "programa_codigo"])[orden].reset_index(drop=True)


def tabla_indicador_corte(config: dict) -> pd.DataFrame:
    """Indicadores de cada meta producto por corte (Avance del Plan, hoja Indicadores): permite
    buscar y filtrar por indicador, y guarda su avance oficial."""
    ind = leer_silver(config, "avance_plan/indicador.csv")
    t = ind[["meta_producto_codigo", "indicador_codigo", "indicador_nombre"]].copy()
    t.insert(0, "fecha_corte", a_fecha(ind["fecha_corte"]))
    t["indicador_nombre"] = t["indicador_nombre"].str.strip()
    for columna in ["avance_vigencia", "avance_transcurrido", "avance_plan"]:
        t[columna] = a_numero(ind[columna])
    return t.sort_values(["fecha_corte", "meta_producto_codigo", "indicador_codigo"]).reset_index(drop=True)


def _resumen_actividades(act: pd.DataFrame) -> pd.DataFrame:
    """Lleva las actividades al nivel de meta y corte, sin repetir dinero."""
    vigentes = act[~act["fila_rezagada"]]
    resumen = vigentes.groupby(CLAVE_META).agg(
        n_actividades=("proyecto_actividad_codigo", "size"),
        n_entidades=("entidad_codigo", "nunique"),
        n_actividades_programadas=("fisico_programado", lambda s: int((s > 0).sum())),
        n_actividades_entrega_cero=("entrega_cero_con_programacion", "sum"),
        recursos_programados=("recursos_programados", "sum"),
        recursos_comprometidos=("recursos_comprometidos", "sum"),
        recursos_girados=("recursos_girados", "sum"),
        tipo_anualizacion_predominante=("tipo_anualizacion", lambda s: s.mode().iat[0]),
    ).reset_index()
    # Sector y entidad "principal": los que concentran más recursos programados de la meta.
    principal = (vigentes.groupby([*CLAVE_META, "sector_nombre", "entidad_sigla"], as_index=False)
                 ["recursos_programados"].sum()
                 .sort_values("recursos_programados", ascending=False).drop_duplicates(CLAVE_META)
                 .rename(columns={"sector_nombre": "sector_principal", "entidad_sigla": "entidad_principal"})
                 .drop(columns="recursos_programados"))
    resumen = resumen.merge(principal, on=CLAVE_META, how="left")
    resumen["pct_compromisos"] = razon(resumen["recursos_comprometidos"], resumen["recursos_programados"])
    resumen["pct_giros"] = razon(resumen["recursos_girados"], resumen["recursos_programados"])
    resumen["pct_actividades_entrega_cero"] = razon(
        resumen["n_actividades_entrega_cero"], resumen["n_actividades_programadas"])
    return resumen


def _resumen_narrativa(fragmentos: pd.DataFrame, barreras: pd.DataFrame) -> pd.DataFrame:
    """Resume los relatos de retrasos de cada meta y corte. Si varias entidades
    reportan la misma meta, prevalece el estado más delicado."""
    retrasos = fragmentos[fragmentos["campo"] == "retrasos_y_soluciones"].copy()
    retrasos["rango"] = retrasos["estado_retraso"].map(ORDEN_ESTADOS.index)
    resumen = retrasos.groupby(CLAVE_META).agg(
        n_relatos_retraso=("fragmento_id", "size"),
        rango=("rango", "max"),
        menciona_dificultad=("menciona_dificultad", "max"),
    ).reset_index()
    resumen["estado_narrativa"] = resumen.pop("rango").map(lambda r: ORDEN_ESTADOS[r])

    solo_barreras = barreras[barreras["es_barrera"]]
    conteo = solo_barreras.groupby(CLAVE_META)["categoria"].nunique().rename("n_barreras_distintas")
    banderas = (solo_barreras.assign(v=1).pivot_table(index=CLAVE_META, columns="categoria", values="v",
                                                      aggfunc="max", fill_value=0).add_prefix("barrera_"))
    todas = [f"barrera_{c}" for c in catalogo_barreras().query("es_barrera")["categoria"]]
    banderas = banderas.reindex(columns=todas, fill_value=0)
    resumen = resumen.merge(conteo, on=CLAVE_META, how="left").merge(banderas, on=CLAVE_META, how="left")
    columnas = ["n_barreras_distintas", *todas]
    resumen[columnas] = resumen[columnas].fillna(0).astype(int)     # con relato y sin barrera = 0
    return resumen


def tabla_meta_corte(config: dict, act: pd.DataFrame, fragmentos: pd.DataFrame,
                     barreras: pd.DataFrame) -> pd.DataFrame:
    mp = leer_silver(config, "avance_plan/meta_producto.csv")
    t = mp[["objetivo_codigo", "objetivo_nombre", "programa_codigo", "programa_nombre",
            "meta_producto_codigo", "meta_producto_nombre"]].copy()
    t.insert(0, "fecha_corte", a_fecha(mp["fecha_corte"]))
    t.insert(1, "vigencia", t["fecha_corte"].dt.year)
    for columna in ["avance_vigencia", "avance_transcurrido", "avance_plan"]:
        t[columna] = a_numero(mp[columna])
    # Plan y ponderaciones de la SDP (Silver: avance_plan/ponderacion.csv, de la hoja SEGPLAN_Fisico).
    pond = leer_silver(config, PONDERACION)
    pond = pond[["meta_producto_codigo", "plan_codigo", "plan_nombre", "ponderacion_objetivo",
                 "ponderacion_programa", "ponderacion_meta", "peso_pdd"]].copy()
    for columna in ["ponderacion_objetivo", "ponderacion_programa", "ponderacion_meta", "peso_pdd"]:
        pond[columna] = a_numero(pond[columna])
    t = t.merge(pond, on="meta_producto_codigo", how="left")
    t.insert(2, "plan_codigo", t.pop("plan_codigo"))
    t.insert(3, "plan_nombre", t.pop("plan_nombre"))

    t = t.merge(_resumen_actividades(act), on=CLAVE_META, how="left")
    t["tiene_datos_financieros"] = t["n_actividades"].notna()

    # Lectura conjunta físico-financiera.
    t["avance_esperado_lineal"] = (100 * t["fecha_corte"].dt.month / 12).round(2)
    t["brecha_fisico_financiera"] = (t["pct_compromisos"] - t["avance_vigencia"]).round(2)

    # Narrativa: solo existe para los cortes con PDF por entidad.
    cortes_con_pdf = set(fragmentos["fecha_corte"])
    t = t.merge(_resumen_narrativa(fragmentos, barreras), on=CLAVE_META, how="left")
    t["corte_con_narrativa"] = t["fecha_corte"].isin(cortes_con_pdf)
    t["estado_narrativa"] = t["estado_narrativa"].fillna(
        t["corte_con_narrativa"].map({True: "Sin relato para la meta", False: "Corte sin PDF narrativo"}))

    return t.sort_values(CLAVE_META).reset_index(drop=True)


def control_calidad(config: dict, act: pd.DataFrame, meta: pd.DataFrame, fragmentos: pd.DataFrame, indicadores: pd.DataFrame,
                    extraccion: pd.DataFrame, niveles: pd.DataFrame) -> pd.DataFrame:
    """Comprobaciones que deben cumplirse para confiar en las tablas. Cada una compara
    Gold contra una fuente independiente (Silver o el propio PDF)."""
    gi = leer_silver(config, "gestion_inversion/gestion_inversion.csv")
    mp = leer_silver(config, "avance_plan/meta_producto.csv")
    ind = leer_silver(config, "avance_plan/indicador.csv")
    vigentes = act[~act["fila_rezagada"]]

    pares_gi = set(zip(gi["entidad_codigo"], gi["meta_producto_codigo"]))
    entidad_ok = [par in pares_gi for par in zip(fragmentos["entidad_codigo"], fragmentos["meta_producto_codigo"])]
    pares_ind = set(zip(a_fecha(ind["fecha_corte"]), ind["meta_producto_codigo"], ind["indicador_codigo"]))
    indicador_ok = [trio in pares_ind for trio in zip(fragmentos["fecha_corte"], fragmentos["meta_producto_codigo"],
                                                      fragmentos["indicador_codigo"])]
    # El corte siguiente debe ser siempre posterior y de la misma meta.
    orden_ok = (meta["fecha_corte_siguiente"].isna() | (meta["fecha_corte_siguiente"] > meta["fecha_corte"])).all()
    ultimo = meta["fecha_corte"].max()
    futuro_en_ultimo = int(meta.loc[meta["fecha_corte"] == ultimo, "riesgo_relativo_siguiente"].notna().sum())
    # La serie por año debe repetir, en el año reportado, lo programado y entregado del año.
    anios = sorted(config["plan"]["vigencias"].values())
    del_anio = lambda campo: pd.Series([act.at[i, f"{campo}_{a}"] for i, a in act["vigencia"].items()], index=act.index)
    serie_ok = all(act[campo].fillna(-1).eq(del_anio(campo).astype("Float64").fillna(-1)).all()
                   for campo in ["fisico_programado", "fisico_entregado"]) and act["vigencia"].isin(anios).all()

    pruebas = [
        ("Actividades: mismas filas que Silver", len(gi), len(act)),
        ("Actividades: sin duplicados por actividad y corte", 0,
         int(act.duplicated(["fecha_corte", "vigencia", *ID_ACTIVIDAD]).sum())),
        ("Metas: mismas filas que Silver (meta x corte)", len(mp), len(meta)),
        ("Indicadores: mismas filas que Silver (indicador x corte)", len(ind), len(indicadores)),
        ("Indicadores: cada uno pertenece a una meta del mismo corte", True,
         bool(indicadores.merge(meta[CLAVE_META], on=CLAVE_META, how="left", indicator=True)["_merge"].eq("both").all())),
        ("Metas: sin duplicados por meta y corte", 0, int(meta.duplicated(CLAVE_META).sum())),
        ("Ponderación: cada meta de cada corte tiene su peso en el Plan (%)", 100.0,
         round(100 * float(meta["peso_pdd"].notna().mean()), 2)),
        ("Ponderación: los pesos de las metas suman 1 en cada corte", True,
         bool((meta.groupby("fecha_corte")["peso_pdd"].sum() - 1).abs().lt(1e-6).all())),
        # Tolerancia de redondeo: hasta junio de 2025 la SDP publicó los avances con dos decimales.
        ("Niveles: cada corte tiene el avance oficial de la SDP por nivel (%)", 100.0,
         round(100 * float(niveles["avance_vigencia_oficial"].notna().mean()), 2)),
        ("Niveles: el avance ponderado reproduce el oficial de la SDP (diferencia < 0,05 puntos)", True,
         bool(niveles["diferencia_max_puntos"].notna().any() and niveles["diferencia_max_puntos"].dropna().lt(0.05).all())),
        ("Metas: cada corte tiene las 425 metas producto", 425, int(meta.groupby("fecha_corte").size().min())),
        ("Dinero: recursos programados no cambian al agregar (millones)",
         round(float(vigentes["recursos_programados"].sum()), 2), round(float(meta["recursos_programados"].sum()), 2)),
        ("Dinero: giros no cambian al agregar (millones)",
         round(float(vigentes["recursos_girados"].sum()), 2), round(float(meta["recursos_girados"].sum()), 2)),
        ("Avance oficial: idéntico al de Silver (suma de avance_vigencia)",
         round(float(a_numero(mp["avance_vigencia"]).sum()), 2), round(float(meta["avance_vigencia"].sum()), 2)),
        ("Narrativa: relatos cuya entidad y meta existen en Gestión-Inversión (%)", 100.0,
         round(100 * sum(entidad_ok) / len(entidad_ok), 2)),
        ("Narrativa: relatos cuyo indicador pertenece a esa meta según Avance del Plan (%)", 100.0,
         round(100 * sum(indicador_ok) / len(indicador_ok), 2)),
        ("Narrativa: rótulos del PDF = relatos con texto + celdas vacías", int(extraccion["rotulos_en_pdf"].sum()),
         int(extraccion["relatos_con_texto"].sum() + extraccion["celdas_vacias"].sum())),
        ("Narrativa: identificadores de relato sin repetir", 0, int(fragmentos["fragmento_id"].duplicated().sum())),
        ("Entidades: actividades con nombre normalizado (%)", 100.0,
         round(100 * float(act["entidad_nombre_sigla"].notna().mean()), 2)),
        ("Entidades: relatos con nombre normalizado (%)", 100.0,
         round(100 * float(fragmentos["entidad_nombre_sigla"].notna().mean()), 2)),
        ("Actividades: la serie por año coincide con lo programado y entregado del año reportado", True, bool(serie_ok)),
        ("Tiempo: el corte siguiente siempre es posterior", True, bool(orden_ok)),
        ("Tiempo: el último corte no tiene dato del futuro", 0, futuro_en_ultimo),
        ("DEA: toda eficiencia está entre 0 y 1", True,
         bool(meta["eficiencia_dea"].dropna().between(0, 1.0001).all())),
        ("DEA: cada grupo evaluado tiene al menos una meta en la frontera", True,
         bool(meta[meta["eficiencia_dea"].notna()].groupby(["fecha_corte", "grupo_dea"])["en_frontera"].any().all())),
    ]
    tabla = pd.DataFrame(pruebas, columns=["comprobacion", "esperado", "obtenido"])
    tabla["cumple"] = (tabla["esperado"] == tabla["obtenido"]).map({True: "Sí", False: "No"})
    return tabla.astype({"esperado": "string", "obtenido": "string"})


DESCRIPCION_TABLAS = {
    "gold_meta_corte": "Tabla principal. Una fila por meta producto y corte: avance físico oficial, dinero, barreras narradas y lo que pasó en el corte siguiente.",
    "gold_actividad_corte": "Detalle. Una fila por actividad y corte, con lo programado y entregado del año en curso, el avance año por año del Plan y los compromisos en vigencias futuras.",
    "gold_narrativa_fragmento": "Cada relato 'Retrasos y soluciones' o 'Avances y Logros' leído del PDF, con su página y su clasificación.",
    "gold_barrera_fragmento": "Cada barrera detectada en un relato, con la frase exacta que la sustenta.",
    "gold_indicador_corte": "Indicadores de cada meta producto por corte, con su avance oficial. Sirve para buscar y filtrar por indicador.",
    "gold_nivel_corte": "Avance de vigencia, transcurrido y del Plan para el Plan, cada objetivo estratégico y cada programa, ponderado como la SDP, junto al dato oficial cuando está disponible.",
    "gold_catalogo_barreras": "Definición de cada categoría de barrera y las expresiones que se buscan.",
    "gold_diccionario": "Significado, unidad y origen de cada columna.",
    "gold_control_calidad": "Comprobaciones automáticas: deben decir 'Sí' en la columna 'cumple'.",
    "gold_auditoria_extraccion": "Por cada PDF: cuántos rótulos tenía, cuántos relatos se obtuvieron y cuántas celdas estaban vacías.",
    "gold_auditoria_nlp_resumen": "Acierto del clasificador de barreras: precisión y sensibilidad. La fila que se debe citar es la del conjunto 'prueba', ponderada.",
    "gold_auditoria_nlp": "Los 180 relatos leídos por una persona y comparados uno a uno con el clasificador.",
    "gold_dea_grupo": "Eficiencia DEA resumida por grupo comparable y corte, con la prueba de estabilidad del grupo.",
    "gold_asociacion_barreras": "Objetivo 2: comparación de la eficiencia DEA entre metas que narran un problema y las que no.",
    "gold_modelo_particion": "Qué cortes se usaron para entrenar, elegir y probar el modelo predictivo.",
    "gold_modelo_metricas": "Objetivo 3: desempeño del modelo con cada conjunto de variables, frente a la línea base financiera.",
    "gold_modelo_importancia": "Qué variables pesan más en el modelo integrado.",
    "gold_prediccion_riesgo": "Alerta para el corte más reciente: probabilidad de rezago de cada meta en el corte siguiente.",
    "gold_modelo_calibracion": "Confiabilidad de las probabilidades: en cada décimo de metas, la probabilidad media frente a la proporción que de verdad se rezagó.",
    "gold_modelo_linea_base": "¿El modelo le gana a la respuesta obvia? En los cortes de prueba, el modelo frente a la persistencia («la rezagada hoy seguirá rezagada»), el orden por avance actual y la regla combinada, separando rezagos persistentes y nuevos, con intervalos de confianza.",
    "gold_modelo_costos":"Qué pasaría con otras razones de costo entre omitir un rezago y dar una falsa alarma.",
    "gold_modelo_explicacion": "Para cada meta del último corte, las cinco variables que más suben o bajan su riesgo (SHAP).",
    "gold_comparacion_riesgo": "Nueve variantes de la definición de rezago, comparadas por validez y por capacidad de anticipación.",
}


def construir_gold(config: dict, silencioso: bool = False) -> dict[str, pd.DataFrame]:
    if silencioso:                      # misma construcción, sin mensajes de avance
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            return construir_gold(config)
    print("1/5 Leyendo los relatos de los PDF por entidad...")
    crudos, extraccion = extraer_narrativas(config)
    fragmentos, barreras = clasificar_fragmentos(crudos)
    fragmentos.insert(fragmentos.columns.get_loc("entidad_nombre") + 1, "entidad_nombre_sigla",
                      fragmentos["entidad_codigo"].map(nombres_normalizados(config)).astype("string"))
    print("2/5 Preparando actividades y metas...")
    act = tabla_actividad_corte(config)
    meta = tabla_meta_corte(config, act, fragmentos, barreras)
    indicadores = tabla_indicador_corte(config)
    niveles = tabla_nivel_corte(config, meta)
    print("    Estimando eficiencia DEA por grupos comparables...")
    puntajes, dea_grupo = calcular_dea(meta, config)
    meta = meta.merge(puntajes.drop(columns=["metas_en_grupo", "eficiencia_dea_con_giros"]), on=CLAVE_META, how="left")
    # El anteproyecto pide no concluir con fronteras inestables: en esos grupos el puntaje
    # se deja vacío en la tabla principal (el detalle sigue en gold_dea_grupo).
    inestable = meta["grupo_estable"] == False  # noqa: E712
    meta.loc[inestable, ["eficiencia_dea", "brecha_eficiencia", "en_frontera", "holgura_insumo_pct"]] = pd.NA
    meta = agregar_objetivos(meta, config)
    print("    Entrenando y evaluando el modelo predictivo...")
    modelo = entrenar_y_evaluar(meta, config)
    print("3/5 Auditando...")
    auditoria_detalle, auditoria_resumen = evaluar_clasificador(fragmentos, barreras)
    tablas = {
        "gold_meta_corte": meta,
        "gold_actividad_corte": act,
        "gold_narrativa_fragmento": fragmentos,
        "gold_barrera_fragmento": barreras,
        "gold_indicador_corte": indicadores,
        "gold_nivel_corte": niveles,
        "gold_catalogo_barreras": catalogo_barreras(),
        "gold_diccionario": pd.DataFrame(DICCIONARIO, columns=["tabla", "columna", "significado", "unidad", "origen"]),
        "gold_control_calidad": control_calidad(config, act, meta, fragmentos, indicadores, extraccion, niveles),
        "gold_auditoria_extraccion": extraccion,
        "gold_auditoria_nlp_resumen": auditoria_resumen,
        "gold_auditoria_nlp": auditoria_detalle,
        "gold_dea_grupo": dea_grupo,
        "gold_asociacion_barreras": asociacion_barreras_eficiencia(meta),
        **modelo,
        "gold_comparacion_riesgo": comparar_definiciones_riesgo(meta, config),
    }
    documentadas = {(d[0], d[1]) for d in DICCIONARIO}
    sin_documentar = [(n, c) for n in list(tablas)[:6] for c in tablas[n].columns if (n, c) not in documentadas]
    if sin_documentar:
        raise ValueError(f"Columnas sin entrada en el diccionario: {sin_documentar}")

    print("4/5 Guardando CSV...")
    carpeta = ruta_gold(config)
    for viejo in carpeta.glob("gold_*"):          # evita que queden tablas de una versión anterior
        viejo.unlink()
    for nombre, tabla in tablas.items():
        guardar_csv(tabla, carpeta, nombre)
    print("5/5 Guardando el libro de Excel...")
    leame = pd.DataFrame([{"hoja": n.removeprefix("gold_"), "filas": len(t), "contenido": DESCRIPCION_TABLAS[n]}
                          for n, t in tablas.items()])
    with pd.ExcelWriter(carpeta / "gold_pdd.xlsx", engine="openpyxl") as libro:
        leame.to_excel(libro, sheet_name="LEAME", index=False)
        for nombre, tabla in tablas.items():
            hoja = tabla.copy()
            for columna in hoja.select_dtypes(include=["object", "string"]).columns:
                # Una celda de Excel admite hasta 32.767 caracteres; el CSV conserva el texto completo.
                hoja[columna] = hoja[columna].map(lambda v: v[:32000] if isinstance(v, str) else v)
            hoja.to_excel(libro, sheet_name=nombre.removeprefix("gold_")[:31], index=False)
    print(f"Listo: {carpeta}")
    return tablas

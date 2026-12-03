"""Descarga de la SDP y construcción de Silver dentro del repositorio.

Reemplaza al scraper externo (SDP_BCS_Pipeline_Optimizado) para los cortes nuevos:

1. descubrir()      recorre las páginas «Seguimiento a los Compromisos del Plan de Desarrollo BCS» de
                    sdp.gov.co (Avance PDD y Gestión-Inversión) y lista los archivos publicados: el Excel
                    de Avance del Plan, el Excel de Gestión-Inversión y el PDF «por entidad».
2. descargar()      baja los de cortes que el repositorio todavía no tiene a data/raw/<fuente>/<año>/<corte>/
                    y los registra en data/FUENTES.csv con su URL y su huella SHA-256.
3. actualizar_silver() agrega a los consolidados de Silver (meta_producto, indicador y gestion_inversion)
                    las filas de los cortes nuevos, con el mismo formato que ya tienen: nunca reescribe un
                    corte que ya está. validar_silver() comprueba que esa construcción reproduce, celda por
                    celda, lo que hay en Silver para los cortes cuyo Excel está en data/raw.

Los nombres de archivo de la SDP no son regulares (por ejemplo 02_avancefisico20241231_act20250219.xlsx o
01_avancefisico20251231_0_0.xlsx): el corte se toma de la primera fecha de fin de trimestre del nombre.
"""
from __future__ import annotations

import csv
import hashlib
import re
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timezone
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np
import pandas as pd

from pdd.comun import RAIZ

BASE = "https://www.sdp.gov.co/gestion-a-la-inversion/programacion-y-seguimiento-a-la-inversion/seguimiento"
PREFIJO = BASE + "/seguimiento-a-los-compromisos-del-plan-de-desarrollo-bcs"
# Variantes de dirección que usa la SDP para cada publicación (se prueban con sufijos -0, -1, -2…).
TIPOS_DE_PAGINA = ["avance-pdd", "gestion-inversion", "gestion", "inversion"]
AGENTE = "Mozilla/5.0 (compatible; FocoPDD/1.0; seguimiento academico del PDD)"
PRIMER_CORTE = "2024-09-30"
FIN_DE_TRIMESTRE = {"0331", "0630", "0930", "1231"}
FUENTES = RAIZ / "data" / "FUENTES.csv"
CAMPOS_FUENTES = ["archivo", "descripcion", "bytes", "sha256", "url_origen", "fecha_publicacion", "fecha_descarga"]
SILVER = {"meta": "avance_plan/meta_producto.csv", "indicador": "avance_plan/indicador.csv",
          "gestion": "gestion_inversion/gestion_inversion.csv"}


# ----------------------------------------------------------------------------------------------- red
class SinConexionSDP(RuntimeError):
    """sdp.gov.co no responde: no se puede saber si hay cortes nuevos (no es lo mismo que «no hay nada nuevo»)."""


ULTIMO_ERROR: dict[str, str] = {}


def _leer_url(url: str, intentos: int = 2, espera: int = 30) -> bytes | None:
    """Contenido de la dirección, o None si no existe (404). Los demás fallos (tiempo agotado, conexión
    rechazada, 403…) también devuelven None, pero quedan en ULTIMO_ERROR para poder distinguirlos."""
    for intento in range(intentos):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": AGENTE}), timeout=espera) as r:
                ULTIMO_ERROR.pop(url, None)
                return r.read()
        except urllib.error.HTTPError as e:
            ULTIMO_ERROR[url] = f"HTTP {e.code}"
            if e.code == 404:
                return None
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            ULTIMO_ERROR[url] = f"{type(e).__name__}: {getattr(e, 'reason', e)}"
        time.sleep(2 * (intento + 1))
    return None


def comprobar_conexion() -> None:
    """Falla de inmediato, con el motivo, si la página de seguimiento de la SDP no responde."""
    if _leer_url(BASE) is None:
        raise SinConexionSDP(f"No se pudo leer {BASE} ({ULTIMO_ERROR.get(BASE, 'sin respuesta')}). "
                             "Sin esa página no se puede saber si hay cortes nuevos.")


def corte_del_nombre(nombre: str) -> str | None:
    """Primera fecha de fin de trimestre en el nombre del archivo: AAAAMMDD (20240930) o DDMMAAAA (30092024)."""
    for texto in re.findall(r"\d{8}", nombre):
        for a, m, d in [(texto[:4], texto[4:6], texto[6:]), (texto[4:], texto[2:4], texto[:2])]:
            if a.startswith("20") and m + d in FIN_DE_TRIMESTRE:
                return f"{a}-{m}-{d}"
    return None


def clasificar(nombre: str) -> str | None:
    """avance (Excel de Avance del Plan), gestion (Excel de Gestión-Inversión) o informe (PDF por entidad)."""
    n = nombre.lower()
    if n.endswith(".xlsx") and "avancefisico" in n:
        return "avance"
    if n.endswith(".xlsx") and "gestioninversion" in n and "entidad" not in n:
        return "gestion"
    # La SDP publica tres PDF «por entidad» por corte (gestión, inversión y gestión-inversión); el proyecto lee
    # los relatos del de gestión-inversión (pa_cg_ci_… o …gestioninversion…entidad…).
    if n.endswith(".pdf") and (("gestioninversion" in n and "entidad" in n) or "pa_cg_ci" in n or "componentegestioninversion" in n):
        return "informe"
    return None


def descubrir(max_sufijo: int = 40) -> list[dict]:
    """Archivos publicados por la SDP para el Plan BCS: [{tipo, corte, nombre, url, pagina}].
    Lanza SinConexionSDP si la SDP no responde, en vez de devolver una lista vacía que parecería «sin novedades»."""
    comprobar_conexion()
    paginas = []
    for tipo in TIPOS_DE_PAGINA:
        vacias = 0
        for sufijo in [""] + [f"-{n}" for n in range(max_sufijo)]:
            url = f"{PREFIJO}-{tipo}{sufijo}"
            html = _leer_url(url)
            if html is None or b"P\xc3\xa1gina no encontrada" in html:
                vacias += 1
                if vacias >= 4 and sufijo:        # tras cuatro direcciones vacías seguidas no hay más
                    break
                continue
            vacias = 0
            paginas.append((url, html.decode("utf-8", "replace")))
    archivos, vistos = [], set()
    for url_pagina, html in paginas:
        for enlace in re.findall(r'href="(https?://www\.sdp\.gov\.co/sites/default/files/[^"]+\.(?:xlsx|pdf))"', html, re.I):
            nombre = enlace.rsplit("/", 1)[-1]
            tipo, corte = clasificar(nombre), corte_del_nombre(nombre)
            if tipo and corte and corte >= PRIMER_CORTE and enlace not in vistos:
                vistos.add(enlace)
                archivos.append({"tipo": tipo, "corte": corte, "nombre": nombre, "url": enlace, "pagina": url_pagina})
    return sorted(archivos, key=lambda a: (a["corte"], a["tipo"], a["nombre"]))


# ------------------------------------------------------------------------------------------- fuentes
def huella(ruta: Path) -> str:
    return hashlib.sha256(ruta.read_bytes()).hexdigest()


def leer_fuentes() -> dict[str, dict]:
    with open(FUENTES, encoding="utf-8-sig", newline="") as f:
        return {r["archivo"]: r for r in csv.DictReader(f, delimiter=";")}


def guardar_fuentes(fuentes: dict[str, dict]) -> None:
    with open(FUENTES, "w", encoding="utf-8-sig", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=CAMPOS_FUENTES, delimiter=";")
        escritor.writeheader()
        escritor.writerows(fuentes.values())        # conserva el orden del registro; lo nuevo va al final


def registrar(fuentes: dict[str, dict], ruta: Path, descripcion: str, url: str = "") -> None:
    relativa = ruta.relative_to(RAIZ).as_posix()
    previa = fuentes.get(relativa, {})
    fuentes[relativa] = {"archivo": relativa, "descripcion": descripcion or previa.get("descripcion", ""),
                         "bytes": str(ruta.stat().st_size), "sha256": huella(ruta),
                         "url_origen": url or previa.get("url_origen", ""),
                         "fecha_publicacion": previa.get("fecha_publicacion", ""),
                         "fecha_descarga": previa.get("fecha_descarga") or datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")}


def carpeta_raw(tipo: str, corte: str) -> Path:
    fuente = "avance_plan" if tipo == "avance" else "gestion_inversion"
    return RAIZ / "data" / "raw" / fuente / corte[:4] / corte


def ya_tiene(tipo: str, corte: str) -> bool:
    carpeta = carpeta_raw(tipo, corte)
    return carpeta.exists() and any(clasificar(p.name) == tipo for p in carpeta.iterdir() if not p.name.startswith("~$"))


def descargar(archivos: list[dict], plan_codigo: str = "17") -> list[Path]:
    """Baja los archivos de cortes que el repositorio no tiene (uno por tipo y corte) y los registra."""
    from pdd.narrativas import es_reporte_por_entidad
    fuentes, nuevos = leer_fuentes(), []
    for a in archivos:
        if ya_tiene(a["tipo"], a["corte"]):
            continue
        contenido = _leer_url(a["url"])
        if not contenido:
            print(f"   no se pudo descargar {a['url']}")
            continue
        destino = carpeta_raw(a["tipo"], a["corte"]) / a["nombre"]
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(contenido)
        if a["tipo"] == "informe" and es_reporte_por_entidad(destino, plan_codigo) != a["corte"]:
            destino.unlink()                      # no es el reporte por entidad del Plan, o es de otro corte
            continue
        registrar(fuentes, destino, "Archivo original de la SDP", a["url"])
        nuevos.append(destino)
        print(f"   descargado {destino.relative_to(RAIZ).as_posix()}")
    guardar_fuentes(fuentes)
    return nuevos


# -------------------------------------------------------------------------------------------- silver
def _num17(v) -> str:
    """Número con coma decimal: enteros tal cual y decimales en su forma más corta exacta (repr). El consolidado
    del scraper guardaba el texto literal del Excel (a veces con 17 cifras, como 4514,1099999999997); es el
    mismo número de punto flotante, así que Gold lee exactamente el mismo valor."""
    if v is None or (isinstance(v, float) and pd.isna(v)) or v == "":
        return ""
    if isinstance(v, bool):
        return str(int(v))
    if isinstance(v, (int,)) and not isinstance(v, bool):
        return str(v)
    if isinstance(v, float):
        return (str(int(v)) if v.is_integer() else repr(v)).replace(".", ",")
    return str(v)


def _texto(v) -> str:
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return ""
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    if isinstance(v, (datetime, pd.Timestamp)):
        return v.strftime("%d/%m/%Y")
    return str(v)


def _normalizar_avance(hoja: pd.DataFrame) -> pd.DataFrame:
    """Encabezados de las tres versiones del Excel de Avance del Plan a los nombres de Silver."""
    sinonimos = {
        "plancodigo": "plan_codigo", "codigopd": "plan_codigo", "plannombre": "plan_nombre", "nombrepd": "plan_nombre",
        "plansigla": "plan_sigla", "siglapd": "plan_sigla",
        "plannivel1codigo": "objetivo_codigo", "codigocomponenten1": "objetivo_codigo",
        "plannivel1nombre": "objetivo_nombre", "nombrecomponenten1": "objetivo_nombre",
        "plannivel2codigo": "programa_codigo", "codigocomponenten2": "programa_codigo",
        "plannivel2nombre": "programa_nombre", "nombrecomponenten2": "programa_nombre",
        "planmetaproductocodigo": "meta_producto_codigo", "codigometaproducto": "meta_producto_codigo", "codigompd": "meta_producto_codigo",
        "planmetaproductonombre": "meta_producto_nombre", "nombremetaproducto": "meta_producto_nombre", "nombrempd": "meta_producto_nombre",
        "planindicadorcodigo": "indicador_codigo", "codigoindicador": "indicador_codigo",
        "planindicadornombre": "indicador_nombre", "nombreindicador": "indicador_nombre",
        "avancevigencia": "avance_vigencia", "avancetranscurrido": "avance_transcurrido", "avanceplan": "avance_plan",
        "ods": "ods", "odsmeta": "ods_meta",
    }
    return hoja.rename(columns={c: sinonimos[k] for c in hoja.columns if (k := str(c).lower().replace("_", "")) in sinonimos})


def _numeros_crudos(archivo: Path, hoja: str) -> pd.DataFrame:
    """La hoja como texto tal cual está en el XML del .xlsx: los números conservan su escritura original
    (0.18375 o 0.60404999999999998). Encabezados en la fila 1; una fila del resultado por fila del archivo."""
    import zipfile
    from xml.etree import ElementTree as ET
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
          "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
    with zipfile.ZipFile(archivo) as z:
        libro = ET.fromstring(z.read("xl/workbook.xml"))
        rid = next(s.get(f"{{{ns['r']}}}id") for s in libro.find("m:sheets", ns) if s.get("name") == hoja)
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        destino = next(r.get("Target") for r in rels if r.get("Id") == rid).lstrip("/")
        destino = destino if destino.startswith("xl/") else "xl/" + destino
        compartidas = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", ns):
                compartidas.append("".join(t.text or "" for t in si.iter(f"{{{ns['m']}}}t")))
        filas = {}
        for fila in ET.fromstring(z.read(destino)).find("m:sheetData", ns):
            for c in fila:
                ref, tipo = c.get("r"), c.get("t")
                v = c.find("m:v", ns)
                texto = "".join(t.text or "" for t in c.iter(f"{{{ns['m']}}}t")) if tipo == "inlineStr" else (v.text if v is not None else "")
                if tipo == "s" and texto:
                    texto = compartidas[int(texto)]
                columna = "".join(ch for ch in ref if ch.isalpha())
                filas.setdefault(int(ref[len(columna):]), {})[columna] = texto or ""
    encabezado = filas.pop(1)
    return pd.DataFrame([[filas[n].get(col, "") for col in encabezado] for n in sorted(filas)], columns=list(encabezado.values()))


def filas_avance(archivo: Path, corte: str, hoja: str) -> pd.DataFrame:
    """Filas de Silver (meta_producto o indicador) de un Excel de Avance del Plan, para un corte.
    Igual que el consolidado del scraper: los textos se copian tal cual (sin recortar espacios); los nombres de
    objetivo y programa de los indicadores salen de la hoja MetaProducto; los avances en proporción se redondean
    a cuatro decimales antes de pasarlos a porcentaje con dos; y si la hoja no trae ODS (formato de 2024), se toma
    el de la misma meta en Silver."""
    columnas = pd.read_csv(RAIZ / "data" / "silver" / SILVER["meta" if hoja == "MetaProducto" else "indicador"],
                           sep="|", encoding="utf-8-sig", nrows=0).columns.tolist()
    t = _normalizar_avance(pd.read_excel(archivo, sheet_name=hoja, dtype=object))
    t["meta_producto_codigo"] = t["meta_producto_codigo"].map(_texto)
    if hoja != "MetaProducto":
        metas = _normalizar_avance(pd.read_excel(archivo, sheet_name="MetaProducto", dtype=object))
        metas["meta_producto_codigo"] = metas["meta_producto_codigo"].map(_texto)
        nombres = metas.drop_duplicates("meta_producto_codigo").set_index("meta_producto_codigo")
        for c in ("objetivo_nombre", "programa_nombre"):
            t[c] = t["meta_producto_codigo"].map(nombres[c]).fillna(t[c])
    if hoja == "MetaProducto" and "ods" not in t:
        previo = pd.read_csv(RAIZ / "data" / "silver" / SILVER["meta"], sep="|", encoding="utf-8-sig", dtype=str,
                             keep_default_na=False).drop_duplicates("meta_producto_codigo", keep="last").set_index("meta_producto_codigo")
        t["ods"], t["ods_meta"] = t["meta_producto_codigo"].map(previo["ods"]), t["meta_producto_codigo"].map(previo["ods_meta"])
    avances = ["avance_vigencia", "avance_transcurrido", "avance_plan"]
    valores = pd.concat([pd.to_numeric(t[c], errors="coerce") for c in avances if c in t]).abs()
    en_proporcion = valores.max() <= 1.5        # hasta 2025 en porcentaje (28,21); después en proporción (0,2821)
    # Los avances se redondean a dos decimales (hacia arriba en la mitad) a partir del TEXTO del número guardado
    # en el archivo (0.18375 → 18,38), no de su valor binario (0,183749999… → 18,37), igual que el consolidado del
    # scraper. Si el texto no se puede alinear con las filas, se usa el valor binario.
    crudo = _normalizar_avance(_numeros_crudos(archivo, hoja))
    alineado = (len(crudo) == len(t) and "meta_producto_codigo" in crudo
                and (crudo["meta_producto_codigo"].map(lambda x: str(int(float(x))) if x else "").to_numpy()
                     == t["meta_producto_codigo"].to_numpy()).all())
    escala = Decimal(100) if en_proporcion else Decimal(1)
    redondear = lambda d: str((d * escala).quantize(Decimal("0.01"), ROUND_HALF_UP)).replace(".", ",")
    salida = pd.DataFrame({"fecha_corte": pd.Timestamp(corte).strftime("%d/%m/%Y")}, index=t.index)
    for c in columnas:
        if c == "fecha_corte":
            continue
        if c in avances:
            if alineado and c in crudo:
                salida[c] = [redondear(Decimal(x)) if x else "" for x in crudo[c]]
            else:
                v = pd.to_numeric(t[c], errors="coerce") if c in t else pd.Series(float("nan"), index=t.index)
                salida[c] = v.map(lambda x: "" if pd.isna(x) else redondear(Decimal(float(x))))
        elif c in ("objetivo_codigo", "programa_codigo"):
            salida[c] = t[c].map(_texto).str.zfill(2) if c in t else ""
        else:
            salida[c] = t[c].map(_texto) if c in t else ""
    return salida[columnas]


def filas_gestion(archivo: Path, corte: str) -> pd.DataFrame:
    """Filas de Silver (gestion_inversion) de la hoja «datos» del Excel de Gestión-Inversión."""
    columnas = pd.read_csv(RAIZ / "data" / "silver" / SILVER["gestion"], sep="|", encoding="utf-8-sig", nrows=0).columns.tolist()
    t = pd.read_excel(archivo, sheet_name="datos", dtype=object)
    t.columns = [str(c).lower().replace("plan_nivel1", "objetivo").replace("plan_nivel2", "programa")
                 .replace("plan_meta_producto", "meta_producto") for c in t.columns]
    salida = pd.DataFrame({"fecha_corte": pd.Timestamp(corte).strftime("%d/%m/%Y")}, index=t.index)
    for c in columnas:
        if c == "fecha_corte":
            continue
        if c not in t:
            salida[c] = ""
        elif t[c].map(lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)).any() and not c.endswith(("_codigo", "_bpin")):
            salida[c] = t[c].map(_num17)
        else:
            salida[c] = t[c].map(_texto)
    # Los números se escriben como están en el archivo (4514.1099999999997 → 4514,1099999999997), igual que el
    # consolidado del scraper. Si el texto no se puede alinear con las filas, queda la forma corta exacta.
    crudo = _numeros_crudos(archivo, "datos")
    crudo.columns = [str(c).lower().replace("plan_nivel1", "objetivo").replace("plan_nivel2", "programa")
                     .replace("plan_meta_producto", "meta_producto") for c in crudo.columns]
    if len(crudo) == len(t) and (crudo["proyecto_actividad_codigo"].to_numpy() == salida["proyecto_actividad_codigo"].to_numpy()).all():
        for c in columnas:
            if c in crudo and c.startswith("proyecto_actividad_") and c not in NO_NUMERICAS:
                salida[c] = crudo[c].str.replace(".", ",", regex=False).to_numpy()
    return salida[columnas]


def _cortes_en(relativa: str) -> set[str]:
    t = pd.read_csv(RAIZ / "data" / "silver" / relativa, sep="|", encoding="utf-8-sig", dtype=str, usecols=["fecha_corte"],
                    keep_default_na=False)
    return {pd.to_datetime(f, dayfirst=True).strftime("%Y-%m-%d") for f in t["fecha_corte"].unique()}


def _excel_del_corte(tipo: str, corte: str) -> Path | None:
    carpeta = carpeta_raw(tipo, corte)
    candidatos = sorted(p for p in carpeta.glob("*.xlsx") if clasificar(p.name) == tipo and not p.name.startswith("~$")) if carpeta.exists() else []
    return candidatos[-1] if candidatos else None


def _agregar(relativa: str, filas: pd.DataFrame) -> None:
    ruta = RAIZ / "data" / "silver" / relativa
    with open(ruta, "a", encoding="utf-8", newline="") as f:
        filas.to_csv(f, sep="|", index=False, header=False, lineterminator="\n")


def actualizar_silver() -> list[str]:
    """Agrega a Silver los cortes que tienen Excel en data/raw y todavía no están en los consolidados."""
    cambios = []
    cortes = sorted({p.parent.name for p in (RAIZ / "data" / "raw").glob("*/*/*/*.xlsx")})
    for corte in cortes:
        avance = _excel_del_corte("avance", corte)
        if avance:
            for clave, hoja in [("meta", "MetaProducto"), ("indicador", "Indicadores")]:
                if corte not in _cortes_en(SILVER[clave]):
                    _agregar(SILVER[clave], filas_avance(avance, corte, hoja))
                    cambios.append(f"{SILVER[clave]} + {corte}")
        gestion = _excel_del_corte("gestion", corte)
        if gestion and corte not in _cortes_en(SILVER["gestion"]):
            _agregar(SILVER["gestion"], filas_gestion(gestion, corte))
            cambios.append(f"{SILVER['gestion']} + {corte}")
    if cambios:
        fuentes = leer_fuentes()
        for clave, relativa in SILVER.items():
            n = len(_cortes_en(relativa))
            previa = fuentes.get(f"data/silver/{relativa}", {}).get("descripcion", "")
            descripcion = re.sub(r"\d+ cortes", f"{n} cortes", previa) if previa else f"Consolidado de Silver, {n} cortes"
            registrar(fuentes, RAIZ / "data" / "silver" / relativa, descripcion)
        guardar_fuentes(fuentes)
    return cambios


NO_NUMERICAS = {"proyecto_actividad_codigo", "proyecto_actividad_nombre", "proyecto_actividad_tipo_anualizacion",
                "proyecto_actividad_estado"}


def _numericas(clave: str, columnas) -> list[str]:
    if clave == "gestion":
        return [c for c in columnas if c.startswith("proyecto_actividad_") and c not in NO_NUMERICAS]
    return ["avance_vigencia", "avance_transcurrido", "avance_plan"]


def validar_silver() -> list[dict]:
    """Reconstruye desde data/raw cada corte que ya está en Silver y lo compara celda por celda, por fila
    (misma meta, indicador o actividad). Cada fila queda como «exacta», «solo redondeo» (los textos iguales y los
    números a menos de 0,01 puntos en los avances, o a menos de una parte en mil millones en gestión) o «distinta».
    Una construcción correcta no tiene filas distintas."""
    resultado = []
    actuales = {k: pd.read_csv(RAIZ / "data" / "silver" / v, sep="|", encoding="utf-8-sig", dtype=str, keep_default_na=False)
                for k, v in SILVER.items()}
    llaves = {"meta": ["meta_producto_codigo"], "indicador": ["meta_producto_codigo", "indicador_codigo"],
              "gestion": ["entidad_codigo", "proyecto_codigo", "proyecto_actividad_codigo", "meta_producto_codigo"]}
    numero = lambda serie: pd.to_numeric(serie.str.replace(",", ".", regex=False), errors="coerce")
    cortes = sorted({p.parent.name for p in (RAIZ / "data" / "raw").glob("*/*/*/*.xlsx")})
    for corte in cortes:
        fecha = pd.Timestamp(corte).strftime("%d/%m/%Y")
        pares = []
        if (a := _excel_del_corte("avance", corte)):
            pares += [("meta", filas_avance(a, corte, "MetaProducto")), ("indicador", filas_avance(a, corte, "Indicadores"))]
        if (g := _excel_del_corte("gestion", corte)):
            pares.append(("gestion", filas_gestion(g, corte)))
        for clave, nuevas in pares:
            viejas = actuales[clave][actuales[clave]["fecha_corte"] == fecha]
            if viejas.empty:
                continue
            v, n = viejas.set_index(llaves[clave]), nuevas[viejas.columns].set_index(llaves[clave])
            comunes = v.index.intersection(n.index)
            v, n = v.loc[comunes].sort_index(), n.loc[comunes].sort_index()
            num = _numericas(clave, v.columns)
            texto = [c for c in v.columns if c not in num]
            iguales_texto = (v[texto].to_numpy() == n[texto].to_numpy()).all(axis=1)
            iguales_exacto = iguales_texto & (v[num].to_numpy() == n[num].to_numpy()).all(axis=1)
            a, b = v[num].apply(numero).to_numpy(), n[num].apply(numero).to_numpy()
            if clave == "gestion":
                cerca = np.isclose(a, b, rtol=1e-9, atol=1e-9, equal_nan=True).all(axis=1)
            else:
                cerca = (np.isclose(a, b, rtol=0, atol=0.0100001, equal_nan=True)).all(axis=1)
            resultado.append({"consolidado": SILVER[clave], "corte": corte, "filas": len(viejas),
                              "sin_par": len(viejas) + len(nuevas) - 2 * len(comunes),
                              "exactas": int(iguales_exacto.sum()), "solo_redondeo": int((iguales_texto & cerca & ~iguales_exacto).sum()),
                              "distintas": int((~(iguales_texto & cerca)).sum())})
    return resultado

"""Reconstruye tablero/plantilla_foco.html a partir del diseño original y de los ajustes del equipo.

Uso, desde la raíz del repositorio:
    python scripts/construir_plantilla.py
    python scripts/generar_tablero.py

tablero/plantilla_foco_base.html es el diseño original del tablero (aplicación ya compilada, sin
datos). Cada script scripts/ajustar_*.py le aplica un ajuste reemplazando fragmentos exactos; el orden
importa porque algunos ajustes parten de lo que dejó el anterior. El resultado es
tablero/plantilla_foco.html, que generar_tablero.py llena con los datos Gold.

Para cambiar el diseño: edite (o agregue) un script de ajuste, súmelo a AJUSTES y vuelva a ejecutar.
"""
import importlib.util
import sys
import shutil
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
BASE = RAIZ / "tablero" / "plantilla_foco_base.html"
PLANTILLA = RAIZ / "tablero" / "plantilla_foco.html"
AJUSTES = [
    "ajustar_encabezado",    # título y filtros en un recuadro fijo; fecha de corte junto a «Filtros»
    "ajustar_tarjetas",      # tarjetas del Panorama: programado, girado, comprometido, rezagadas, alerta
    "ajustar_graficas",      # leyendas abajo, gráficas que llenan su celda, franja del año del corte
    "ajustar_bandeja",       # tabla de metas: títulos completos y fijos, columna «Girado»
    "ajustar_detalle",       # detalle de la meta: tarjetas con semáforo, relatos antes que gráficas
    "ajustar_actividades",   # gráfica de avance por año al pasar el cursor; encabezado fijo
    "ajustar_descargas",     # descarga de archivos fuente por corte en la barra lateral
    "ajustar_tema",          # modo oscuro activable
    "ajustar_senal",         # señal prioritaria de cada meta en lugar de «Rezagada»
    "ajustar_filtros",       # filtros de indicador y de actividad
    "ajustar_valores",       # botón para ver montos y cantidades en lugar de porcentajes
    "ajustar_navegacion",    # clic en las gráficas y tarjetas lleva a la sección con el detalle
    "ajustar_niveles",       # filtros por plan, objetivo y programa; avance ponderado como la SDP
    "ajustar_graficas_dinero",  # gráficas de evolución en pesos con el botón de montos
    "ajustar_limpiar",       # «Limpiar filtros» visible debajo del botón «Filtros»
    "ajustar_seleccion",     # abrir una meta la deja sola en «Metas»; actividades sin columnas repetidas
    "ajustar_ficha",         # ficha técnica completa: decisiones, cálculos, alarmas y guía de uso
    "ajustar_movil",       # uso cómodo en celular (Android e iOS)
    "ajustar_v2",            # diseño aprobado el 2/12/2026: títulos, tarjetas, eje dinámico, detalle de la meta
]


def aplicar(nombre: str) -> str:
    especificacion = importlib.util.spec_from_file_location(nombre, RAIZ / "scripts" / f"{nombre}.py")
    modulo = importlib.util.module_from_spec(especificacion)
    especificacion.loader.exec_module(modulo)
    modulo.main()
    return modulo.MARCA


def verificar(marcas: list) -> None:
    """Comprueba que quedaron todos los ajustes y, si Node está instalado, que el programa no tiene
    errores de sintaxis (un ajuste mal escrito deja el tablero en blanco)."""
    import re
    import subprocess
    import tempfile
    html = PLANTILLA.read_text(encoding="utf-8")
    faltan = [m for m in marcas if m not in html]
    if faltan:
        sys.exit(f"La plantilla quedó incompleta; faltan los ajustes: {faltan}")
    if shutil.which("node"):
        programa = max(re.findall(r"<script>(.*?)</script>", html, re.S), key=len)
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
            f.write(programa)
        resultado = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
        Path(f.name).unlink(missing_ok=True)
        if resultado.returncode != 0:
            sys.exit("El programa del tablero tiene un error de sintaxis: " + resultado.stderr.strip().splitlines()[-1])
        print("Sintaxis del programa revisada con Node: sin errores.")
    else:
        print("Node no está instalado: no se revisó la sintaxis del programa.")


def copiar_base() -> None:
    """Copia el diseño original. En Windows el archivo puede quedar bloqueado un instante (antivirus,
    indexador o el servidor de vista previa): se reintenta antes de rendirse."""
    import time
    for intento in range(5):
        try:
            shutil.copyfile(BASE, PLANTILLA)
            return
        except OSError:
            if intento == 4:
                raise
            time.sleep(0.5 * (intento + 1))


def construir() -> list:
    """Copia el diseño original y aplica todos los ajustes. Si Windows bloquea la plantilla a mitad de
    camino, se vuelve a empezar desde el diseño original (nunca se sigue sobre un archivo a medio escribir)."""
    import time
    for intento in range(3):
        try:
            copiar_base()
            return [aplicar(nombre) for nombre in AJUSTES]
        except OSError as error:
            if intento == 2:
                raise
            print(f"La plantilla estaba bloqueada ({error.strerror}); se vuelve a construir desde el diseño original.")
            time.sleep(1 + intento)


if __name__ == "__main__":
    marcas = construir()
    verificar(marcas)
    print(f"Plantilla lista: {PLANTILLA.relative_to(RAIZ)} ({len(AJUSTES)} ajustes sobre el diseño original)")

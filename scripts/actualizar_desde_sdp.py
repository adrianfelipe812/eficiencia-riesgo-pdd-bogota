"""Actualiza todo el proyecto desde la página de la SDP, sin intervención manual.

Uso, desde la raíz del repositorio:
    python scripts/actualizar_desde_sdp.py              # busca, descarga y, si hay algo nuevo, regenera todo
    python scripts/actualizar_desde_sdp.py --solo-buscar  # solo lista lo que hay publicado y lo que falta

Pasos:
  1. Busca en sdp.gov.co los archivos publicados del Plan BCS (Avance del Plan, Gestión-Inversión y el PDF
     por entidad) y descarga los de cortes que el repositorio no tiene (pdd/sdp.py).
  2. Agrega esos cortes a Silver, con el mismo formato de los consolidados existentes.
  3. Si hubo algo nuevo: normaliza entidades, lleva las ponderaciones y niveles a Silver, reconstruye Gold,
     regenera el tablero y audita contra los archivos originales.

Si no hay nada nuevo, no toca ningún archivo. Lo ejecuta cada semana el flujo de GitHub Actions
«Actualizar desde la SDP», que abre un pull request con los cambios para que el equipo lo revise.
"""
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from pdd import sdp  # noqa: E402

PASOS = [["scripts/normalizar_entidades.py"], ["scripts/ponderar_plan.py"], ["scripts/construir_gold.py"],
         ["scripts/generar_tablero.py"], ["scripts/auditar_gold.py"], ["scripts/validar_muestra.py"]]
OBLIGATORIOS = {"scripts/ponderar_plan.py", "scripts/construir_gold.py", "scripts/generar_tablero.py"}


def main() -> int:
    print("1/3 Buscando publicaciones en sdp.gov.co…")
    try:
        publicados = sdp.descubrir()
    except sdp.SinConexionSDP as error:
        print(f"\nERROR: {error}")
        return 2
    if not publicados:
        # La SDP ya publicó al menos 16 archivos del Plan: no encontrar ninguno es un fallo, no una buena noticia.
        print("\nERROR: no se encontró ningún archivo publicado del Plan BCS. La SDP pudo cambiar sus páginas;"
              " revise pdd/sdp.py (TIPOS_DE_PAGINA y clasificar).")
        return 2
    faltan = [a for a in publicados if not sdp.ya_tiene(a["tipo"], a["corte"])]
    print(f"   {len(publicados)} archivos publicados del Plan BCS; {len(faltan)} de cortes que el repositorio no tiene")
    for a in faltan:
        print(f"   · {a['corte']} {a['tipo']:<8} {a['nombre']}")
    if "--solo-buscar" in sys.argv:
        return 0

    nuevos = sdp.descargar(faltan) if faltan else []
    print("2/3 Actualizando Silver…")
    cambios = sdp.actualizar_silver()
    for c in cambios:
        print(f"   {c}")
    if not nuevos and not cambios:
        print("\nSin cortes nuevos: no se cambió ningún archivo.")
        return 0

    print("3/3 Regenerando Gold, el tablero y las verificaciones…")
    fallas = []
    for paso in PASOS:
        print(f"\n=== {paso[0]} ===", flush=True)
        if subprocess.run([sys.executable, *paso], cwd=RAIZ).returncode != 0:
            fallas.append(paso[0])
            if paso[0] in OBLIGATORIOS:
                print(f"\nSe detuvo en {paso[0]}.")
                return 1
    resumen = f"\nActualizado con {len(nuevos)} archivos nuevos y {len(cambios)} cambios en Silver."
    if fallas:
        resumen += f" Revise los avisos de: {', '.join(fallas)}."
    print(resumen)
    return 0


if __name__ == "__main__":
    sys.exit(main())

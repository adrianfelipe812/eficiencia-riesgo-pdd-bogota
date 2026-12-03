"""Comprueba que el scraper del repositorio (pdd/sdp.py) reproduce Silver.

Uso, desde la raíz del repositorio:
    python scripts/validar_scraper.py

Reconstruye desde los Excel originales de data/raw cada corte que ya está en los consolidados de Silver
(meta_producto, indicador y gestion_inversion) y lo compara fila por fila. Termina con error si alguna fila
es distinta; las de «solo redondeo» (números iguales hasta la decimosexta cifra) se informan pero no fallan.
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

import pandas as pd  # noqa: E402

from pdd.sdp import validar_silver  # noqa: E402

if __name__ == "__main__":
    tabla = pd.DataFrame(validar_silver())
    print(tabla.to_string(index=False))
    total = tabla[["filas", "exactas", "solo_redondeo", "distintas", "sin_par"]].sum()
    print(f"\n{int(total['filas'])} filas comparadas: {int(total['exactas'])} exactas, "
          f"{int(total['solo_redondeo'])} solo con redondeo, {int(total['distintas'])} distintas, {int(total['sin_par'])} sin par")
    ok = total["distintas"] == 0 and total["sin_par"] == 0
    print("SCRAPER VALIDADO: reproduce Silver." if ok else "EL SCRAPER NO REPRODUCE SILVER: revise las filas distintas.")
    sys.exit(0 if ok else 1)

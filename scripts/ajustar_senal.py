"""Señal prioritaria de cada meta en tablero/plantilla_foco.html (diseño compilado).

Donde antes decía «Rezagada» (fila de la bandeja de metas y cabecera del detalle) ahora aparece la señal
más grave de la meta en el corte: Sin avance, Sobregirado, Sin compromiso, Rezagada, Avance bajo,
Entregas pendientes, Comprometido sin producto o Giro lento, en ese orden de prioridad. Las cuatro primeras
van en rojo y las demás en ámbar; al pasar el cursor (o en el detalle) se ve la explicación con las cifras.
La regla está en senal_prioritaria() de scripts/generar_tablero.py (dato «sg» de cada meta).

Va después de ajustar_detalle.py. Si la plantilla ya tiene el ajuste, no hace nada.

    python scripts/ajustar_senal.py
"""
from pathlib import Path

PLANTILLA = Path(__file__).resolve().parents[1] / "tablero" / "plantilla_foco.html"
MARCA = "/* senal-prioritaria */"
CSS = MARCA + "\n.enc-senal-exp{font-weight:400;color:#64748b}\nhtml.enc-oscuro .enc-senal-exp{color:#a29e96}\n"

CAMBIOS = [
    # Fila de la bandeja de metas.
    ('ot.rz===1&&(0,u.jsxs)(u.Fragment,{children:[(0,u.jsx)("span",{"aria-hidden":"true",className:"text-slate-300",children:"\\xB7"}),'
     '(0,u.jsx)("span",{className:"font-semibold text-amber-800",children:"Rezagada"})]})',
     'ot.sg&&(0,u.jsxs)(u.Fragment,{children:[(0,u.jsx)("span",{"aria-hidden":"true",className:"text-slate-300",children:"\\xB7"}),'
     '(0,u.jsx)("span",{className:`font-semibold ${ot.sg[1]==="r"?"text-red-700":"text-amber-700"}`,title:ot.sg[2],children:ot.sg[0]})]})'),
    # Cabecera del detalle de la meta.
    ('(f.rz===1||f.nv||f.sc)&&', '(f.sg||f.nv||f.sc)&&'),
    ('f.rz===1&&(0,u.jsxs)("span",{className:"inline-flex items-center gap-1.5 font-semibold text-red-800",children:[(0,u.jsx)(gm,{className:"h-3.5 w-3.5 text-red-700","aria-hidden":"true"}),'
     '(0,u.jsx)("span",{children:"Rezagada en este corte"})]}),f.rz===1&&f.nv&&',
     'f.sg&&(0,u.jsxs)("span",{className:`inline-flex flex-wrap items-center gap-x-1.5 font-semibold ${f.sg[1]==="r"?"text-red-700":"text-amber-700"}`,children:['
     '(0,u.jsx)(gm,{className:"h-3.5 w-3.5","aria-hidden":"true"}),(0,u.jsx)("span",{children:f.sg[0]}),'
     '(0,u.jsx)("span",{className:"enc-senal-exp",children:f.sg[2]})]}),f.sg&&f.nv&&'),
    ('(f.rz===1?"\\xB7 ":"")', '(f.sg?"\\xB7 ":"")'),
]


def una_vez(texto: str, viejo: str, nuevo: str) -> str:
    assert texto.count(viejo) == 1, f"No se encontró exactamente una vez: {viejo[:90]}…"
    return texto.replace(viejo, nuevo)


def main() -> None:
    html = PLANTILLA.read_text(encoding="utf-8")
    if MARCA in html:
        print("La plantilla ya tiene la señal prioritaria; no se cambia nada.")
        return
    for viejo, nuevo in CAMBIOS:
        html = una_vez(html, viejo, nuevo)
    html = una_vez(html, "</style>", CSS + "</style>")
    PLANTILLA.write_text(html, encoding="utf-8", newline="\n")
    print(f"Señal prioritaria agregada en {PLANTILLA}")


if __name__ == "__main__":
    main()

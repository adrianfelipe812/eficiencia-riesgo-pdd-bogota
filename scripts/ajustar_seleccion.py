"""Abrir una meta sola y columnas de actividades sin repetir datos, en tablero/plantilla_foco.html.

1. Abrir una meta desde otra sección (punto de la dispersión del Inicio, código de meta en Actividades,
   accesos directos) lleva a «Metas» con esa meta sola: se fija el filtro «Meta» y se quitan los filtros
   de la bandeja que podrían ocultarla (tramo de avance, señal, relato, barrera y búsqueda). Antes la meta
   quedaba resaltada entre todas las demás. Para volver a ver todas: «Limpiar filtros» o quitar «Meta».
   Hacer clic en una fila dentro de la propia bandeja sigue solo seleccionándola.

2. Actividades: «Programado», «Entregado», «% entregado» y «Estado» eran cuatro columnas para un solo
   hecho (cuánto se entregó de lo programado; «Estado» solo repetía si el % era cero). Quedan en una
   columna «Entrega física»: el % entregado (rojo si no hay entrega, verde azulado si la hay, gris si no
   tiene programación) y debajo «entregado de programado». Comprometido y girado muestran debajo su
   proporción frente a lo programado de la actividad. La tabla pasa de 9 a 6 columnas.

Va después de ajustar_actividades.py y antes de ajustar_movil.py. Si la plantilla ya tiene el ajuste, no hace nada.

    python scripts/ajustar_seleccion.py
"""
from pathlib import Path

PLANTILLA = Path(__file__).resolve().parents[1] / "tablero" / "plantilla_foco.html"
MARCA = "/* meta-sola-y-columnas-actividades */"
CSS = MARCA + """
.enc-ent{display:flex;flex-direction:column;align-items:flex-end;gap:2px}
.enc-ent b{font-size:12.5px;font-weight:700}
.enc-ent small,.enc-fin small{font-size:10.5px;color:#64748b;font-weight:400}
.enc-fin{display:flex;flex-direction:column;align-items:flex-end;gap:2px}
html.enc-oscuro .enc-ent small,html.enc-oscuro .enc-fin small{color:#a29e96}
@media (max-width:1023px){.enc-ent,.enc-fin{align-items:flex-start}}
"""

SOLA = 'C(w=>({...w,view:"metas",selected:r,metaId:r,ind:"",rango:null,senal:"",estado:"",barrera:"",search:"",page:0}))'
TD = 'font-mono-tabular px-3 py-3.5 text-right align-top text-slate-700 whitespace-nowrap'

CAMBIOS = [
    # 1. Abrir una meta desde otra sección: solo esa meta en la bandeja.
    ('C(w=>({...w,view:"metas",selected:r,page:g>=0?Math.floor(g/25):0}))', SOLA),
    ('C(w=>({...w,view:"metas",selected:r,page:g>=0?Math.floor(g/25):w.page}))', SOLA),
    # 2. Encabezados: de 7 columnas de cifras a 4.
    ('(0,u.jsx)("th",{className:"px-3 py-3 text-right",children:"Programado"}),(0,u.jsx)("th",{className:"px-3 py-3 text-right",children:"Entregado"}),'
     '(0,u.jsx)("th",{className:"px-3 py-3 text-right",children:"% entregado"}),(0,u.jsx)("th",{className:"px-3 py-3 text-right",children:"Recursos"}),'
     '(0,u.jsx)("th",{className:"px-3 py-3 text-right",children:"Comprometido"}),(0,u.jsx)("th",{className:"px-3 py-3 text-right",children:"Girado"}),'
     '(0,u.jsx)("th",{className:"px-4 py-3 text-right",children:"Estado"})',
     '(0,u.jsx)("th",{className:"px-3 py-3 text-right",title:"Magnitud entregada frente a la programada del a\\xF1o",children:"Entrega f\\xEDsica"}),'
     '(0,u.jsx)("th",{className:"px-3 py-3 text-right",children:"Recursos programados"}),'
     '(0,u.jsx)("th",{className:"px-3 py-3 text-right",children:"Comprometido"}),(0,u.jsx)("th",{className:"px-4 py-3 text-right",children:"Girado"})'),
    # Celdas.
    (f'(0,u.jsx)("td",{{className:"{TD}",children:jn(B[5])}}),(0,u.jsx)("td",{{className:"{TD}",children:jn(B[6])}}),'
     '(0,u.jsx)("td",{className:"font-mono-tabular px-3 py-3.5 text-right align-top font-semibold text-slate-900 whitespace-nowrap",children:Ne(B[7])}),'
     f'(0,u.jsx)("td",{{className:"{TD}",children:Uf(B[8])}}),(0,u.jsx)("td",{{className:"{TD}",children:Uf(B[9])}}),'
     f'(0,u.jsx)("td",{{className:"{TD}",children:Uf(B[10])}}),'
     '(0,u.jsx)("td",{className:"px-4 py-3.5 text-right align-top whitespace-nowrap",children:ht?(0,u.jsx)("span",{className:"font-semibold text-red-700",children:"Sin entrega"}):'
     'B[5]>0?(0,u.jsx)("span",{className:"font-medium text-teal-700",children:"Con entrega"}):(0,u.jsx)("span",{className:"text-slate-400",children:"Sin progr."})})',
     f'(0,u.jsx)("td",{{className:"{TD}",title:ht?"Sin entrega":B[5]>0?"Con entrega":"Sin programaci\\xF3n en el a\\xF1o",children:(0,u.jsxs)("div",{{className:"enc-ent",children:['
     '(0,u.jsx)("b",{className:ht?"text-red-700":B[5]>0?"text-teal-700":"text-slate-400",children:B[5]>0?Ne(B[7]):"Sin progr."}),'
     'B[5]>0&&(0,u.jsx)("small",{children:`${jn(B[6])} de ${jn(B[5])}`})]})}),'
     f'(0,u.jsx)("td",{{className:"{TD}",children:Uf(B[8])}}),'
     f'(0,u.jsx)("td",{{className:"{TD}",children:(0,u.jsxs)("div",{{className:"enc-fin",children:[Uf(B[9]),B[8]>0&&(0,u.jsx)("small",{{children:`${{ce(100*(B[9]||0)/B[8])}} % de lo programado`}})]}})}}),'
     f'(0,u.jsx)("td",{{className:"{TD.replace("px-3", "px-4")}",children:(0,u.jsxs)("div",{{className:"enc-fin",children:[Uf(B[10]),B[8]>0&&(0,u.jsx)("small",{{children:`${{ce(100*(B[10]||0)/B[8])}} % de lo programado`}})]}})}})'),
    ('{colSpan:9,className:"px-6 py-12 text-center text-xs text-slate-500"', '{colSpan:6,className:"px-6 py-12 text-center text-xs text-slate-500"'),
]


def una_vez(texto: str, viejo: str, nuevo: str) -> str:
    assert texto.count(viejo) == 1, f"No se encontró exactamente una vez: {viejo[:90]}…"
    return texto.replace(viejo, nuevo)


def main() -> None:
    html = PLANTILLA.read_text(encoding="utf-8")
    if MARCA in html:
        print("La plantilla ya tiene la meta sola y las columnas de actividades; no se cambia nada.")
        return
    for viejo, nuevo in CAMBIOS:
        html = una_vez(html, viejo, nuevo)
    html = una_vez(html, "</style>", CSS + "</style>")
    PLANTILLA.write_text(html, encoding="utf-8", newline="\n")
    print(f"Meta sola y columnas de actividades ajustadas en {PLANTILLA}")


if __name__ == "__main__":
    main()

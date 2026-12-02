"""Ajustes de diseño de la «variante 2», aprobada por el equipo como versión principal (2 de diciembre de 2026).

Se probó primero como tablero/index2.html, al lado del tablero anterior; ya forma parte de la construcción
normal (último ajuste de construir_plantilla.py).

Cambios frente a la versión actual:
  1. «Presupuesto» pasa a «Recursos» en los textos que ve el usuario.
  2. Título de cada vista en gris pizarra (no negro) y seminegrita; botón «%/$» más grande.
  3. «Limpiar filtros» también quita la meta seleccionada (resaltada) en las gráficas y la bandeja.
  4. Tarjetas del Inicio más compactas y con etiqueta y subtexto un punto más grandes.
  5. Dispersión «avance físico frente a dinero comprometido»: el eje Y (avance) llega al máximo de las metas
     visibles más un 10 %, redondeado a múltiplos de 20 para que sus cuatro divisiones sean enteras, en vez de quedar fijo en 100 % (tope 160 %: un valor atípico,
     como el 804,8 % de septiembre de 2024, se dibuja en el borde y su cifra real sale al pasar el cursor).
  6. Detalle de la meta: las seis tarjetas con semáforo abren las actividades de la meta, y debajo de la
     leyenda una barra muestra qué parte de sus actividades está al día, algo atrasada, atrasada o sin
     programación (% entregado frente a lo esperado al corte, con el mismo semáforo de las tarjetas).
Va al final, después de ajustar_movil.py. Si la plantilla ya tiene el ajuste, no hace nada.

    python scripts/ajustar_v2.py
"""
import re
from pathlib import Path

PLANTILLA = Path(__file__).resolve().parents[1] / "tablero" / "plantilla_foco.html"
MARCA = "/* variante-2 */"

CSS = MARCA + """
.enc-h1{color:#334155}
html.enc-oscuro .enc-h1{color:#e4e1da!important}
.enc-num-btn{width:2.75rem!important;height:2.75rem!important;font-size:18px!important}
.kpi{padding:.7rem .5rem!important;min-height:100px}
.kpi-l{font-size:13px}
.kpi-s{font-size:12px}
.enc-met-clic{cursor:pointer;transition:background-color .15s}
.enc-met-clic:hover{background:rgba(248,250,252,.9)}
.enc-met-clic:focus-visible{outline:2px solid #fca5a5;outline-offset:-2px}
html.enc-oscuro .enc-met-clic:hover{background:#30302e}
.enc-dist{margin-top:.75rem}
.enc-dist-t{display:flex;justify-content:space-between;gap:.5rem;font-size:11px;color:#64748b;margin-bottom:.35rem}
.enc-dist-t b{font-weight:600;color:#334155}
.enc-dist-bar{display:flex;height:18px;border-radius:5px;overflow:hidden;background:#f1f5f9}
.enc-dist-bar i{display:flex;align-items:center;justify-content:center;min-width:2px;background:currentColor}
.enc-dist-bar i span{font-size:10px;font-style:normal;font-weight:700;color:#fff}
.enc-dist-ley{display:flex;flex-wrap:wrap;gap:.25rem .9rem;margin-top:.4rem;font-size:11px;color:#64748b}
.enc-dist-ley span{display:inline-flex;align-items:center;gap:.3rem}
.enc-dist-ley i{width:8px;height:8px;border-radius:2px;background:currentColor}
.enc-dist-ley b{font-weight:600;color:#334155}
html.enc-oscuro .enc-dist-t b,html.enc-oscuro .enc-dist-ley b{color:#e4e1da}
html.enc-oscuro .enc-dist-bar{background:#30302e}
"""

UTILIDADES = (
    # Eje Y de la dispersión: máximo visible + 10 %, redondeado a múltiplos de 20 (cuartos enteros), entre 20 y 160.
    'function encMaxY(v){let m=Math.max(0,...v.filter(x=>x!=null));return Math.min(160,Math.max(20,Math.ceil((m*1.1-1e-9)/20)*20))}'
    # Barra de actividades de la meta por estado (semáforo del % entregado frente a lo esperado al corte).
    'function encDistAct({f,cut:c}){let d=window.__encDat,a=(d?.actividades[c]||[]).filter(w=>w[0]===f.i);if(!a.length)return null;'
    'let e=Number(c.slice(5,7))/12*100,n={v:0,a:0,r:0,n:0};for(let w of a)n[w[5]>0?encSem(w[7],e):"n"]++;'
    'let L=[["v","al d\\xEDa"],["a","algo atrasadas"],["r","atrasadas"],["n","sin programaci\\xF3n"]],p=k=>100*n[k]/a.length;'
    'return(0,u.jsxs)("div",{className:"enc-dist",children:[(0,u.jsxs)("div",{className:"enc-dist-t",children:['
    '(0,u.jsx)("span",{children:"Actividades de la meta por estado (entregado frente a lo esperado al corte)"}),(0,u.jsx)("b",{children:`${a.length} actividades`})]}),'
    '(0,u.jsx)("div",{className:"enc-dist-bar",role:"img","aria-label":L.map(([k,t])=>`${n[k]} ${t}`).join(", "),'
    'children:L.filter(([k])=>n[k]).map(([k,t])=>(0,u.jsx)("i",{className:`enc-sem-${k}`,style:{width:`${p(k)}%`},title:`${n[k]} ${t} (${ce(p(k))} %)`,'
    'children:p(k)>=9&&(0,u.jsx)("span",{children:`${Math.round(p(k))} %`})},k))}),'
    '(0,u.jsx)("div",{className:"enc-dist-ley",children:L.map(([k,t])=>(0,u.jsxs)("span",{className:`enc-sem-${k}`,children:[(0,u.jsx)("i",{}),'
    '(0,u.jsx)("b",{children:`${ce(p(k))} %`}),` ${t} (${n[k]})`]},k))})]})}'
)
ANCLA = "function tx({filters:f,"

ABRIR_ACT = 'window.__encNav?.({view:"actividades",activityMetaId:f.i,selected:f.i})'

CAMBIOS = [
    # 1. «Presupuesto» → «Recursos».
    ("Programado: presupuesto de la vigencia;", "Programado: recursos de la vigencia;"),
    ("`Presupuesto de la vigencia \\xB7 ${encU.n}`", "`Recursos de la vigencia \\xB7 ${encU.n}`"),
    ('"Suma del presupuesto de la vigencia de las actividades del alcance."', '"Suma de los recursos de la vigencia de las actividades del alcance."'),
    ('"Presupuesto del a\\u00f1o / recursos con contrato', '"Recursos del a\\u00f1o / recursos con contrato'),
    # 2. Título y botón.
    ('className:"font-display mt-1 text-2xl font-bold tracking-tight text-slate-900 text-balance sm:text-[28px]",children:encT',
     'className:"enc-h1 font-display mt-1 text-2xl font-semibold tracking-tight text-balance sm:text-[28px]",children:encT'),
    # 3. «Limpiar filtros» también quita la meta seleccionada.
    ('rango:null,activityMetaId:null,page:0}))', 'rango:null,activityMetaId:null,selected:null,page:0}))'),
    # 5. Eje Y dinámico en la dispersión.
    (',et=Y=>k-G*Math.min(100,Math.max(0,Y))/100,', ',encYM=encMaxY(U.map(Y=>Y.av)),et=Y=>k-G*Math.min(encYM,Math.max(0,Y))/encYM,'),
    ('(0,u.jsx)("line",{x1:B(0),y1:et(0),x2:B(100),y2:et(100),', '(0,u.jsx)("line",{x1:B(0),y1:et(0),x2:B(Math.min(100,encYM)),y2:et(Math.min(100,encYM)),'),
    # 6. Tarjetas del detalle que abren las actividades y barra de estados.
    ('it.map(x=>(0,u.jsxs)("div",{className:`enc-met-c enc-sem-${x.s}`,children:[',
     'it.map(x=>(0,u.jsxs)("div",{className:`enc-met-c enc-sem-${x.s} enc-met-clic`,role:"button",tabIndex:0,title:"Ver las actividades de esta meta",'
     f'onClick:()=>{ABRIR_ACT},onKeyDown:e=>{{(e.key==="Enter"||e.key===" ")&&(e.preventDefault(),{ABRIR_ACT})}},children:['),
    ('children:"atrasada (< 60 %)"})]})]})]})}function sx(', 'children:"atrasada (< 60 %)"})]})]}),(0,u.jsx)(encDistAct,{f,cut:c})]})}function sx('),
]

# Marcas del eje Y: cinco divisiones del nuevo máximo (las del eje X siguen en 0-100).
EJE_VIEJO = re.compile(
    r'\[0,25,50,75,100\]\.map\(Y=>\(0,u\.jsxs\)\("g",\{children:\[\(0,u\.jsx\)\("line",\{x1:D,x2:I,y1:et\(Y\),y2:et\(Y\),stroke:Pu,strokeWidth:1\}\),'
    r'\(0,u\.jsx\)\("text",\{x:40,y:et\(Y\)\+3,fontSize:"10",fill:Yt,textAnchor:"end",className:"tabular-nums",children:Y\}\),')
EJE_NUEVO = ('[0,25,50,75,100].map((Y,encI)=>{let encV=encYM*encI/4;return(0,u.jsxs)("g",{children:[(0,u.jsx)("line",{x1:D,x2:I,y1:et(encV),y2:et(encV),stroke:Pu,strokeWidth:1}),'
             '(0,u.jsx)("text",{x:40,y:et(encV)+3,fontSize:"10",fill:Yt,textAnchor:"end",className:"tabular-nums",children:ce(encV)}),')


def una_vez(texto: str, viejo: str, nuevo: str) -> str:
    assert texto.count(viejo) == 1, f"No se encontró exactamente una vez: {viejo[:90]}…"
    return texto.replace(viejo, nuevo)


def main() -> None:
    html = PLANTILLA.read_text(encoding="utf-8")
    if MARCA in html:
        print("La plantilla ya tiene los ajustes de la variante 2; no se cambia nada.")
        return
    for viejo, nuevo in CAMBIOS:
        html = una_vez(html, viejo, nuevo)
    # El eje: se cambia la apertura del map y su cierre «},Y))» pasa a «},Y)})» por el bloque con return.
    m = EJE_VIEJO.search(html)
    assert m and len(EJE_VIEJO.findall(html)) == 1, "No se encontró el eje de la dispersión"
    cierre = html.index('},Y)),', m.end())
    html = html[:m.start()] + EJE_NUEVO + html[m.end():cierre] + '},Y)}),' + html[cierre + len('},Y)),'):]
    html = una_vez(html, ANCLA, UTILIDADES + ANCLA)
    html = una_vez(html, "</style>", CSS + "</style>")
    PLANTILLA.write_text(html, encoding="utf-8", newline="\n")
    print(f"Ajustes de la variante 2 aplicados en {PLANTILLA}")


if __name__ == "__main__":
    main()

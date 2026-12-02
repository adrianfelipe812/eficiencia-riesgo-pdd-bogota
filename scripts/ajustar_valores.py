"""Botón para ver montos y cantidades en lugar de porcentajes, en tablero/plantilla_foco.html.

Junto al botón de modo oscuro aparece un botón «%». Al activarlo (pasa a «$»), el tablero muestra los
valores en lugar de los porcentajes:
  - Tarjetas del Panorama: recursos programados, girados y comprometidos del alcance, con una sola
    aclaración discreta de la unidad (billones, miles de millones o millones de pesos) encima de ellas.
  - Bandeja y detalle de la meta: comprometido y girado en millones de pesos (la unidad va en el subtítulo).
  - Gráficas de evolución (del alcance y de la meta): pasan a pesos (ver ajustar_graficas_dinero.py).
  - Dispersión: el detalle de cada meta muestra lo comprometido y lo programado en pesos.
  - Gráfica de actividades: cantidad entregada en cada año en lugar del porcentaje.
El avance físico de las metas sigue en porcentaje: la fuente actual (Avance del Plan) no trae sus unidades.
Las tarjetas ajustan el tamaño del número al ancho disponible para que nunca se salga.

Va después de ajustar_tema.py (usa su botón como ancla). Si la plantilla ya tiene el ajuste, no hace nada.

    python scripts/ajustar_valores.py
"""
from pathlib import Path

PLANTILLA = Path(__file__).resolve().parents[1] / "tablero" / "plantilla_foco.html"
MARCA = "/* valores-o-porcentajes */"

CSS = MARCA + """
.enc-num-btn{display:inline-flex;align-items:center;justify-content:center;width:2.5rem;height:2.5rem;flex-shrink:0;border:1px solid #e2e8f0;border-radius:.5rem;background:#fff;color:#475569;font-size:15px;font-weight:700;cursor:pointer;transition:background-color .15s,border-color .15s,color .15s}
.enc-num-btn:hover{border-color:#cbd5e1;background:#f8fafc;color:#0f172a}
.enc-num-btn.activo{border-color:#fca5a5;background:rgba(254,242,242,.7);color:#7f1d1d}
html.enc-oscuro .enc-num-btn{background:#262624;border-color:#3a3936;color:#d3cfc7}
html.enc-oscuro .enc-num-btn.activo{background:#3a2120;border-color:#8f3330;color:#f8a5a5}
@media (max-width:767px){.enc-filtros{grid-template-columns:auto auto minmax(0,1fr) auto!important}}
.enc-unidad{margin:0;line-height:1.3;text-align:right;font-size:11px;color:#94a3b8}
html.enc-oscuro .enc-unidad{color:#8a867e}
/* Tarjetas: el número se ajusta al ancho de la tarjeta y nunca se sale. */
.kpi{container-type:inline-size;min-width:0;overflow:hidden}
.kpi-v{max-width:100%}
.kpi-n{font-size:clamp(16px,14cqi,28px)!important;white-space:nowrap}
.kpi-l,.kpi-s{overflow-wrap:anywhere}
"""

UTILIDADES = (
    # Montos (los datos vienen en millones de pesos): unidad según el tamaño y número sin repetir la unidad.
    'function encUnidad(m){m=Math.abs(m||0);return m>=1e6?{d:1e6,n:"billones de pesos"}:m>=1e3?{d:1e3,n:"miles de millones de pesos"}:{d:1,n:"millones de pesos"}}'
    'function encFmt(v,u){return v==null||Number.isNaN(v)?"\\u2014":"$"+(v/u.d).toLocaleString("es-CO",{maximumFractionDigits:u.d===1?0:1})}'
    'var encUM={d:1,n:"millones de pesos"};'
    'function encMil(v){if(v==null||Number.isNaN(v))return"\\u2014";let a=Math.abs(v),f=x=>x.toLocaleString("es-CO",{maximumFractionDigits:1});'
    'return a>=1e6?`$${f(v/1e6)} billones`:a>=1e3?`$${f(v/1e3)} mil millones`:`$${f(v)} millones`}'
    'function encSuma(U,k){return U.reduce((s,m)=>s+(m[k]||0),0)}'
    'function encPctPond(U,k){let p=encSuma(U,"rp");return p>0?100*encSuma(U,k)/p:null}'
    # Totales de dinero del alcance (sector, entidad o meta) en cada corte, para las gráficas.
    'function encTotales(f,b){let r={};for(let c of f.cortes){let m=f.metas[c]||[];if(b.metaId)m=m.filter(x=>x.i===b.metaId);'
    'else if(b.sector||b.entity){let s=new Set((f.actividades[c]||[]).filter(w=>(!b.sector||w[1]===b.sector)&&(!b.entity||w[2]===b.entity)).map(w=>w[0]));m=m.filter(x=>s.has(x.i))}'
    'if(b.ind){let s=new Set((f.indicadores?.[c]||[]).filter(x=>x[0]===b.ind).map(x=>x[2]));m=m.filter(x=>s.has(x.i))}'
    'if(b.act){let s=new Set((f.actividades[c]||[]).filter(w=>w[3]===b.act).map(w=>w[0]));m=m.filter(x=>s.has(x.i))}'
    'r[c]={rp:encSuma(m,"rp"),rc:encSuma(m,"rc"),rg:encSuma(m,"rg")}}return r}'
    'function encBotonNum({on,set}){return(0,u.jsx)("button",{type:"button",className:`enc-num-btn${on?" activo":""}`,"aria-pressed":on,'
    'title:on?"Ver porcentajes":"Ver montos y cantidades","aria-label":on?"Ver porcentajes":"Ver montos y cantidades",onClick:set,children:on?"$":"%"})}'
)
ANCLA = "function tx({filters:f,"


def nav(clave: str) -> str:
    """Al hacer clic en la tarjeta se abre la bandeja de metas ordenada por ese dato, de menor a mayor."""
    return f'onClick:()=>window.__encNav?.({{view:"metas",sort:"{clave}",asc:!0,page:0}})'


CAMBIOS = [
    # Modo y totales visibles para todos los componentes (se fijan en cada render del tablero).
    ('let he=dx[b.view];', 'let he=dx[b.view];window.__encNum=!!b.num;window.__encDat=f;window.__encTot=encTotales(f,b);'),
    # Tarjetas del Panorama.
    ('encSinFin=encPc==null&&encPg==null;', 'encSinFin=encPc==null&&encPg==null,encTP=encSuma(U,"rp"),encU=encUnidad(encTP);'),
    ('(0,u.jsx)(encKpi,{label:"Porcentaje programado",value:encPct(encAv),sub:"Promedio de avance f\\xEDsico del a\\xF1o",icon:Rv,tone:"teal"})',
     # El promedio simple de avances que había aquí no está en ningún Excel (el oficial es la tarjeta
     # «Avance de vigencia», de ajustar_niveles.py): la tarjeta pasa a ser la base en pesos de las dos siguientes.
     '(0,u.jsx)(encKpi,{label:"Recursos programados",value:encSinFin?"\\u2014":encFmt(encTP,encU),'
     'sub:encSinFin?"Corte sin datos financieros":`Presupuesto de la vigencia \\xB7 ${encU.n}`,icon:Rv,tone:"teal",' + nav("rp") + '})'),
    ('(0,u.jsx)(encKpi,{label:"Porcentaje de recursos girados",value:encPct(encPg),sub:encSinFin?"Corte sin datos financieros":"Promedio girado / programado",icon:encBk,tone:"indigo"})',
     '(0,u.jsx)(encKpi,{label:window.__encNum?"Recursos girados":"Porcentaje de recursos girados",value:window.__encNum?encFmt(encSuma(U,"rg"),encU):encPct(encPctPond(U,"rg")),'
     'sub:encSinFin?"Corte sin datos financieros":window.__encNum?`${encPct(encPctPond(U,"rg"))} de lo programado`:"Total girado \\xF7 total programado",icon:encBk,tone:"indigo",' + nav("pg") + '})'),
    ('(0,u.jsx)(encKpi,{label:"Porcentaje comprometido",value:encPct(encPc),sub:encSinFin?"Corte sin datos financieros":"Promedio comprometido / programado",icon:encFc,tone:"sky"})',
     '(0,u.jsx)(encKpi,{label:window.__encNum?"Recursos comprometidos":"Porcentaje comprometido",value:window.__encNum?encFmt(encSuma(U,"rc"),encU):encPct(encPctPond(U,"rc")),'
     'sub:encSinFin?"Corte sin datos financieros":window.__encNum?`${encPct(encPctPond(U,"rc"))} de lo programado`:"Total comprometido \\xF7 total programado",icon:encFc,tone:"sky",' + nav("pc") + '})'),
    # Una sola aclaración discreta de la unidad, encima de las tarjetas.
    ('(0,u.jsxs)("div",{className:"kpi-grid",children:[',
     'window.__encNum&&!encSinFin&&(0,u.jsx)("p",{className:"enc-unidad",children:`Montos en ${encU.n} \\xB7 pesos corrientes de ${String(f).slice(0,4)}`}),'
     '(0,u.jsxs)("div",{className:"kpi-grid",children:['),
    # Bandeja de metas: millones de pesos, con la unidad en el subtítulo.
    ('children:Ne(ot.pc)})', 'children:window.__encNum?encFmt(ot.rc,encUM):Ne(ot.pc)})'),
    ('children:Ne(ot.pg)})', 'children:window.__encNum?encFmt(ot.rg,encUM):Ne(ot.pg)})'),
    ('children:X?"Orden personalizado por columna":S?"Ordenadas de mayor a menor alerta de rezago":"Ordenadas de menor a mayor avance f\\xEDsico"',
     'children:(window.__encNum?"Montos en millones de pesos \\xB7 ":"")+(X?"Orden personalizado por columna":S?"Ordenadas de mayor a menor alerta de rezago":"Ordenadas de menor a mayor avance f\\xEDsico")'),
    # Detalle de la meta: millones de pesos, con la unidad en una nota.
    ('{l:"% Comprometido",v:Ne(f.pc),b:f.pc??0,s:encSem(f.pc,eA)}',
     '{l:window.__encNum?"Comprometido":"% Comprometido",v:window.__encNum?encFmt(f.rc,encUM):Ne(f.pc),b:f.pc??0,s:encSem(f.pc,eA)}'),
    ('{l:"% Girado",v:Ne(f.pg),b:f.pg??0,s:encSem(f.pg,eA)}',
     '{l:window.__encNum?"Girado":"% Girado",v:window.__encNum?encFmt(f.rg,encUM):Ne(f.pg),b:f.pg??0,s:encSem(f.pg,eA)}'),
    ('(0,u.jsxs)("div",{className:"enc-met-ley",',
     'window.__encNum&&(0,u.jsx)("div",{className:"enc-met-ley",children:"Montos en millones de pesos corrientes del a\\xF1o."}),(0,u.jsxs)("div",{className:"enc-met-ley",'),
    # Las gráficas de evolución en pesos están en ajustar_graficas_dinero.py.
    # Dispersión: el dinero de cada meta al pasar el cursor.
    ('${ce(Y.pc)} % comprometido`)},Y.i)', '${ce(Y.pc)} % comprometido${window.__encNum?` (${encMil(Y.rc)} de ${encMil(Y.rp)})`:""}`)},Y.i)'),
    # Gráfica de actividades: cantidad entregada.
    ('fut?"por ejecutar":`${ce(y.q)} %`', 'fut?"por ejecutar":window.__encNum?ce(y.e):`${ce(y.q)} %`'),
]


def una_vez(texto: str, viejo: str, nuevo: str) -> str:
    assert texto.count(viejo) == 1, f"No se encontró exactamente una vez: {viejo[:90]}…"
    return texto.replace(viejo, nuevo)


def main() -> None:
    html = PLANTILLA.read_text(encoding="utf-8")
    if MARCA in html:
        print("La plantilla ya tiene el botón de valores; no se cambia nada.")
        return
    for viejo, nuevo in CAMBIOS:
        html = una_vez(html, viejo, nuevo)
    # El botón va junto al de modo oscuro (aparece dos veces: con filtros y en la ficha técnica).
    boton_num = '(0,u.jsx)(encBotonNum,{on:!!f.num,set:()=>A("num",!f.num)},"num")'
    # Ficha técnica: el botón de tema es el único hijo; pasa a ser una lista de dos.
    html = una_vez(html, 'children:(0,u.jsx)(encBotonTema,{})})',
                   f'children:[(0,u.jsx)(encBotonTema,{{}},"tema"),{boton_num}]}})')
    # Vistas con filtros: el botón de tema ya está dentro de una lista.
    html = una_vez(html, '[(0,u.jsx)(encBotonTema,{}),', f'[(0,u.jsx)(encBotonTema,{{}}),{boton_num},')
    html = una_vez(html, ANCLA, UTILIDADES + ANCLA)
    html = una_vez(html, "</style>", CSS + "</style>")
    PLANTILLA.write_text(html, encoding="utf-8", newline="\n")
    print(f"Botón de valores agregado en {PLANTILLA}")


if __name__ == "__main__":
    main()

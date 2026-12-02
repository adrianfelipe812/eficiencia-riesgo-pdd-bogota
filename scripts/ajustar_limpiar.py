"""«Limpiar filtros» visible debajo del botón «Filtros», en tablero/plantilla_foco.html.

Cuando hay al menos un filtro activo (sector, entidad, meta, indicador, actividad, tramo de avance, señal,
relato, barrera o búsqueda), aparece debajo del botón «Filtros», alineado a su derecha, un botón discreto
«Limpiar filtros (n)» que los quita todos sin abrir el panel. No cambia el corte ni el modo de montos.
Ocupa su propia fila, así que no desalinea la fecha de corte ni los botones. El botón del panel se conserva.

Dentro del panel, arriba de los selectores, «Activos:» lista cada filtro con su nombre y una «×» para quitar
solo ese (incluidos los que se activan desde las gráficas: tramo de avance, señal, relato y barrera).

Va después de ajustar_filtros.py. Si la plantilla ya tiene el ajuste, no hace nada.

    python scripts/ajustar_limpiar.py
"""
from pathlib import Path

PLANTILLA = Path(__file__).resolve().parents[1] / "tablero" / "plantilla_foco.html"
MARCA = "/* limpiar-filtros-visible */"
CSS = MARCA + """
.enc-filtros:has(>.enc-corte){display:grid;grid-template-columns:repeat(4,auto);align-items:end;column-gap:.625rem;row-gap:.25rem}
.enc-limpiar{grid-column:1/-1;justify-self:end}
.enc-limpiar button{display:inline-flex;align-items:center;gap:.35rem;padding:.2rem .55rem;border:0;border-radius:999px;background:transparent;color:#991b1b;font:inherit;font-size:11.5px;font-weight:600;cursor:pointer;transition:background-color .15s,color .15s}
.enc-limpiar button:hover{background:rgba(254,226,226,.75);color:#7f1d1d}
.enc-limpiar button:focus-visible{outline:2px solid #fca5a5;outline-offset:1px}
.enc-limpiar svg{width:13px;height:13px}
.enc-limpiar small{font-size:10.5px;font-weight:500;color:#b4534f}
html.enc-oscuro .enc-limpiar button{color:#f8a5a5}
html.enc-oscuro .enc-limpiar button:hover{background:#3a2120;color:#fecaca}
html.enc-oscuro .enc-limpiar small{color:#d98a86}
.enc-chips{display:flex;flex-wrap:wrap;align-items:center;gap:.35rem;margin:0 0 .75rem;padding-bottom:.75rem;border-bottom:1px solid #f1f5f9}
.enc-chips-t{font-size:11px;font-weight:600;color:#64748b;margin-right:.15rem}
.enc-chip{display:inline-flex;align-items:center;gap:.3rem;max-width:100%;padding:.2rem .3rem .2rem .55rem;border:1px solid #fecaca;border-radius:999px;background:rgba(254,242,242,.7);color:#7f1d1d;font:inherit;font-size:11px;cursor:pointer}
.enc-chip b{font-weight:600}
.enc-chip span{max-width:13rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.enc-chip i{display:inline-flex;align-items:center;justify-content:center;width:16px;height:16px;border-radius:999px;font-style:normal;font-size:13px;line-height:1}
.enc-chip:hover{border-color:#fca5a5}.enc-chip:hover i{background:#fecaca}
.enc-chip:focus-visible{outline:2px solid #fca5a5;outline-offset:1px}
html.enc-oscuro .enc-chips{border-color:#3a3936}
html.enc-oscuro .enc-chip{background:#3a2120;border-color:#8f3330;color:#f8a5a5}
html.enc-oscuro .enc-chip:hover i{background:#5a2a28}
"""

# Filtros activos dentro del panel, cada uno con su «×». Las etiquetas salen de las mismas opciones de los
# selectores (código · nombre); los filtros que llegan desde las gráficas (tramo, señal, relato, barrera) y la
# búsqueda también aparecen. Quitar uno usa el mismo cambio de filtro que el selector (A = onChangeFilter).
CHIPS = (
    '(()=>{let L=(o,v)=>(o||[]).find(x=>x.value===v)?.label||v,ch=[["plan","Plan",L(encNV.plan,f.plan)],["obj","Objetivo",L(encNV.obj,f.obj)],'
    '["prog","Programa",L(encNV.prog,f.prog)],["metaId","Meta",L(q,f.metaId)],["ind","Indicador",L(encIO,f.ind)],["sector","Sector",f.sector],'
    '["entity","Entidad",f.entity],["act","Actividad",f.act],["rango","Tramo",f.rango&&encTxtRango(f.rango)],["senal","Se\\xF1al",Sn[f.senal]||f.senal],'
    '["estado","Relato",f.estado==="problema"?"Narra un problema":f.estado],["barrera","Barrera",f.barrera==="alguna"?"Alguna barrera":X?.[f.barrera]?.n||f.barrera],'
    '["search","B\\xFAsqueda",(f.search||"").trim()]].filter(x=>f[x[0]]&&x[2]);'
    'return ch.length?(0,u.jsxs)("div",{className:"enc-chips",children:[(0,u.jsx)("span",{className:"enc-chips-t",children:"Activos:"}),'
    '...ch.map(([c,t,v])=>(0,u.jsxs)("button",{type:"button",className:"enc-chip",title:`Quitar ${t.toLowerCase()}: ${v}`,"aria-label":`Quitar filtro ${t.toLowerCase()}: ${v}`,'
    'onClick:()=>A(c,c==="rango"?null:""),children:[(0,u.jsx)("b",{children:t}),(0,u.jsx)("span",{children:v}),(0,u.jsx)("i",{"aria-hidden":"true",children:"\\xD7"})]},c))]}):null})(),'
)

CAMBIOS = [
    ('children:"Listo"})]})]})]})]})})}var ex=',
     'children:"Listo"})]})]}),T>0&&(0,u.jsx)("div",{className:"enc-limpiar",children:(0,u.jsxs)("button",{type:"button",onClick:()=>{y(),k(!1)},'
     '"aria-label":`Limpiar ${T} ${T===1?"filtro":"filtros"}`,children:[(0,u.jsx)(Xv,{"aria-hidden":"true"}),"Limpiar filtros",'
     '(0,u.jsx)("small",{children:`(${T})`})]})})]})]})})}var ex='),
    # Arriba del panel de filtros, cada filtro activo con una «×» para quitar solo ese.
    ('className:"enc-panel",children:[', 'className:"enc-panel",children:[' + CHIPS),
]


def una_vez(texto: str, viejo: str, nuevo: str) -> str:
    assert texto.count(viejo) == 1, f"No se encontró exactamente una vez: {viejo[:90]}…"
    return texto.replace(viejo, nuevo)


def main() -> None:
    html = PLANTILLA.read_text(encoding="utf-8")
    if MARCA in html:
        print("La plantilla ya tiene «Limpiar filtros» visible; no se cambia nada.")
        return
    for viejo, nuevo in CAMBIOS:
        html = una_vez(html, viejo, nuevo)
    html = una_vez(html, "</style>", CSS + "</style>")
    PLANTILLA.write_text(html, encoding="utf-8", newline="\n")
    print(f"«Limpiar filtros» visible agregado en {PLANTILLA}")


if __name__ == "__main__":
    main()

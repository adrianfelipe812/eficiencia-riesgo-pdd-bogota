"""Gráficas y tarjetas navegables en tablero/plantilla_foco.html (diseño compilado).

Al hacer clic en una parte de una gráfica, el tablero lleva a la sección donde se ve el detalle:
  - Histograma de avance físico (Panorama): cada barra abre «Metas para focalizar» con solo las metas de
    ese tramo de avance (por ejemplo, entre 20 y 30 %), ordenadas de menor a mayor avance. El tramo queda
    como filtro: aparece junto al título de la bandeja con una «×» para quitarlo, cuenta en el botón
    «Filtros» y «Limpiar filtros» lo quita.
  - Evolución del alcance (Panorama): cada punto abre la bandeja de metas en ese corte.
  - Evolución de la meta (detalle): cada punto cambia al corte de ese punto sin salir de la meta.
  - Dispersión (Panorama): cada punto ya abría el detalle de la meta.
  - Tarjetas de dinero (Panorama): abren la bandeja ordenada por ese dato (ver ajustar_valores.py).

Va después de ajustar_valores.py. Si la plantilla ya tiene el ajuste, no hace nada.

    python scripts/ajustar_navegacion.py
"""
from pathlib import Path

PLANTILLA = Path(__file__).resolve().parents[1] / "tablero" / "plantilla_foco.html"
MARCA = "/* graficas-navegables */"

CSS = MARCA + """
.enc-rango{display:inline-flex;align-items:center;gap:.25rem;margin-left:.5rem;padding:.05rem .45rem;border:1px solid #fecaca;border-radius:999px;background:rgba(254,242,242,.7);color:#7f1d1d;font-size:11px;font-weight:600;cursor:pointer;vertical-align:middle}
.enc-rango:hover{border-color:#fca5a5}
html.enc-oscuro .enc-rango{background:#3a2120;border-color:#8f3330;color:#f8a5a5}
.enc-clic{cursor:pointer}
"""

UTILIDADES = (
    'function encTxtRango(r){return r?(r[1]==null?`avance de ${r[0]} % o m\\xE1s`:`avance entre ${r[0]} y ${r[1]} %`):""}'
    'function encChipRango(){let r=window.__encRango;return r?(0,u.jsxs)("button",{type:"button",className:"enc-rango",title:"Quitar este filtro",'
    'onClick:()=>window.__encNav?.({rango:null,page:0}),children:[encTxtRango(r),(0,u.jsx)("span",{"aria-hidden":"true",children:"\\xD7"})]}):null}'
)
ANCLA = "function tx({filters:f,"


def ir(destino: str) -> str:
    return f'onClick:()=>window.__encNav?.({destino})'


CAMBIOS = [
    # Navegación disponible para las gráficas: cambia el corte (si se pide) y luego la vista y el orden.
    ('let he=dx[b.view];',
     'let he=dx[b.view];window.__encRango=b.rango||null;window.__encNav=p=>{let{cut:c,keepSel:ks,...o}=p,s=b.selected;'
     'c&&c!==b.cut&&ut("cut",c);C(g=>({...g,...o,...(ks?{selected:s}:{})}));window.scrollTo?.({top:0,behavior:"smooth"})};'),
    # Filtro por tramo de avance físico.
    ('act:"",search:"",estado:"",barrera:"",senal:"",page:0,selected:null', 'act:"",search:"",estado:"",barrera:"",senal:"",rango:null,page:0,selected:null'),
    ('ind:"",act:"",search:"",estado:"",barrera:"",senal:"",activityMetaId:null,page:0}))',
     'ind:"",act:"",search:"",estado:"",barrera:"",senal:"",rango:null,activityMetaId:null,page:0}))'),
    ('||b.act&&!(ft.get(g.i)||[]).some(x=>x[3]===b.act))return!1;',
     '||b.act&&!(ft.get(g.i)||[]).some(x=>x[3]===b.act)||b.rango&&!(g.av!=null&&g.av>=b.rango[0]&&(b.rango[1]==null||g.av<b.rango[1])))return!1;'),
    (',b.ind,b.act,it,ft])', ',b.ind,b.act,b.rango,it,ft])'),
    ('T=[f.sector,f.entity,f.metaId,f.ind,f.act]', 'T=[f.sector,f.entity,f.metaId,f.ind,f.act,f.rango]'),
    # El tramo aparece junto al título de la bandeja, con una «×» para quitarlo.
    ('children:"Metas para focalizar"})', 'children:["Metas para focalizar",(0,u.jsx)(encChipRango,{},"rango")]})'),
    # Histograma: cada barra abre la bandeja con las metas de ese tramo.
    ('...O(`Avance ${it}: ${G.n} metas (${G.r} rezagadas)`),className:"cursor-default",children:[',
     '...O(`Avance ${it}: ${G.n} metas (${G.r} rezagadas) \\xB7 clic para verlas`),className:"cursor-pointer",'
     + ir('{view:"metas",rango:[B*10,B<10?B*10+10:null],sort:"av",asc:!0,page:0}') + ',children:['),
    # Evolución del alcance: cada punto abre la bandeja en ese corte.
    ('...q(`Dinero comprometido (mediana): ${ce(T)} % en ${Ma(f[z])}`)',
     '...q(`Dinero comprometido (mediana): ${ce(T)} % en ${Ma(f[z])} \\xB7 clic para ver las metas`),className:"enc-clic",'
     + ir('{cut:f[z],view:"metas",page:0}')),
    ('...q(`Avance f\\xEDsico (mediana): ${ce(T)} % en ${Ma(f[z])}`)',
     '...q(`Avance f\\xEDsico (mediana): ${ce(T)} % en ${Ma(f[z])} \\xB7 clic para ver las metas`),className:"enc-clic",'
     + ir('{cut:f[z],view:"metas",page:0}')),
    # Evolución de la meta: cada punto cambia al corte de ese punto sin salir de la meta.
    ('...q(`Mediana tipo ${R}: ${ce(K)} % en ${Ma(f[yt])}`)',
     '...q(`Mediana tipo ${R}: ${ce(K)} % en ${Ma(f[yt])} \\xB7 clic para ir a ese corte`),className:"enc-clic",'
     + ir('{cut:f[yt],keepSel:!0}')),
    ('...q(`Esta meta: ${ce(K)} % en ${Ma(f[yt])}`)',
     '...q(`Esta meta: ${ce(K)} % en ${Ma(f[yt])} \\xB7 clic para ir a ese corte`),className:"enc-clic",'
     + ir('{cut:f[yt],keepSel:!0}')),
]


def una_vez(texto: str, viejo: str, nuevo: str) -> str:
    assert texto.count(viejo) == 1, f"No se encontró exactamente una vez: {viejo[:90]}…"
    return texto.replace(viejo, nuevo)


def main() -> None:
    html = PLANTILLA.read_text(encoding="utf-8")
    if MARCA in html:
        print("La plantilla ya tiene las gráficas navegables; no se cambia nada.")
        return
    for viejo, nuevo in CAMBIOS:
        html = una_vez(html, viejo, nuevo)
    html = una_vez(html, ANCLA, UTILIDADES + ANCLA)
    html = una_vez(html, "</style>", CSS + "</style>")
    PLANTILLA.write_text(html, encoding="utf-8", newline="\n")
    print(f"Gráficas navegables agregadas en {PLANTILLA}")


if __name__ == "__main__":
    main()

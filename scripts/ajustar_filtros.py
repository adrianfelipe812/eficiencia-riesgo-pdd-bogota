"""Filtros de indicador y de actividad en tablero/plantilla_foco.html (diseño compilado).

El panel «Filtros» suma, después de Sector, Entidad y Meta:
  - Indicador: código y nombre del indicador (gold_indicador_corte). Deja las metas que tienen ese indicador.
  - Actividad: nombre de la actividad (gold_actividad_corte). Deja las metas que tienen esa actividad y, en
    la sección de actividades, solo esas actividades.
Las opciones se acotan con los filtros anteriores (sector, entidad y meta). El contador del botón
«Filtros» los incluye y «Limpiar filtros» los quita. Al cambiar de corte se limpia la actividad.

Va después de ajustar_encabezado.py. Si la plantilla ya tiene el ajuste, no hace nada.

    python scripts/ajustar_filtros.py
"""
from pathlib import Path

PLANTILLA = Path(__file__).resolve().parents[1] / "tablero" / "plantilla_foco.html"
MARCA = "/* filtros-indicador-actividad */"

OPCIONES = (
    'function encOpcInd(f,D,T,b){let s=new Set(T.map(m=>m.i));return(f.indicadores?.[D]||[])'
    '.filter(x=>s.has(x[2])&&(!b.metaId||x[2]===b.metaId)).map(x=>({value:x[0],label:`${x[0]} \\xB7 ${x[1]}`}))'
    '.sort((a,c)=>a.value.localeCompare(c.value,"es",{numeric:!0}))}'
    'function encOpcAct(k,b){let s=new Set;for(let w of k)(!b.sector||w[1]===b.sector)&&(!b.entity||w[2]===b.entity)'
    '&&(!b.metaId||w[0]===b.metaId)&&s.add(w[3]);return[...s].sort((a,c)=>a.localeCompare(c,"es",{numeric:!0})).map(x=>({value:x,label:x}))}'
)

CAMBIOS = [
    # Estado: nuevos filtros.
    ('{cut:"",sector:"",entity:"",metaId:"",search:"",', '{cut:"",sector:"",entity:"",metaId:"",ind:"",act:"",search:"",'),
    ('C(r=>({...r,sector:"",entity:"",metaId:"",search:"",estado:"",barrera:"",senal:"",activityMetaId:null,page:0}))',
     'C(r=>({...r,sector:"",entity:"",metaId:"",ind:"",act:"",search:"",estado:"",barrera:"",senal:"",activityMetaId:null,page:0}))'),
    ('if(r==="cut"){let H=String(g),', 'if(r==="cut"){E.act="";let H=String(g),'),
    # Metas del alcance.
    ('let r=b.search.trim().toLowerCase();return(f.metas[D]||[]).filter(g=>{if((b.sector||b.entity)&&!it(g.i).length||b.metaId&&g.i!==b.metaId)return!1;',
     'let r=b.search.trim().toLowerCase(),encIM=b.ind?new Set((f.indicadores?.[D]||[]).filter(x=>x[0]===b.ind).map(x=>x[2])):null;'
     'return(f.metas[D]||[]).filter(g=>{if((b.sector||b.entity)&&!it(g.i).length||b.metaId&&g.i!==b.metaId||encIM&&!encIM.has(g.i)'
     '||b.act&&!(ft.get(g.i)||[]).some(x=>x[3]===b.act))return!1;'),
    ('},[f,D,b.search,b.sector,b.entity,b.metaId,it,ft])', '},[f,D,b.search,b.sector,b.entity,b.metaId,b.ind,b.act,it,ft])'),
    # Actividades.
    ('if(!r.has(w[0])||b.sector&&w[1]!==b.sector||b.entity&&w[2]!==b.entity)return!1;',
     'if(!r.has(w[0])||b.sector&&w[1]!==b.sector||b.entity&&w[2]!==b.entity||b.act&&w[3]!==b.act)return!1;'),
    ('},[f,k,K,b.sector,b.entity,b.search])', '},[f,k,K,b.sector,b.entity,b.search,b.act])'),
    # Opciones hacia el panel de filtros.
    ('metaOptions:z,', 'metaOptions:z,encIndOpts:encOpcInd(f,D,T,b),encActOpts:encOpcAct(k,b),'),
    ('onResetFilters:y,onHeightChange:D,title:encT,', 'onResetFilters:y,onHeightChange:D,encIndOpts:encIO=[],encActOpts:encAO=[],title:encT,'),
    ('(0,u.jsx)(_a,{id:"f-meta",label:"Meta",value:f.metaId,options:q,placeholder:"Todas las metas",onChange:z=>A("metaId",z)})',
     '(0,u.jsx)(_a,{id:"f-meta",label:"Meta",value:f.metaId,options:q,placeholder:"Todas las metas",onChange:z=>A("metaId",z)}),'
     '(0,u.jsx)(_a,{id:"f-ind",label:"Indicador",value:f.ind||"",options:encIO,placeholder:"Todos los indicadores",onChange:z=>A("ind",z)}),'
     '(0,u.jsx)(_a,{id:"f-act",label:"Actividad",value:f.act||"",options:encAO,placeholder:"Todas las actividades",onChange:z=>A("act",z)})'),
    ('T=[f.sector,f.entity,f.metaId].filter(Boolean).length+it', 'T=[f.sector,f.entity,f.metaId,f.ind,f.act].filter(Boolean).length+it'),
]
ANCLA = "function tx({filters:f,"


def una_vez(texto: str, viejo: str, nuevo: str) -> str:
    assert texto.count(viejo) == 1, f"No se encontró exactamente una vez: {viejo[:90]}…"
    return texto.replace(viejo, nuevo)


def main() -> None:
    html = PLANTILLA.read_text(encoding="utf-8")
    if MARCA in html:
        print("La plantilla ya tiene los filtros de indicador y actividad; no se cambia nada.")
        return
    for viejo, nuevo in CAMBIOS:
        html = una_vez(html, viejo, nuevo)
    html = una_vez(html, ANCLA, OPCIONES + ANCLA)
    html = una_vez(html, "</style>", MARCA + "\n</style>")
    PLANTILLA.write_text(html, encoding="utf-8", newline="\n")
    print(f"Filtros de indicador y actividad agregados en {PLANTILLA}")


if __name__ == "__main__":
    main()

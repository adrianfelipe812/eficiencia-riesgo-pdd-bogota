"""Niveles del Plan en los filtros y avance oficial de la SDP en el Panorama, en tablero/plantilla_foco.html.

Filtros: el panel queda en el orden de la estructura del Plan y luego los de gestión:
    Plan de desarrollo → Objetivo estratégico → Programa → Meta → Indicador → Sector → Entidad → Actividad
Cada opción muestra «código · nombre», así que se puede buscar por cualquiera de los dos. Al elegir un
programa se fija su objetivo; al cambiar de objetivo o programa se quitan la meta y el indicador si ya no
pertenecen. Las opciones de meta e indicador se acotan con el objetivo y el programa.

Panorama: encima de las tarjetas aparece «Avance físico del Plan» con tres tarjetas, Avance de vigencia,
Avance transcurrido y Avance del Plan. Muestran el valor tal como lo publica la SDP en el Excel de Avance del
Plan, sin recalcularlo, y dicen de qué hoja sale:
  - con un indicador elegido, el del indicador (hoja Indicadores);
  - con una meta, el de la meta (hoja MetaProducto);
  - con un programa, un objetivo o nada, el del nivel (hojas Programa, ObjetivoEstratégico o PlanDesarrollo).
La SDP no publica estos avances por sector, entidad o actividad. Con esos filtros las tarjetas los calculan
con el mismo método y las mismas ponderaciones de la SDP (Σ peso · avance / Σ peso sobre las metas del
filtro), que reproduce sus cifras oficiales en todos los niveles y cortes (gold_control_calidad), y el
encabezado dice «Calculado con las ponderaciones de la SDP». El color compara con la vara del tiempo de la Veeduría: vigencia frente a mes/12 y
Plan frente a los meses transcurridos del cuatrienio (de 48); por debajo de la mitad de la vara, rojo; por
debajo de la vara, ámbar. El transcurrido no tiene vara publicada y va en gris.

Va después de ajustar_navegacion.py. Si la plantilla ya tiene el ajuste, no hace nada.

    python scripts/ajustar_niveles.py
"""
import re
from pathlib import Path

PLANTILLA = Path(__file__).resolve().parents[1] / "tablero" / "plantilla_foco.html"
MARCA = "/* niveles-del-plan */"
CSS = MARCA + """
.enc-avp{display:flex;flex-direction:column;gap:.5rem}
.enc-avp-cab{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:.25rem .75rem}
.enc-avp-cab h3{margin:0;font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#475569}
.enc-avp-cab span{font-size:11px;color:#94a3b8}
.enc-avp-cab span b{font-weight:600;color:#0f766e}
.kpi-grid.enc-kpi3{grid-template-columns:repeat(3,minmax(0,1fr))!important}
html.enc-oscuro .enc-avp-cab h3{color:#d3cfc7}
html.enc-oscuro .enc-avp-cab span{color:#8a867e}
html.enc-oscuro .enc-avp-cab span b{color:#5eead4}
"""

UTILIDADES = (
    'var encCal=wt("calendar",[["path",{d:"M8 2v4",key:"1cmpym"}],["path",{d:"M16 2v4",key:"4m81vk"}],["rect",{width:"18",height:"18",x:"3",y:"4",rx:"2",key:"1hopcy"}],["path",{d:"M3 10h18",key:"8toen8"}]]),'
    'encTre=wt("trending-up",[["polyline",{points:"22 7 13.5 15.5 8.5 10.5 2 17",key:"126l90"}],["polyline",{points:"16 7 22 7 22 13",key:"kwv8wd"}]]),'
    'encBan=wt("flag",[["path",{d:"M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z",key:"i9b6wo"}],["line",{x1:"4",x2:"4",y1:"22",y2:"15",key:"1cm3nv"}]]);'
    'function encPct2(v){return v==null?"—":`${jn(v)} %`}'
    # Vara del tiempo (Veeduría): vigencia = mes/12; Plan = meses desde enero de 2024 / 48.
    'function encVara(c){let a=+c.slice(0,4),m=+c.slice(5,7);return{vig:100*m/12,plan:100*Math.min(48,(a-2024)*12+m)/48}}'
    'function encTono(v,vara){return v==null?"slate":v>=vara-1e-9?"teal":v>=vara/2?"amber":"red"}'
    # Opciones de los filtros de nivel: «código · nombre».
    'function encOpcNiv(f,b){let n=f&&f.niveles;if(!n)return{plan:[],obj:[],prog:[]};return{plan:[{value:n.plan.c,label:`${n.plan.c} \xB7 ${n.plan.n}`}],'
    'obj:Object.entries(n.objetivos).map(([c,x])=>({value:c,label:`${c} \xB7 ${x}`})),'
    'prog:Object.entries(n.programas).filter(([k])=>!b.obj||k.split("-")[0]===b.obj).map(([k,x])=>({value:k,label:`${k.split("-")[1]} \xB7 ${x}`}))}}'
    # Valor publicado por la SDP para el alcance filtrado, tal como está en el Excel de Avance del Plan.
    # Solo existe para un nodo del Plan: indicador, meta, programa, objetivo o el Plan completo.
    'function encOficial(c){let b=window.__encFil,d=window.__encDat;if(!b||!d||!d.niveles)return{r:"Cargando"};'
    'if(b.sector||b.entity||b.act||b.rango||b.senal||b.estado||b.barrera||(b.search||"").trim())'
    'return{calc:1};'
    'if(b.ind){let x=(d.indicadores?.[c]||[]).find(y=>y[0]===b.ind);return x?{v:[x[3],x[4],x[5]],h:"Indicadores",n:`indicador ${x[0]}`}:{r:"El indicador no tiene dato en este corte."}}'
    'if(b.metaId){let m=(d.metas[c]||[]).find(y=>y.i===b.metaId);return m?{v:[m.av,m.at,m.ap],h:"MetaProducto",n:`meta ${m.i}`}:{r:"La meta no tiene dato en este corte."}}'
    'let o=d.niveles.oficial[c],k=b.prog||b.obj||"";'
    'if(!o||!o[k])return{r:"El repositorio no tiene el Excel de Avance del Plan de este corte: la SDP publica este avance en las hojas PlanDesarrollo, ObjetivoEstrat\xE9gico y Programa."};'
    'return{v:o[k],h:b.prog?"Programa":b.obj?"ObjetivoEstrat\xE9gico":"PlanDesarrollo",n:b.prog?`programa ${b.prog.split("-")[1]}`:b.obj?`objetivo ${b.obj}`:"Plan de Desarrollo"}}'
    # Bloque «Avance físico del Plan» del Panorama: muestra el valor del Excel o explica por qué no hay.
    # Sector, entidad, actividad u otros filtros: la SDP no publica el avance; se calcula con su mismo método
    # (Σ peso · avance / Σ peso con las ponderaciones de la SDP), que reproduce sus cifras oficiales en
    # todos los niveles (gold_control_calidad), y el encabezado dice que es un cálculo.
    'function encPond(U,k){let s=0,p=0;for(let m of U)if(m[k]!=null&&m.w!=null)s+=m.w*m[k],p+=m.w;return p>0?s/p:null}'
    'function encAvancePlan({metas:U,corte:c}){let v=encVara(c),of=encOficial(c),'
    'x=of.v||(of.calc?[encPond(U,"av"),encPond(U,"at"),encPond(U,"ap")]:[null,null,null]),ok=x[0]!=null,'
    'nav=k=>()=>window.__encNav?.({view:"metas",sort:k,asc:!0,page:0});'
    'return(0,u.jsxs)("section",{className:"enc-avp","aria-label":"Avance f\xEDsico del Plan",children:[(0,u.jsxs)("div",{className:"enc-avp-cab",children:['
    '(0,u.jsx)("h3",{children:"Avance f\xEDsico del Plan"}),(0,u.jsx)("span",{children:of.v?(0,u.jsxs)(u.Fragment,{children:["Dato oficial SDP \xB7 ",(0,u.jsx)("b",{children:of.n}),'
    '` \xB7 Excel Avance del Plan, hoja ${of.h}`]}):of.calc?(0,u.jsxs)(u.Fragment,{children:["Calculado con las ponderaciones de la SDP \xB7 ",'
    '(0,u.jsx)("b",{children:`${U.length} metas del filtro`})," \xB7 la SDP no publica este avance por sector, entidad o actividad"]}):of.r})]}),'
    '(0,u.jsxs)("div",{className:"kpi-grid enc-kpi3",children:['
    '(0,u.jsx)(encKpi,{label:"Avance de vigencia",value:encPct2(x[0]),sub:ok?`Esperado al corte: ${ce(v.vig)} %`:"Sin dato",icon:encCal,tone:encTono(x[0],v.vig),onClick:nav("av")}),'
    '(0,u.jsx)(encKpi,{label:"Avance transcurrido",value:encPct2(x[1]),sub:ok?"Desde el inicio del Plan hasta este a\xF1o":"Sin dato",icon:encTre,tone:"slate",onClick:nav("at")}),'
    '(0,u.jsx)(encKpi,{label:"Avance del Plan",value:encPct2(x[2]),sub:ok?`Frente al cuatrienio \xB7 esperado: ${ce(v.plan)} %`:"Sin dato",icon:encBan,tone:encTono(x[2],v.plan),onClick:nav("ap")})]})]})}'
)
ANCLA = "function tx({filters:f,"

SELECTS_NIVEL = (
    '(0,u.jsx)(_a,{id:"f-plan",label:"Plan de desarrollo",value:f.plan||"",options:encNV.plan||[],placeholder:"Todos los planes",onChange:z=>A("plan",z)}),'
    '(0,u.jsx)(_a,{id:"f-obj",label:"Objetivo estrat\\xE9gico",value:f.obj||"",options:encNV.obj||[],placeholder:"Todos los objetivos",onChange:z=>A("obj",z)}),'
    '(0,u.jsx)(_a,{id:"f-prog",label:"Programa",value:f.prog||"",options:encNV.prog||[],placeholder:"Todos los programas",onChange:z=>A("prog",z)}),'
)

CAMBIOS = [
    # Estado y limpieza.
    ('{cut:"",sector:"",entity:"",metaId:"",ind:"",act:"",', '{cut:"",plan:"",obj:"",prog:"",sector:"",entity:"",metaId:"",ind:"",act:"",'),
    ('C(r=>({...r,sector:"",entity:"",metaId:"",ind:"",act:"",', 'C(r=>({...r,plan:"",obj:"",prog:"",sector:"",entity:"",metaId:"",ind:"",act:"",'),
    # Coherencia entre objetivo, programa y meta al cambiar uno de ellos.
    ('let E={...w,[r]:g,page:0};',
     'let E={...w,[r]:g,page:0};if(r==="obj"||r==="prog"){if(r==="prog"&&g)E.obj=g.split("-")[0];'
     'if(r==="obj"&&E.prog&&E.prog.split("-")[0]!==g)E.prog="";let mm=(f?.metas[E.cut||f?.ultimo]||[]).find(x=>x.i===E.metaId);'
     'if(mm&&(E.obj&&mm.o!==E.obj||E.prog&&mm.o+"-"+mm.p!==E.prog))E.metaId="",E.ind=""}'),
    # Metas del alcance y opciones de meta e indicador.
    ('||encIM&&!encIM.has(g.i)', '||b.plan&&f.niveles&&b.plan!==f.niveles.plan.c||b.obj&&g.o!==b.obj||b.prog&&g.o+"-"+g.p!==b.prog||encIM&&!encIM.has(g.i)'),
    (',b.ind,b.act,b.rango,it,ft])', ',b.ind,b.act,b.rango,b.plan,b.obj,b.prog,it,ft])'),
    ('T=(0,$.useMemo)(()=>!f||!D?[]:(f.metas[D]||[]).filter(r=>!(b.sector||b.entity)||it(r.i).length>0),[f,D,b.sector,b.entity,it])',
     'T=(0,$.useMemo)(()=>!f||!D?[]:(f.metas[D]||[]).filter(r=>(!(b.sector||b.entity)||it(r.i).length>0)&&(!b.obj||r.o===b.obj)&&(!b.prog||r.o+"-"+r.p===b.prog)),'
     '[f,D,b.sector,b.entity,b.obj,b.prog,it])'),
    # Datos para el panel y para las tarjetas.
    ('metaOptions:z,encIndOpts', 'metaOptions:z,encNiv:encOpcNiv(f,b),encIndOpts'),
    ('encIndOpts:encIO=[],encActOpts:encAO=[],', 'encNiv:encNV={},encIndOpts:encIO=[],encActOpts:encAO=[],'),
    ('let he=dx[b.view];', 'let he=dx[b.view];window.__encFil=b;'),
    ('T=[f.sector,f.entity,f.metaId,f.ind,f.act,f.rango]', 'T=[f.plan,f.obj,f.prog,f.sector,f.entity,f.metaId,f.ind,f.act,f.rango]'),
    # Panorama: bloque de avance ponderado antes de las tarjetas.
    ('window.__encNum&&!encSinFin&&(0,u.jsx)("p",{className:"enc-unidad"',
     '(0,u.jsx)(encAvancePlan,{metas:U,corte:f}),window.__encNum&&!encSinFin&&(0,u.jsx)("p",{className:"enc-unidad"'),
]


def una_vez(texto: str, viejo: str, nuevo: str) -> str:
    assert texto.count(viejo) == 1, f"No se encontró exactamente una vez: {viejo[:90]}…"
    return texto.replace(viejo, nuevo)


def ordenar_panel(html: str) -> str:
    """Plan, objetivo y programa antes de Meta; Sector y Entidad pasan después de Indicador."""
    sector_entidad = re.search(r'\(0,u\.jsx\)\(_a,\{id:"f-sector".*?(?=\(0,u\.jsx\)\(_a,\{id:"f-meta")', html).group(0)
    assert sector_entidad.count('id:"f-entity"') == 1 and sector_entidad.endswith(",")
    html = una_vez(html, sector_entidad + '(0,u.jsx)(_a,{id:"f-meta"', SELECTS_NIVEL + '(0,u.jsx)(_a,{id:"f-meta"')
    return una_vez(html, '(0,u.jsx)(_a,{id:"f-act"', sector_entidad + '(0,u.jsx)(_a,{id:"f-act"')


def main() -> None:
    html = PLANTILLA.read_text(encoding="utf-8")
    if MARCA in html:
        print("La plantilla ya tiene los niveles del Plan; no se cambia nada.")
        return
    for viejo, nuevo in CAMBIOS:
        html = una_vez(html, viejo, nuevo)
    html = ordenar_panel(html)
    html = una_vez(html, ANCLA, UTILIDADES + ANCLA)
    html = una_vez(html, "</style>", CSS + "</style>")
    PLANTILLA.write_text(html, encoding="utf-8", newline="\n")
    print(f"Niveles del Plan agregados en {PLANTILLA}")


if __name__ == "__main__":
    main()

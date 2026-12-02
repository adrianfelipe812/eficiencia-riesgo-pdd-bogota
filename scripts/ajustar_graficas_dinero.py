"""Gráficas de evolución en pesos cuando está activo el botón de montos, en tablero/plantilla_foco.html.

Con el botón «$» activo:
  - Panorama: la gráfica de evolución del alcance deja de mostrar medianas en porcentaje y muestra, en cada
    corte, los recursos del alcance: programado (línea punteada), comprometido y girado. Al pasar el cursor
    se ve el monto y su proporción frente a lo programado; al hacer clic se abre la bandeja en ese corte.
  - Detalle de la meta: el panel «Dinero comprometido (%)» pasa a «Recursos de la meta» con las mismas tres
    líneas. El panel de avance físico sigue en porcentaje (la fuente no trae sus unidades). La mediana del
    tipo no se muestra en pesos porque sumar o comparar montos de metas de tamaños distintos no tiene sentido.

Decisiones de rigor (se dicen en el subtítulo de la gráfica):
  - Pesos corrientes de cada año: no se deflactan, así que los montos de años distintos no son comparables
    en términos reales. La unidad (billones, miles de millones o millones) se elige por el mayor programado.
  - Lo programado es el presupuesto de la vigencia; lo comprometido y lo girado son acumulados del año y
    reinician cada enero (por eso la serie cae entre diciembre y marzo).
  - Un corte sin datos financieros (programado 0 o ausente) queda como hueco, no como cero.
Los totales salen de encTotales() de ajustar_valores.py (respetan sector, entidad, meta, indicador y actividad).

Va después de ajustar_navegacion.py. Si la plantilla ya tiene el ajuste, no hace nada.

    python scripts/ajustar_graficas_dinero.py
"""
from pathlib import Path

PLANTILLA = Path(__file__).resolve().parents[1] / "tablero" / "plantilla_foco.html"
MARCA = "/* graficas-en-pesos */"
CSS = MARCA + "\n"

# Colores iguales a los de las tarjetas: programado (verde azulado), girado (índigo), comprometido (celeste).
UTILIDADES = (
    r'var encCP="#0f766e",encCC="#0284c7",encCG="#4f46e5";'
    r'function encNice(m){if(!(m>0))return 1;let p=10**Math.floor(Math.log10(m)),r=m/p;return(r<=1?1:r<=2?2:r<=2.5?2.5:r<=5?5:10)*p}'
    # Dibuja las series de dinero (con franjas de año, ejes, puntos, cifras finales sin encimarse).
    r'function encDinG({cortes:f,series:s,sel:X,x0,x1,y0,yTop,q,u:un,nav,navTxt}){'
    r'let n=f.length,G=i=>x0+(x1-x0)*i/Math.max(1,n-1),mx=Math.max(0,...s.flatMap(z=>z.v.filter(v=>v!=null)))/un.d,'
    r'paso=encNice(mx/2||1),top=Math.max(paso,paso*Math.ceil(mx/paso-1e-9)),B=v=>y0-(y0-yTop)*Math.min(top,Math.max(0,v/un.d))/top,ticks=[];'
    r'for(let t=0;t<=top+1e-9;t+=paso)ticks.push(t);'
    r'let path=v=>{let d="",on=!1;v.forEach((a,i)=>{if(a==null){on=!1;return}d+=`${on?"L":"M"}${G(i)} ${B(a)}`;on=!0});return d},'
    r'fin=s.map(z=>{for(let i=z.v.length-1;i>=0;i--)if(z.v[i]!=null)return{z,i,y:B(z.v[i])};return null}).filter(Boolean).sort((a,b)=>a.y-b.y);'
    r'for(let k=1;k<fin.length;k++)if(fin[k].y-fin[k-1].y<12)fin[k].y=fin[k-1].y+12;'
    r'return(0,u.jsxs)("g",{children:[(0,u.jsx)(Sm,{cortes:f,X:G,x0,x1,y0,yTop,sel:X}),'
    r'ticks.map(t=>(0,u.jsxs)("g",{children:[(0,u.jsx)("line",{x1:x0,x2:x1,y1:B(t*un.d),y2:B(t*un.d),stroke:Pu,strokeWidth:1}),'
    r'(0,u.jsx)("text",{x:x0-6,y:B(t*un.d)+3,fontSize:"10",fill:Yt,textAnchor:"end",className:"tabular-nums",children:t.toLocaleString("es-CO",{maximumFractionDigits:2})})]},"t"+t)),'
    r'X>=0&&(0,u.jsx)("line",{x1:G(X),x2:G(X),y1:yTop,y2:y0,stroke:Nm,strokeWidth:1.5,strokeDasharray:"3 3",opacity:.65}),'
    r's.map(z=>(0,u.jsx)("path",{d:path(z.v),fill:"none",stroke:z.c,strokeWidth:z.w||2.25,strokeDasharray:z.dash?"5 4":void 0,strokeLinejoin:"round"},"p"+z.k)),'
    r's.flatMap(z=>z.v.map((v,i)=>v==null?null:(0,u.jsx)("circle",{cx:G(i),cy:B(v),r:i===X?4.6:3.4,fill:z.dash?"#ffffff":z.c,stroke:z.dash?z.c:"#ffffff",'
    r'strokeWidth:z.dash?1.6:1.2,className:nav?"enc-clic":void 0,...q(z.tip(i)+(nav?navTxt:"")),onClick:nav?()=>nav(f[i]):void 0},z.k+i))),'
    r'fin.map(e=>(0,u.jsx)("text",{x:G(e.i)+8,y:e.y+3.5,fontSize:"10.5",fontWeight:"600",fill:e.z.c,className:"tabular-nums",children:encFmt(e.z.v[e.i],un)},"f"+e.z.k))]})}'
    # Las tres series con su detalle al pasar el cursor.
    r'function encDinSeries(f,rp,rc,rg){let pc=(a,i)=>rp[i]>0&&a[i]!=null?` (${ce(100*a[i]/rp[i])} % de lo programado)`:"";'
    r'return[{k:"rp",c:encCP,dash:1,w:1.75,v:rp,tip:i=>`Programado de la vigencia: ${encMil(rp[i])} \xB7 ${Ma(f[i])}`},'
    r'{k:"rc",c:encCC,v:rc,tip:i=>`Comprometido: ${encMil(rc[i])}${pc(rc,i)} \xB7 ${Ma(f[i])}`},'
    r'{k:"rg",c:encCG,v:rg,tip:i=>`Girado: ${encMil(rg[i])}${pc(rg,i)} \xB7 ${Ma(f[i])}`}]}'
    r'var encLeyDin=[{k:"dash",c:encCP,l:"Programado (vigencia)"},{k:"dot",c:encCC,l:"Comprometido"},{k:"dot",c:encCG,l:"Girado"}];'
    # Panorama: recursos del alcance por corte.
    r'function encDinAlc({cortes:f,nombre:R,corteActual:o}){let{bindTip:q,TooltipOverlay:U}=tc(),[encRf,encH]=encAlto(680,162),X=f.indexOf(o),'
    r'T=window.__encTot||{},v=k=>f.map(c=>T[c]&&T[c].rp>0?T[c][k]:null),rp=v("rp"),rc=v("rc"),rg=v("rg"),t=T[o],'
    r'un=encUnidad(Math.max(0,...rp.filter(x=>x!=null))),'
    r'J=t&&t.rp>0?`${R}: ${encMil(t.rc)} comprometidos y ${encMil(t.rg)} girados de ${encMil(t.rp)} programados`'
    r':`${R}: recursos en cada corte`;'
    r'if(!rp.some(x=>x!=null))return(0,u.jsx)(Ca,{title:J,corte:o,emptyMessage:"Este alcance no tiene datos financieros en los cortes."});'
    r'let y0=24+encH-46;return(0,u.jsxs)(Ca,{title:J,subtitle:`En ${un.n} corrientes de cada a\xF1o. Programado: presupuesto de la vigencia; '
    r'comprometido y girado: acumulados del a\xF1o, reinician cada enero.`,corte:o,children:[U,'
    r'(0,u.jsx)("div",{ref:encRf,className:"enc-graf",style:{aspectRatio:"680/162"},children:(0,u.jsx)("svg",{viewBox:`0 24 680 ${encH}`,className:"enc-svg",role:"img","aria-label":J,'
    r'children:encDinG({cortes:f,series:encDinSeries(f,rp,rc,rg),sel:X,x0:44,x1:624,y0,yTop:36,q,u:un,nav:c=>window.__encNav?.({cut:c,view:"metas",page:0}),navTxt:" \xB7 clic para ver las metas"})})}),'
    r'encLey(encLeyDin)]})}'
    # Detalle de la meta: series de la meta en cada corte.
    r'function encSerieMeta(id,f){let d=window.__encDat;if(!d||!id)return null;let r={rp:[],rc:[],rg:[]};'
    r'for(let c of f){let m=(d.metas[c]||[]).find(x=>x.i===id),ok=m&&m.rp>0;r.rp.push(ok?m.rp:null);r.rc.push(ok?m.rc??null:null);r.rg.push(ok?m.rg??null:null)}'
    r'return r.rp.some(x=>x!=null)?r:null}'
    r'function encDinMetaG(d,f,X,y0,q){let un=encUnidad(Math.max(0,...d.rp.filter(x=>x!=null)));return(0,u.jsxs)("g",{children:['
    r'(0,u.jsx)("text",{x:34,y:13,fontSize:"11",fontWeight:"600",fill:"#334155",children:`Recursos de la meta (${un.n})`}),'
    r'encDinG({cortes:f,series:encDinSeries(f,d.rp,d.rc,d.rg),sel:X,x0:34,x1:494,y0,yTop:34,q,u:un,nav:c=>window.__encNav?.({cut:c,keepSel:!0}),navTxt:" \xB7 clic para ir a ese corte"})]})}'
)
ANCLA = "function tx({filters:f,"

LEY_NX = 'encLey([{k:"dot",c:fe,l:"Esta meta",b:1,t:fe},{k:"sq",c:Yt,l:"Mediana de metas tipo "+(R||"0")}])'

CAMBIOS = [
    # Panorama: con montos se dibuja la gráfica en pesos; si no, la original (se renombra a encIx0).
    ('function ix({cortes:f,av:S,pc:O,nombre:R,corteActual:o}){',
     'function ix(p){return window.__encNum?(0,u.jsx)(encDinAlc,p):(0,u.jsx)(encIx0,p)}function encIx0({cortes:f,av:S,pc:O,nombre:R,corteActual:o}){'),
    # Detalle de la meta: la gráfica recibe el código de la meta.
    ('(0,u.jsx)(nx,{cortes:b,metaSeries:C,grupoSeries:J,tipo:f.ti,corteActual:O})',
     '(0,u.jsx)(nx,{cortes:b,metaSeries:C,grupoSeries:J,tipo:f.ti,corteActual:O,encId:f.i})'),
    ('function nx({cortes:f,metaSeries:S,grupoSeries:O,tipo:R,corteActual:o}){',
     'function nx({cortes:f,metaSeries:S,grupoSeries:O,tipo:R,corteActual:o,encId:encI}){'),
    ('X=f.indexOf(o),b=S.av[X],', 'X=f.indexOf(o),encDM=window.__encNum?encSerieMeta(encI,f):null,b=S.av[X],'),
    ('"aria-label":"Dinero comprometido (%)",children:ft(34,494,"Dinero comprometido (%)",S.pc,O.pc)})}),' + LEY_NX,
     '"aria-label":encDM?"Recursos de la meta en pesos":"Dinero comprometido (%)",children:encDM?encDinMetaG(encDM,f,X,D,q):ft(34,494,"Dinero comprometido (%)",S.pc,O.pc)})}),'
     'encDM?(0,u.jsxs)($.Fragment,{children:[' + LEY_NX + ',encLey(encLeyDin),(0,u.jsx)("p",{className:"enc-met-ley",children:'
     '"Pesos corrientes de cada a\\xF1o. Lo comprometido y lo girado se acumulan en el a\\xF1o y reinician cada enero; la mediana del tipo no se muestra en pesos porque las metas tienen tama\\xF1os distintos."})]}):' + LEY_NX),
]


def una_vez(texto: str, viejo: str, nuevo: str) -> str:
    assert texto.count(viejo) == 1, f"No se encontró exactamente una vez: {viejo[:90]}…"
    return texto.replace(viejo, nuevo)


def main() -> None:
    html = PLANTILLA.read_text(encoding="utf-8")
    if MARCA in html:
        print("La plantilla ya tiene las gráficas en pesos; no se cambia nada.")
        return
    for viejo, nuevo in CAMBIOS:
        html = una_vez(html, viejo, nuevo)
    html = una_vez(html, ANCLA, UTILIDADES + ANCLA)
    html = una_vez(html, "</style>", CSS + "</style>")
    PLANTILLA.write_text(html, encoding="utf-8", newline="\n")
    print(f"Gráficas en pesos agregadas en {PLANTILLA}")


if __name__ == "__main__":
    main()

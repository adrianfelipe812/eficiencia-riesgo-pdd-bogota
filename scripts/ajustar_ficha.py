"""Ficha técnica completa en tablero/plantilla_foco.html (vista «Ficha técnica»).

Reemplaza la ficha del diseño original por una más completa, con índice y doce secciones: para qué sirve,
cómo usar el tablero, fuentes y capas de datos, cómo se calcula cada indicador, señales y alarmas, alerta
predictiva, relatos y barreras, eficiencia DEA, decisiones del equipo, limitaciones, glosario y preguntas
frecuentes. Las cifras que cambian con los datos (metas, actividades, cortes, acierto del clasificador,
desempeño del modelo, controles de calidad) no están escritas aquí: se leen de los datos del tablero
(«ficha» y demás claves que arma scripts/generar_tablero.py desde Gold).

El contenido está en CONTENIDO (texto en español, con **negrita** y marcadores {así} que se reemplazan por
la cifra correspondiente). Para cambiar un texto, edítelo aquí y vuelva a construir la plantilla.

Va después de ajustar_tema.py. Si la plantilla ya tiene el ajuste, no hace nada.

    python scripts/ajustar_ficha.py
"""
import json
from pathlib import Path

PLANTILLA = Path(__file__).resolve().parents[1] / "tablero" / "plantilla_foco.html"
MARCA = "/* ficha-tecnica-completa */"

CONTENIDO = [
    {"id": "proposito", "t": "Qué es y para qué sirve", "b": [
        {"p": "Foco PDD es una herramienta de **control preventivo** para la Veeduría Distrital. Reúne en un solo lugar el avance físico oficial de las 425 metas producto del Plan Distrital de Desarrollo «Bogotá Camina Segura» (2024-2027), la ejecución de recursos de cada actividad y lo que las entidades narran sobre sus retrasos, para decidir **dónde mirar primero**."},
        {"ul": [
            "**Para quién:** equipos de seguimiento preventivo de la Veeduría Distrital y quienes analizan el Plan.",
            "**Qué responde:** cómo va el Plan y cada nivel (objetivo, programa, meta, indicador); dónde está el dinero y cuánto se ha comprometido y girado; qué metas están rezagadas o en riesgo de rezagarse en el próximo corte; qué barreras narran las entidades.",
            "**Qué no hace:** no califica a las entidades ni concluye que haya incumplimiento o irregularidad. Las señales y alertas priorizan la revisión; la conclusión siempre es del equipo que revisa.",
        ]},
        {"nota": "Una alerta dice «esta meta tiene una probabilidad alta de quedar entre las más atrasadas de su tipo en el próximo corte». No dice que la meta vaya a incumplir ni que la entidad haya fallado."},
    ]},
    {"id": "uso", "t": "Cómo usar el tablero", "b": [
        {"p": "**Recorrido sugerido:** Inicio (cómo va el alcance elegido) → Metas (cuáles requieren atención) → detalle de la meta (por qué) → Actividades (qué entidad y qué actividad explican el resultado)."},
        {"tabla": {"cab": ["Control", "Qué hace"], "filas": [
            ["Fecha de corte", "Cambia el trimestre de todo el tablero. Hay {ncortes} cortes: {cortes}."],
            ["Filtros", "En el orden del Plan: Plan de desarrollo → Objetivo estratégico → Programa → Meta → Indicador, y luego Sector → Entidad → Actividad. Cada opción dice «código · nombre»: escriba cualquiera de los dos para buscar. Al elegir un programa se fija su objetivo."],
            ["Limpiar filtros", "Aparece debajo de «Filtros» cuando hay alguno activo y los quita todos (no cambia el corte)."],
            ["% / $", "Cambia porcentajes por montos en pesos y cantidades entregadas. Una nota encima de las tarjetas aclara la unidad (billones, miles de millones o millones de pesos corrientes)."],
            ["Luna / sol", "Activa o desactiva el modo oscuro; el navegador recuerda la elección."],
            ["Clic en gráficas y tarjetas", "Llevan al detalle: una barra del histograma filtra las metas de ese tramo de avance; un punto de la evolución abre ese corte; un punto de la dispersión o un código de meta abre esa meta sola en «Metas»."],
            ["Descargar archivos fuente", "En la barra lateral: el Excel de Avance del Plan, el de Gestión-Inversión y el PDF por entidad de cada corte, con el enlace a la página oficial de la SDP."],
        ]}},
        {"ul": [
            "**Pase el cursor** (o toque, en celular) sobre gráficas, señales y actividades para ver el detalle con las cifras.",
            "**Para volver a ver todas las metas** después de abrir una sola, use «Limpiar filtros» o quite el filtro «Meta».",
            "**En celular** el menú queda abajo, las tablas se muestran como tarjetas y los detalles se abren como panel inferior.",
        ]},
    ]},
    {"id": "fuentes", "t": "Fuentes y capas de datos", "b": [
        {"p": "Todos los datos son **oficiales de la Secretaría Distrital de Planeación (SDP)** y pasan por tres capas antes de llegar al tablero. Cada archivo original queda en el repositorio con su huella digital (data/FUENTES.csv), de modo que cualquier cifra se puede rastrear hasta su origen."},
        {"tabla": {"cab": ["Capa", "Qué contiene"], "filas": [
            ["Bronze (originales)", "Excel de Avance del Plan de los {ncortes} cortes (hojas PlanDesarrollo, ObjetivoEstratégico, Programa, MetaProducto e Indicadores); Excel de Gestión-Inversión; PDF «Reporte de gestión e inversión por entidad»; tablero SEGPLAN de septiembre de 2026 (ponderaciones); tabla de normalización de entidades."],
            ["Silver (limpios)", "Una tabla por fuente con todos los cortes apilados, códigos como texto (sin perder ceros) y vacíos que no se vuelven cero."],
            ["Gold (analíticos)", "23 tablas: meta por corte, actividad por corte, indicador, niveles del Plan, relatos, barreras, eficiencia, modelo y controles. {controles_ok} de {controles} controles de calidad cumplidos."],
        ]}},
        {"tabla": {"cab": ["Fuente", "Se usa para"], "filas": [
            ["Avance del Plan (Excel SDP)", "Avance de vigencia, transcurrido y del Plan de cada nivel, meta e indicador, tal como lo publica la SDP."],
            ["Gestión-Inversión (Excel SDP)", "Lo programado y lo entregado de cada actividad, y los recursos programados, comprometidos y girados del año."],
            ["PDF por entidad (SDP)", "Relatos «Retrasos y soluciones» y «Avances y logros» de cada meta, para detectar barreras."],
            ["Tablero SEGPLAN, sep. 2026", "Ponderación de cada objetivo, programa y meta. Solo se usa para comprobar que el tablero entiende cómo agrega la SDP."],
            ["Normalización de entidades", "Nombre oficial con sigla de cada entidad, cruzado por el código de Hacienda."],
        ]}},
        {"p": "**Cobertura del corte activo ({corte}):** {metas} metas producto y {actividades} actividades."},
    ]},
    {"id": "indicadores", "t": "Indicadores y cómo se calculan", "b": [
        {"tabla": {"cab": ["Indicador", "Cálculo", "Fuente"], "filas": [
            ["Avance de vigencia", "Lo ejecutado frente a lo programado para el año del corte. Se muestra el valor publicado, sin recalcular.", "Avance del Plan"],
            ["Avance transcurrido", "Lo ejecutado desde el inicio del Plan hasta el año del corte, frente a lo programado en ese periodo.", "Avance del Plan"],
            ["Avance del Plan", "Lo ejecutado frente a la meta de todo el cuatrienio.", "Avance del Plan"],
            ["Recursos programados", "Suma del presupuesto de la vigencia de las actividades del alcance.", "Gestión-Inversión"],
            ["% de recursos girados", "Total girado ÷ total programado del alcance (no es un promedio de porcentajes).", "Gestión-Inversión"],
            ["% comprometido", "Total comprometido ÷ total programado del alcance.", "Gestión-Inversión"],
            ["% entregado (actividad)", "Magnitud entregada ÷ magnitud programada del año para esa actividad.", "Gestión-Inversión"],
            ["Brecha físico-financiera", "% comprometido − avance de vigencia, en puntos.", "Cálculo"],
        ]}},
        {"p": "**Avance por nivel.** La SDP agrega con pesos, no con promedios simples: el avance de un programa es la suma de sus metas por el peso de cada una; el de un objetivo, el de sus programas; el del Plan, el de sus objetivos. Por eso el tablero **muestra el número del Excel** para el Plan, cada objetivo, programa, meta o indicador. La SDP no publica estos avances por sector, entidad o actividad: con esos filtros las tarjetas los **calculan con las mismas ponderaciones de la SDP** (Σ peso · avance ÷ Σ peso sobre las metas del filtro) y lo dicen en el encabezado. Ese cálculo reproduce las cifras oficiales del Plan, de cada objetivo y de cada programa en los nueve cortes (diferencia menor a 0,05 puntos)."},
        {"p": "**Vara del tiempo (lo esperado al corte).** Es la referencia de la Veeduría: la parte del año transcurrida (marzo 25 %, junio 50 %, septiembre 75 %, diciembre 100 %) para el avance de vigencia, el comprometido y el girado, y los meses transcurridos del cuatrienio sobre 48 para el avance del Plan."},
        {"p": "**Dinero.** Todos los montos están en **pesos corrientes de cada año**, sin deflactar: sirven para leer la ejecución dentro de un año, no para comparar años en términos reales. Lo comprometido y lo girado se acumulan en el año y vuelven a cero cada enero."},
    ]},
    {"id": "alarmas", "t": "Señales y alarmas", "b": [
        {"p": "**Señal prioritaria de cada meta.** Junto al código de la meta aparece la señal más grave que tiene en el corte. Se revisan en este orden y se muestra solo la primera que aplica; al pasar el cursor se ve la explicación con las cifras de la meta."},
        {"tabla": {"cab": ["#", "Señal", "Regla", "Color"], "filas": [
            ["1", "Sin avance", "Avance de vigencia igual a 0 %.", "Rojo"],
            ["2", "Sobregirado", "% girado − avance físico ≥ 15 puntos, o lo girado supera lo comprometido.", "Rojo"],
            ["3", "Sin compromiso", "Tiene recursos programados en el año y nada comprometido.", "Rojo"],
            ["4", "Rezagada", "Está en el 20 % de menor avance de vigencia entre las metas de su mismo tipo de anualización, en ese corte.", "Rojo"],
            ["5", "Avance bajo", "Avance de vigencia menor que la mitad de lo esperado al corte.", "Ámbar"],
            ["6", "Entregas pendientes", "La mitad o más de sus actividades programadas no han entregado nada.", "Ámbar"],
            ["7", "Comprometido sin producto", "Comprometido ≥ lo esperado al corte y avance físico por debajo de lo esperado.", "Ámbar"],
            ["8", "Giro lento", "% girado menor que la mitad de lo esperado al corte.", "Ámbar"],
        ]}},
        {"p": "Los 15 puntos y la mitad de la vara son los umbrales de la Veeduría. Las señales describen la situación del corte; la **alerta predictiva** (siguiente sección) mira el corte siguiente."},
        {"p": "**Semáforo de las tarjetas del detalle de la meta.** Cada cifra se compara con lo esperado al corte: verde si llega al 90 % de lo esperado o más, ámbar entre 60 % y 90 %, rojo por debajo de 60 %. «Sin entrega» va en verde si todas las actividades entregaron, ámbar si menos de la mitad no ha entregado y rojo si la mitad o más."},
        {"p": "**Tarjetas de avance del Inicio.** El avance de vigencia y el del Plan se colorean frente a la vara: verde azulado si la alcanzan, ámbar si están por debajo y rojo si no llegan a la mitad. El transcurrido va en gris porque no tiene vara publicada."},
    ]},
    {"id": "alerta", "t": "Alerta predictiva de rezago", "b": [
        {"p": "Estima la probabilidad de que cada meta quede **rezagada en el próximo corte**: en el 20 % de menor avance de vigencia entre las metas de su mismo tipo de anualización (Suma, Constante, Creciente, Decreciente). Se compararon nueve definiciones de rezago y esta fue la que mejor se anticipa y una de las que mejor coincide con la subejecución real al cierre del año."},
        {"tabla": {"cab": ["Elemento", "Valor"], "filas": [
            ["Modelo", "{m_algoritmo} con {m_variables} variables financieras, físicas, de eficiencia y de los relatos."],
            ["Calibración", "{m_calibracion}: una probabilidad de 30 % significa que, de cada 100 metas así, unas 30 se rezagan."],
            ["Umbral de alerta", "{m_umbral} %. Sale de suponer que omitir un rezago es 5 veces más costoso que una falsa alarma: se alerta cuando p ≥ 1 / (1 + 5)."],
            ["Niveles", "Alta: probabilidad ≥ {m_alta} %. Media: entre {m_umbral} % y {m_alta} %. Baja: por debajo de {m_umbral} %."],
            ["Desempeño (cortes de prueba)", "Precisión {m_precision} % y sensibilidad {m_sensibilidad} %: detectó {m_detectados} rezagos, omitió {m_omitidos} y dio {m_falsas} falsas alarmas."],
            ["Frente al azar", "PR-AUC {m_pr_auc}, frente a {m_pr_auc_azar} al azar y {m_pr_auc_base} con solo variables financieras."],
            ["Frente a la regla simple", "La regla «la meta rezagada hoy seguirá rezagada» rinde igual o mejor: precisión {b_precision} %, sensibilidad {b_sensibilidad} % y costo {b_costo}, frente a {b_costo_modelo} del modelo (diferencia no verificable). El {b_pct_persistentes} % de los rezagos del corte siguiente ya estaban rezagados; de los {b_nuevos} rezagos nuevos, el modelo anticipa {b_nuevos_modelo}. El modelo aporta probabilidades calibradas y explicaciones, no más aciertos."],
        ]}},
        {"ul": [
            "**Sin alerta en metas sin compromiso.** Si en el último corte una meta tiene 0 % comprometido (o sin dato) y ningún compromiso en vigencias futuras, no se muestra alerta ni probabilidad: si no se comprometió nada, no hay compromiso que vigilar. Se indica en el detalle de la meta.",
            "**Por qué cada alerta.** El detalle de la meta muestra las variables que más subieron o bajaron su probabilidad (valores SHAP). Describen en qué se fijó el modelo, no las causas del rezago.",
            "**Supuesto por acordar.** La razón 5 a 1 entre omitir un rezago y dar una falsa alarma la propuso el equipo; la entidad puede cambiarla (docs/ACUERDOS_CON_LA_ENTIDAD.md).",
        ]},
    ]},
    {"id": "relatos", "t": "Relatos y barreras", "b": [
        {"p": "Se lee la sección «Retrasos y soluciones» de los PDF por entidad publicados por la SDP y se detecta si la entidad declara un problema y de qué tipo: contratación, coordinación de recursos y técnica, trámites y permisos, talento y capacidad, demanda y población, o factores externos."},
        {"tabla": {"cab": ["Medida", "Valor"], "filas": [
            ["Acierto al detectar si hay un problema", "{acierto_problema}"],
            ["Acierto al clasificar la categoría", "{acierto_categoria}"],
            ["Validación", "Relatos leídos por una persona y comparados uno a uno con el clasificador (conjunto de prueba)."],
            ["Cortes con relatos", "{relatos}"],
        ]}},
        {"p": "Cada barrera muestra la frase exacta del relato que la sustenta. Las categorías con menos acierto se marcan «solo referencia»."},
    ]},
    {"id": "dea", "t": "Eficiencia relativa (DEA)", "b": [
        {"p": "Compara cada meta con las de su mismo sector y tipo de anualización: con el mismo dinero comprometido, ¿cuánto avance lograron las mejores? Una eficiencia de 1 significa que ninguna meta comparable logró más con igual o menos dinero; 0,6, que logró el 60 % de lo que alcanzaron las mejores. Es una medida **relativa al grupo** y no se calcula en grupos de menos de 8 metas ni en grupos inestables."},
    ]},
    {"id": "decisiones", "t": "Decisiones del equipo", "b": [
        {"tabla": {"cab": ["Decisión", "Por qué"], "filas": [
            ["Mostrar los avances tal como están en el Excel de la SDP, sin recalcularlos.", "Son la cifra oficial. Un promedio propio (por ejemplo, 68,04 % en vez de 68,58 % para el Plan) contradiría a la SDP."],
            ["Descargar el Excel de Avance del Plan de los nueve cortes.", "Solo así hay dato oficial por nivel en todos los cortes. Los avances por meta de esos Excel coinciden con Silver (cero diferencias)."],
            ["Comprobar las ponderaciones de la SDP en Gold.", "Con los pesos del tablero SEGPLAN se reproducen las cifras oficiales de los nueve cortes (diferencia menor a 0,05 puntos, por redondeo). Confirma que la SDP usa los mismos pesos desde 2024."],
            ["Dinero como total ÷ total, no promedio de porcentajes.", "Es lo que dan las sumas del Excel. Un promedio de porcentajes da el mismo peso a una meta de $1 millón y a una de $1 billón."],
            ["Reemplazar «Porcentaje programado» por «Recursos programados».", "El promedio simple de avances no está en ningún Excel; el avance oficial ya está en la tarjeta «Avance de vigencia»."],
            ["Pesos corrientes, sin deflactar.", "Son los valores publicados; deflactar exige supuestos de inflación que la SDP no publica por meta."],
            ["Señal prioritaria en vez de «Rezagada».", "Muestra la situación más grave de la meta (sin avance, sobregiro, sin compromiso…) y no solo su posición frente a las demás."],
            ["Sin alerta para metas sin compromiso.", "Sin dinero comprometido ni vigencias futuras no hay ejecución que vigilar; mostrar riesgo ahí sería ruido."],
            ["Rezago relativo (20 % más bajo de su tipo).", "De nueve definiciones probadas, es la que mejor anticipa el modelo y coincide con la subejecución al cierre."],
            ["Umbral de alerta por costos (5 a 1).", "Omitir un rezago hace perder la ventana de corrección; una falsa alarma cuesta unas horas de análisis."],
            ["Medianas en las gráficas de evolución.", "Las metas tienen avances muy dispares; la mediana no se deja arrastrar por pocos valores extremos."],
            ["Nombres de entidades normalizados.", "La misma entidad aparecía escrita de varias formas; se unificó con su nombre oficial y sigla."],
        ]}},
    ]},
    {"id": "limites", "t": "Limitaciones y advertencias", "b": [
        {"ul": [
            "**El avance físico es un porcentaje, no una cantidad.** La fuente no trae las unidades de cada meta; dos metas al 80 % pueden representar esfuerzos muy distintos.",
            "**Los montos de años distintos no son comparables en términos reales** (pesos corrientes).",
            "**El corte más reciente no tiene relatos** si la SDP aún no ha publicado el PDF por entidad; el tablero lo indica y ofrece ir al último corte con relatos.",
            "**En diciembre** casi todas las metas llegan a 100 % y la eficiencia DEA distingue poco.",
            "**El modelo es provisional:** la definición de rezago y la razón de costos deben acordarse con la entidad.",
            "**El modelo no supera a la regla de persistencia** («rezagada hoy, rezagada mañana»): el avance actual concentra casi toda la información. Anticipar los rezagos nuevos sigue siendo una pregunta abierta.",
            "**Pendiente por validar:** 5 metas con recursos programados pero sin comprometer (2023, 2065, 2150, 2216 y 2218) quedan sin alerta por la regla de «sin compromiso».",
        ]},
    ]},
    {"id": "glosario", "t": "Glosario", "b": [
        {"tabla": {"cab": ["Término", "Significado"], "filas": [
            ["Corte", "Fecha de seguimiento trimestral (31 de marzo, 30 de junio, 30 de septiembre, 31 de diciembre)."],
            ["Vigencia", "Año presupuestal (enero a diciembre)."],
            ["Objetivo estratégico", "Primer nivel del Plan (5 objetivos)."],
            ["Programa", "Segundo nivel del Plan (39 programas)."],
            ["Meta producto", "Compromiso concreto del Plan (425 metas), medido por uno o más indicadores."],
            ["Indicador", "Lo que mide el avance de una meta (código SEGPLAN)."],
            ["Tipo de anualización", "Cómo se reparte la meta en los años: Suma (se acumula), Constante (se mantiene cada año), Creciente o Decreciente."],
            ["Programado / comprometido / girado", "Presupuesto del año / recursos con contrato o compromiso firmado / recursos efectivamente pagados."],
            ["Vigencias futuras", "Compromisos que se pagarán en años siguientes."],
            ["Ponderación", "Peso de cada objetivo, programa y meta con el que la SDP agrega los avances."],
            ["Vara del tiempo", "Lo esperado al corte si el avance fuera parejo en el tiempo."],
            ["Frontera (DEA)", "Metas que ninguna comparable supera con igual o menos dinero."],
        ]}},
    ]},
    {"id": "faq", "t": "Preguntas frecuentes", "b": [
        {"tabla": {"cab": ["Pregunta", "Respuesta"], "filas": [
            ["¿De dónde sale el avance cuando filtro por sector o entidad?", "La SDP no lo publica para sector, entidad ni actividad. El tablero lo calcula con las mismas ponderaciones que usa la SDP para sus niveles (el encabezado dice «Calculado con las ponderaciones de la SDP»). Con plan, objetivo, programa, meta o indicador muestra el número del Excel."],
            ["¿Por qué el % girado no coincide con el promedio de la columna?", "Porque es total girado ÷ total programado: pesa cada meta según su dinero."],
            ["¿Una meta en alerta alta incumplirá?", "No necesariamente: tiene alta probabilidad de quedar entre las más atrasadas de su tipo en el próximo corte. Es una prioridad de revisión."],
            ["¿De dónde sale una cifra?", "Cada sección dice su fuente. Los archivos originales de cada corte se descargan desde la barra lateral."],
            ["¿Cada cuánto se actualiza?", "Cada trimestre, cuando la SDP publica un corte nuevo: se descargan los archivos, se reconstruyen Silver y Gold y se regenera el tablero."],
        ]}},
    ]},
]

CSS = MARCA + """
.enc-ficha{display:grid;gap:1.25rem}
@media (min-width:1100px){.enc-ficha{grid-template-columns:200px minmax(0,1fr);align-items:start}}
.enc-fi-ind{display:none}
@media (min-width:1100px){.enc-fi-ind{display:block;position:sticky;top:calc(var(--filter-bar-h,0px) + 1rem)}}
.enc-fi-ind p{margin:0 0 .5rem;font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#94a3b8}
.enc-fi-ind button{display:block;width:100%;padding:.3rem .5rem;border:0;border-radius:.375rem;background:transparent;color:#475569;font:inherit;font-size:12px;text-align:left;cursor:pointer}
.enc-fi-ind button:hover{background:#f1f5f9;color:#0f172a}
.enc-fi-cab,.enc-fi-sec{border:1px solid rgba(226,232,240,.85);border-radius:.75rem;background:#fff;padding:1.25rem 1.5rem}
.enc-fi-cab h2{margin:.25rem 0 0;font-size:1.25rem;font-weight:700;color:#0f172a}
.enc-fi-cab dl{display:grid;gap:.75rem 1.25rem;margin:1rem 0 0;padding-top:1rem;border-top:1px solid #f1f5f9;grid-template-columns:repeat(auto-fit,minmax(170px,1fr))}
.enc-fi-cab dt{font-size:11px;color:#64748b}.enc-fi-cab dd{margin:.15rem 0 0;font-size:12.5px;font-weight:600;color:#0f172a}
.enc-fi-sec{scroll-margin-top:calc(var(--filter-bar-h,0px) + 1rem)}
.enc-fi-sec h3{display:flex;align-items:baseline;gap:.5rem;margin:0 0 .75rem;font-size:15px;font-weight:600;color:#0f172a}
.enc-fi-sec h3 span{font-size:11px;font-weight:600;color:#b91c1c}
.enc-fi-sec p{margin:.6rem 0;font-size:12.5px;line-height:1.65;color:#334155}
.enc-fi-sec ul{margin:.6rem 0;padding-left:1.1rem;font-size:12.5px;line-height:1.65;color:#334155}
.enc-fi-sec li{margin:.3rem 0}
.enc-fi-sec b{font-weight:600;color:#0f172a}
.enc-fi-nota{margin:.75rem 0;padding:.65rem .85rem;border-left:3px solid #b91c1c;background:rgba(254,242,242,.6);font-size:12.5px;line-height:1.6;color:#7f1d1d}
.enc-fi-tabla{overflow-x:auto;margin:.75rem 0}
.enc-fi-tabla table{width:100%;border-collapse:collapse;font-size:12px}
.enc-fi-tabla th{padding:.45rem .6rem;border-bottom:1px solid #e2e8f0;background:#f8fafc;color:#475569;font-weight:600;text-align:left;white-space:nowrap}
.enc-fi-tabla td{padding:.5rem .6rem;border-bottom:1px solid #f1f5f9;vertical-align:top;line-height:1.55;color:#334155}
.enc-fi-tabla td:first-child{font-weight:600;color:#0f172a}
.enc-fi-r{color:#b91c1c!important;font-weight:600}.enc-fi-a{color:#b45309!important;font-weight:600}
.enc-fi-btn{display:inline-flex;align-items:center;gap:.4rem;padding:.45rem .8rem;border:1px solid #e2e8f0;border-radius:.5rem;background:#fff;color:#334155;font:inherit;font-size:12px;font-weight:600;cursor:pointer}
.enc-fi-btn:hover{border-color:#fca5a5;background:rgba(254,242,242,.5);color:#7f1d1d}
html.enc-oscuro .enc-fi-cab,html.enc-oscuro .enc-fi-sec{background:#262624;border-color:#3a3936}
html.enc-oscuro .enc-fi-cab h2,html.enc-oscuro .enc-fi-sec h3,html.enc-oscuro .enc-fi-sec b,html.enc-oscuro .enc-fi-cab dd,html.enc-oscuro .enc-fi-tabla td:first-child{color:#f0eee9}
html.enc-oscuro .enc-fi-sec p,html.enc-oscuro .enc-fi-sec ul,html.enc-oscuro .enc-fi-tabla td{color:#d3cfc7}
html.enc-oscuro .enc-fi-cab dl,html.enc-oscuro .enc-fi-tabla td{border-color:#3a3936}
html.enc-oscuro .enc-fi-tabla th{background:#30302e;border-color:#3a3936;color:#d3cfc7}
html.enc-oscuro .enc-fi-nota{background:#3a2120;color:#f8a5a5}
html.enc-oscuro .enc-fi-ind button{color:#d3cfc7}html.enc-oscuro .enc-fi-ind button:hover{background:#30302e;color:#fff}
html.enc-oscuro .enc-fi-btn{background:#262624;border-color:#3a3936;color:#d3cfc7}
@media print{.enc-fi-ind,.enc-fi-btn{display:none!important}.enc-ficha{display:block}.enc-fi-sec{break-inside:avoid;margin-bottom:1rem}}
"""


def utilidades() -> str:
    datos = json.dumps(CONTENIDO, ensure_ascii=True)
    return (
        f"var encFichaC={datos};"
        # Reemplaza {marcadores} por cifras y **texto** por negrita.
        'function encFiTx(t,v){t=t.replace(/\\{([a-z_]+)\\}/g,(m,k)=>v[k]??m);'
        'return t.split("**").map((x,i)=>i%2?(0,u.jsx)("b",{children:x},i):x)}'
        'function encFiBloque(b,v,i){if(b.p)return(0,u.jsx)("p",{children:encFiTx(b.p,v)},i);'
        'if(b.nota)return(0,u.jsx)("div",{className:"enc-fi-nota",children:encFiTx(b.nota,v)},i);'
        'if(b.ul)return(0,u.jsx)("ul",{children:b.ul.map((x,j)=>(0,u.jsx)("li",{children:encFiTx(x,v)},j))},i);'
        'return(0,u.jsx)("div",{className:"enc-fi-tabla",children:(0,u.jsxs)("table",{children:[(0,u.jsx)("thead",{children:(0,u.jsx)("tr",{children:'
        'b.tabla.cab.map(x=>(0,u.jsx)("th",{children:x},x))})}),(0,u.jsx)("tbody",{children:b.tabla.filas.map((r,j)=>(0,u.jsx)("tr",{children:'
        'r.map((x,k)=>(0,u.jsx)("td",{className:x==="Rojo"?"enc-fi-r":x==="Ámbar"?"enc-fi-a":void 0,children:encFiTx(x,v)},k))},j))})]})},i)}'
        'function encFicha({data:f,activeCut:S}){let m=f.ficha?.modelo||{},c=f.ficha?.controles||[0,0],'
        'v={corte:fl(S),metas:(f.metas[S]||[]).length.toLocaleString("es-CO"),actividades:(f.actividades[S]||[]).length.toLocaleString("es-CO"),'
        'ncortes:f.cortes.length,cortes:[...f.cortes].sort().map(fl).join(", "),relatos:Object.keys(f.relatos).sort().map(fl).join(", ")||"ninguno",'
        'acierto_problema:Ne(f.acierto.problema),acierto_categoria:Ne(f.acierto.categoria),controles_ok:c[0],controles:c[1]};'
        'for(let[k,x]of Object.entries(m))v["m_"+k]=typeof x==="number"?x.toLocaleString("es-CO"):x;'
        'for(let[k,x]of Object.entries(f.ficha?.base||{}))v["b_"+k]=typeof x==="number"?x.toLocaleString("es-CO"):x;'
        'let ir=id=>document.getElementById("fi-"+id)?.scrollIntoView({behavior:"smooth",block:"start"});'
        'return(0,u.jsxs)("div",{className:"enc-ficha",children:[(0,u.jsxs)("nav",{className:"enc-fi-ind","aria-label":"\\xCDndice de la ficha",children:['
        '(0,u.jsx)("p",{children:"Contenido"}),...encFichaC.map((s,i)=>(0,u.jsx)("button",{type:"button",onClick:()=>ir(s.id),children:`${i+1}. ${s.t}`},s.id))]}),'
        '(0,u.jsxs)("div",{className:"space-y-4",children:[(0,u.jsxs)("header",{className:"enc-fi-cab",children:['
        '(0,u.jsxs)("div",{className:"flex flex-wrap items-start justify-between gap-3",children:[(0,u.jsxs)("div",{children:['
        '(0,u.jsx)("div",{className:"text-xs font-semibold text-red-800",children:"Veedur\\xEDa Distrital \\xB7 Control preventivo"}),'
        '(0,u.jsx)("h2",{children:"Ficha t\\xE9cnica de Foco PDD"}),'
        '(0,u.jsx)("p",{className:"mt-1 max-w-2xl text-xs leading-relaxed text-slate-500",children:"Qu\\xE9 muestra el tablero, de d\\xF3nde salen los datos, c\\xF3mo se calcula cada cifra y alarma, y qu\\xE9 decidi\\xF3 el equipo y por qu\\xE9."})]}),'
        '(0,u.jsx)("button",{type:"button",className:"enc-fi-btn no-print",onClick:()=>window.print(),children:"Imprimir ficha"})]}),'
        '(0,u.jsx)("dl",{children:[["Entidad usuaria","Veedur\\xEDa Distrital de Bogot\\xE1"],["Plan monitoreado","Bogot\\xE1 Camina Segura \\xB7 Plan 17 (2024-2027)"],'
        '["Fuente","Secretar\\xEDa Distrital de Planeaci\\xF3n"],["Corte activo",`${v.corte} \\xB7 ${v.metas} metas \\xB7 ${v.actividades} actividades`],'
        '["Cortes disponibles",`${v.ncortes} (sep. 2024 a ${fl(f.ultimo)})`],["Controles de calidad",`${c[0]} de ${c[1]} cumplidos`]]'
        '.map(([a,b])=>(0,u.jsxs)("div",{children:[(0,u.jsx)("dt",{children:a}),(0,u.jsx)("dd",{children:b})]},a))})]}),'
        '...encFichaC.map((s,i)=>(0,u.jsxs)("section",{id:"fi-"+s.id,className:"enc-fi-sec",children:[(0,u.jsxs)("h3",{children:[(0,u.jsx)("span",{children:String(i+1).padStart(2,"0")}),s.t]}),'
        '...s.b.map((b,j)=>encFiBloque(b,v,j))]},s.id))]})]})}'
    )


ANCLA = "function tx({filters:f,"
CAMBIOS = [
    ('b.view==="ficha"&&(0,u.jsx)(Pv,{data:f,activeCut:D})', 'b.view==="ficha"&&(0,u.jsx)(encFicha,{data:f,activeCut:D})'),
]


def una_vez(texto: str, viejo: str, nuevo: str) -> str:
    assert texto.count(viejo) == 1, f"No se encontró exactamente una vez: {viejo[:90]}…"
    return texto.replace(viejo, nuevo)


def main() -> None:
    html = PLANTILLA.read_text(encoding="utf-8")
    if MARCA in html:
        print("La plantilla ya tiene la ficha técnica completa; no se cambia nada.")
        return
    for viejo, nuevo in CAMBIOS:
        html = una_vez(html, viejo, nuevo)
    html = una_vez(html, ANCLA, utilidades() + ANCLA)
    html = una_vez(html, "</style>", CSS + "</style>")
    PLANTILLA.write_text(html, encoding="utf-8", newline="\n")
    print(f"Ficha técnica completa agregada en {PLANTILLA}")


if __name__ == "__main__":
    main()

# Tablero Foco PDD

Guía del tablero `tablero/index.html`: qué muestra cada vista, qué reglas usa y cómo se reconstruye. El tablero es un solo archivo que se abre con doble clic, lleva los datos adentro y funciona sin conexión.

## 1. Cómo se usa

### Encabezado (todas las vistas)

Arriba queda fijo un recuadro con el título de la vista y, a la derecha:

- **Modo oscuro**: el botón con la luna lo activa y el del sol lo desactiva. El navegador recuerda la elección.
- **Fecha de corte**: cambia el corte de todo el tablero.
- **Montos o porcentajes**: el botón «%» (junto al de modo oscuro) cambia a «$» y muestra montos y cantidades en lugar de porcentajes:
  - Tarjetas del Panorama: recursos programados, girados y comprometidos del alcance. Una sola nota discreta encima de las tarjetas aclara la unidad (billones, miles de millones o millones de pesos corrientes del año, según el tamaño del alcance); debajo de cada monto va su porcentaje ponderado (girado o comprometido ÷ programado) o el avance físico promedio.
  - Bandeja y detalle de la meta: comprometido y girado en millones de pesos (la unidad se aclara en el subtítulo).
  - Gráficas de evolución en pesos: la del alcance (Inicio) y el panel de dinero de la meta (detalle) dibujan, en cada corte, lo programado (línea punteada), lo comprometido y lo girado. Al pasar el cursor se ve el monto y su proporción frente a lo programado. Son pesos corrientes de cada año (sin deflactar); lo programado es el presupuesto de la vigencia y lo comprometido y lo girado son acumulados del año que reinician cada enero. En el detalle no se muestra la mediana del tipo en pesos, porque las metas tienen tamaños distintos. El avance físico sigue en porcentaje.
  - La dispersión muestra lo comprometido y lo programado de cada meta al pasar el cursor; la gráfica de actividades, las cantidades entregadas.
  - El avance físico de las metas sigue en porcentaje, porque la fuente actual no trae sus unidades.
  - El tamaño del número de las tarjetas se ajusta al ancho disponible, así que no se sale en pantallas pequeñas.
- **Filtros**: abre un panel en el orden del Plan y luego los de gestión: Plan de desarrollo, Objetivo estratégico, Programa, Meta, Indicador, Sector, Entidad y Actividad. Cada opción dice «código · nombre», así que se busca por cualquiera de los dos. Arriba del panel, «Activos:» muestra cada filtro con una «×» para quitar solo ese (también los que se activan desde las gráficas). Al elegir un programa se fija su objetivo; al cambiar de objetivo o programa se quitan la meta y el indicador que ya no pertenecen, y las opciones de meta e indicador se acotan. El número sobre el botón indica cuántos filtros hay activos. Al hacer clic en una gráfica se pueden sumar otros filtros (señal, relato, barrera); «Limpiar filtros» los quita todos; cuando hay filtros activos también aparece debajo del botón «Filtros», con el número de filtros, para quitarlos sin abrir el panel.

### Gráficas y tarjetas navegables

Al hacer clic en una gráfica o tarjeta el tablero lleva a la sección con el detalle:

| Dónde | Al hacer clic |
|---|---|
| Histograma de avance físico | Abre «Metas para focalizar» con solo las metas de ese tramo (por ejemplo, entre 30 y 40 %). El tramo aparece junto al título con una «×» para quitarlo, cuenta en «Filtros» y «Limpiar filtros» lo quita |
| Evolución del alcance (cada punto) | Abre la bandeja de metas en ese corte |
| Evolución de la meta (cada punto) | Cambia a ese corte sin salir de la meta |
| Dispersión (cada punto) | Abre el detalle de la meta |
| Tarjetas programado, girado y comprometido | Abren la bandeja ordenada por ese dato, de menor a mayor |

### Inicio (Panorama)

- **Avance físico del Plan**: tres tarjetas, Avance de vigencia, Avance transcurrido y Avance del Plan, con el valor **tal como lo publica la SDP** en el Excel de Avance del Plan, sin recalcularlo; el encabezado dice de qué hoja sale. Con un indicador elegido muestran el del indicador (hoja Indicadores); con una meta, el de la meta (MetaProducto); con un programa, un objetivo o sin filtros, el del nivel (Programa, ObjetivoEstratégico o PlanDesarrollo). Al 30/09/2026 el Plan va en 68,58 %, 80,54 % y 58,89 %. La SDP no publica estos avances por sector, entidad o actividad: con esos filtros las tarjetas los calculan con las mismas ponderaciones de la SDP (Σ peso · avance ÷ Σ peso sobre las metas del filtro), y el encabezado dice «Calculado con las ponderaciones de la SDP». Ese método reproduce las cifras oficiales de todos los niveles en los nueve cortes (diferencia menor a 0,05 puntos, por redondeo). Hay valor en los nueve cortes: los Excel de Avance del Plan de todos los cortes están en `data/raw/avance_plan/`. El color compara con la vara del tiempo: vigencia frente a mes/12 y Plan frente a los meses transcurridos del cuatrienio (de 48); rojo por debajo de la mitad de la vara, ámbar por debajo de la vara. El transcurrido va en gris porque no tiene vara publicada. Al hacer clic abren la bandeja ordenada por ese avance.
- **Seis tarjetas**: Metas en el alcance, Recursos programados, Porcentaje de recursos girados, Porcentaje comprometido, Rezagadas en el corte y Alerta alta. Los valores de dinero salen de sumar las columnas del Excel de Gestión-Inversión para las metas del alcance, sin promediar porcentajes:
  - Recursos programados: suma de `recursos_programados` (presupuesto de la vigencia), en la unidad que se indica debajo.
  - Porcentaje de recursos girados: total girado ÷ total programado.
  - Porcentaje comprometido: total comprometido ÷ total programado.
  Antes la tarjeta «Porcentaje programado» era el promedio simple del avance de las metas (68 % al 30/09/2026), un número que no está en ningún Excel y que contradecía el avance oficial (68,58 %); se reemplazó por los recursos programados. Lo mismo con girado y comprometido, que eran promedios simples de los porcentajes de cada meta (48,7 % y 80,1 %) y ahora son las proporciones de los totales (45,8 % y 75,6 %).
- **Gráficas**: metas por tramo de avance, avance frente a dinero comprometido y evolución del alcance por corte. Las leyendas van abajo y centradas; cada gráfica ocupa toda su celda; en la evolución, la franja gris marca el año del corte elegido.

### Metas (bandeja de focalización)

**Señal prioritaria.** Junto al código de cada meta (en la bandeja y en la cabecera del detalle) aparece la señal más grave que tiene en el corte; se muestra solo la primera que aplica, en este orden:

| Prioridad | Señal | Cuándo |
|---|---|---|
| 1 | Sin avance | 0 % de avance de vigencia |
| 2 | Sobregirado | El % girado supera al avance físico en 15 puntos o más, o lo girado supera lo comprometido |
| 3 | Sin compromiso | Tiene recursos programados en el año y nada comprometido |
| 4 | Rezagada | En el 20 % de menor avance entre las metas de su tipo de anualización |
| 5 | Avance bajo | Avance de vigencia menor que la mitad de lo esperado al corte |
| 6 | Entregas pendientes | La mitad o más de sus actividades programadas no han entregado nada |
| 7 | Comprometido sin producto | Comprometido igual o mayor que lo esperado al corte y avance físico por debajo |
| 8 | Giro lento | Girado menor que la mitad de lo esperado al corte |

Las señales 1 a 4 van en rojo y las 5 a 8 en ámbar. «Lo esperado al corte» es la vara del tiempo de la Veeduría (parte del año transcurrida: 25 %, 50 %, 75 % o 100 %), y los 15 puntos son su umbral de «la plata va adelante del producto». Al pasar el cursor sobre la señal, o en el detalle, se ve la explicación con las cifras. La regla está en `senal_prioritaria()` de `scripts/generar_tablero.py`.


- **Tabla**: Meta producto, Avance de vigencia, Comprometido, Girado, Relato y Alerta. Al bajar quedan fijos el encabezado de la tarjeta y los títulos de columna.
- **Detalle de la meta** (al hacer clic en una fila): la cabecera de la meta queda fija; debajo van seis tarjetas con semáforo, los relatos de las entidades y, al final, la evolución de la meta frente a las de su tipo (avance de vigencia y dinero comprometido, en dos gráficas).

**Semáforo de las tarjetas.** Cada valor se compara con lo esperado al corte si el avance fuera parejo en el tiempo (el Plan se cuenta desde enero de 2024, cuatro años):

| Tarjeta | Esperado al corte |
|---|---|
| Avance de vigencia, % Comprometido, % Girado | Parte del año transcurrida: marzo 25 %, junio 50 %, septiembre 75 %, diciembre 100 % |
| Transcurrido | Meses desde enero de 2024 ÷ meses hasta el cierre del año del corte |
| Cuatrienio | Meses desde enero de 2024 ÷ 48 |

Verde: 90 % o más de lo esperado. Ámbar: entre 60 % y 90 %. Rojo: menos de 60 %. Gris: sin dato. «Sin entrega» es verde si ninguna actividad programada quedó sin entrega, ámbar si menos de la mitad y rojo si la mitad o más. «0 de 1» significa que, de una actividad programada, ninguna quedó sin entrega.

### Actividades

Tabla de actividades del alcance, con encabezado fijo y seis columnas: Meta, Entidad y actividad, **Entrega física** (el % entregado en rojo si no hay entrega, verde azulado si la hay o «Sin progr.» si no tiene programación en el año, y debajo «entregado de programado»), Recursos programados, Comprometido y Girado (estos dos con su proporción frente a lo programado de la actividad). Antes había cuatro columnas para la entrega física (Programado, Entregado, % entregado y Estado, que solo repetía si el % era cero) y la tabla tenía nueve. El CSV exportado conserva todas las cifras por separado. **Al pasar el cursor** sobre una actividad (o al tocarla en el celular) aparece su avance de vigencia año por año del Plan, como la tabla «Año / Programación / Ejecución vigencia / Avance de la vigencia» de los reportes de la SDP: barras de programado (gris) y ejecutado (semáforo), el % de cada año y el total «Al plan de desarrollo». Los años cerrados se comparan con 100 %, el año del corte con lo esperado al corte, y los años siguientes aparecen «por ejecutar».

### Abrir una meta

Al abrir una meta desde otra sección (un punto de la dispersión del Inicio, el código de una meta en Actividades o un acceso directo), «Metas» muestra **solo esa meta**: se fija el filtro «Meta» y se quitan los filtros de la bandeja que podrían ocultarla. Para volver a ver todas, «Limpiar filtros» o quitar el filtro «Meta». Hacer clic en una fila dentro de la bandeja sigue solo seleccionándola.

### Ficha técnica

Doce secciones con índice: para qué sirve y qué no es una alerta, cómo usar el tablero, fuentes y capas de datos, cómo se calcula cada indicador, señales y alarmas (reglas, umbrales y semáforos), alerta predictiva (definición de rezago, modelo, umbral por costos, niveles y desempeño), relatos y barreras, eficiencia DEA, decisiones del equipo con su porqué, limitaciones, glosario y preguntas frecuentes. Las cifras que cambian con los datos (metas, actividades, cortes, acierto del clasificador, desempeño del modelo, controles de calidad) se leen de Gold al generar el tablero; los textos están en `scripts/ajustar_ficha.py`. Se puede imprimir.

### Descargas (barra lateral)

«Descargar archivos fuente» tiene su propio selector de corte (sincronizado con el del encabezado) y un botón por cada archivo original disponible en ese corte: informe por entidad (PDF), Avance del Plan (Excel) y Gestión e inversión (Excel). Si el corte no tiene un archivo, su botón no aparece. Los botones descargan la copia de `data/raw/`, así que funcionan al abrir el tablero dentro de la carpeta del repositorio; debajo del último archivo, un solo «Enlace oficial SDP» abre en una pestaña nueva la [página de seguimiento al Plan de Desarrollo de la SDP](https://www.sdp.gov.co/gestion-a-la-inversion/programacion-y-seguimiento-a-la-inversion/seguimiento), donde se publican estos archivos.

### Celular (Android e iOS)

El menú pasa a una barra fija abajo; las tablas se ven como tarjetas con etiquetas; la gráfica de cada actividad se abre al tocar la fila (panel inferior con botón de cerrar) y las descargas quedan al final de la página. En el celular no hay encabezados fijos ni orden por columna.

## 2. Reglas propias del tablero

- **Metas sin compromiso, sin alerta.** En el último corte, una meta con 0 % comprometido (o sin dato) y sin compromisos en vigencias futuras no lleva alerta ni puntaje de riesgo; aparece como «Sin alerta · sin compromiso». Está pendiente decidir qué hacer con las metas que sí tenían recursos programados (ver README, «Pendiente por validar»).
- **Entidades normalizadas.** Las entidades se muestran con su nombre oficial y sigla (`entidad_nombre_sigla`, de `data/raw/Normalizacion_Entidades.xlsx`).

## 3. Cómo se construye

```text
tablero/plantilla_foco_base.html   diseño original (aplicación compilada, sin datos)
        │  scripts/construir_plantilla.py  aplica scripts/ajustar_*.py en orden
        ▼
tablero/plantilla_foco.html        diseño con los ajustes del equipo
        │  scripts/generar_tablero.py      inyecta los datos Gold (gzip + base64)
        ▼
tablero/index.html                 tablero final
```

| Ajuste | Qué hace |
|---|---|
| `ajustar_encabezado.py` | Título y filtros en un recuadro fijo; fecha de corte junto a «Filtros»; filtros de sector, entidad y meta |
| `ajustar_tarjetas.py` | Tarjetas del Panorama centradas, con ícono junto al número |
| `ajustar_graficas.py` | Leyendas abajo, gráficas que llenan su celda, franja del año del corte |
| `ajustar_bandeja.py` | Tabla de metas: títulos completos y fijos, columna «Girado», anchos compactos |
| `ajustar_detalle.py` | Detalle de la meta: seis tarjetas con semáforo, cabecera fija, relatos antes que gráficas |
| `ajustar_actividades.py` | Gráfica de avance por año al pasar el cursor; encabezado fijo |
| `ajustar_descargas.py` | Descargas de archivos fuente por corte |
| `ajustar_tema.py` | Modo oscuro |
| `ajustar_senal.py` | Señal prioritaria de cada meta en lugar de «Rezagada» |
| `ajustar_filtros.py` | Filtros de indicador y de actividad |
| `ajustar_valores.py` | Botón para ver montos y cantidades en lugar de porcentajes |
| `ajustar_navegacion.py` | Clic en gráficas y tarjetas lleva a la sección con el detalle |
| `ajustar_niveles.py` | Filtros por plan, objetivo y programa; avance oficial de la SDP en el Panorama |
| `ajustar_graficas_dinero.py` | Gráficas de evolución en pesos con el botón de montos |
| `ajustar_limpiar.py` | «Limpiar filtros» visible debajo del botón «Filtros» |
| `ajustar_seleccion.py` | Abrir una meta la deja sola en «Metas»; actividades sin columnas repetidas |
| `ajustar_ficha.py` | Ficha técnica completa (contenido editable en el propio script) |
| `ajustar_movil.py` | Uso cómodo en celular |

Cada ajuste reemplaza fragmentos exactos del código compilado y se detiene con un mensaje si no encuentra lo que busca. Para cambiar el diseño se edita (o se agrega) un ajuste y se ejecutan:

```bash
python scripts/construir_plantilla.py
```

```bash
python scripts/generar_tablero.py
```

Los datos del tablero salen solo de Gold: `gold_meta_corte`, `gold_actividad_corte` (incluye el avance año por año y los compromisos en vigencias futuras), `gold_narrativa_fragmento`, `gold_barrera_fragmento`, `gold_prediccion_riesgo`, `gold_catalogo_barreras` y `gold_auditoria_nlp_resumen`. La lista de archivos descargables sale de `data/FUENTES.csv`.

## 4. Cómo se comprueba

`python scripts/validar_muestra.py` compara una muestra de metas y actividades del tablero con los Excel originales de la SDP del último corte (detalle en [AUDITORIA.md](AUDITORIA.md), sección 5b). `python scripts/reproducir.py` verifica, además, que el tablero publicado es el que resulta de las tablas Gold.

**De dónde sale cada porcentaje.** El avance físico de las metas (avance de vigencia, transcurrido y cuatrienio) es el oficial de Avance del Plan. El dinero (% comprometido y % girado de la meta) y todo lo de las actividades sale de Gestión-Inversión: el porcentaje de cada meta es la suma de lo comprometido (o girado) de sus actividades dividida entre la suma de lo programado del año. Al filtrar por sector o entidad entran las metas con al menos una actividad de ese sector o entidad, pero cada meta conserva su valor completo (todas sus entidades); la sección de actividades sí muestra solo las de ese sector o entidad.

## 5. Ajustes de diseño aprobados (2 de diciembre de 2026)

Se probaron primero en una copia (`tablero/index2.html`) y el equipo los aprobó como versión principal; hoy son el último ajuste de la construcción (`scripts/ajustar_v2.py`) y la copia ya no existe.

| Cambio | Detalle |
|---|---|
| «Presupuesto» → «Recursos» | En los textos que ve el usuario |
| Título de cada vista | Gris pizarra (#334155; #e4e1da en modo oscuro) y seminegrita |
| Botón «%/$» | 2,75 rem y glifo de 18 px |
| «Limpiar filtros» | También quita la meta seleccionada en gráficas y bandeja |
| Tarjetas del Inicio | Más compactas; etiqueta de 13 px y subtexto de 12 px |
| Dispersión avance frente a dinero | El eje Y llega al máximo de las metas visibles más 10 %, redondeado a múltiplos de 20 (entre 20 y 160) |
| Detalle de la meta | Las seis tarjetas abren las actividades de la meta; una barra muestra el % de sus actividades al día, algo atrasadas, atrasadas y sin programación |

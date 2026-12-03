# Actualización automática desde la SDP

Desde diciembre de 2026 el proyecto se actualiza solo, desde la descarga en sdp.gov.co hasta el tablero
publicado. Ya no depende del scraper externo (SDP_BCS_Pipeline_Optimizado): el scraper está dentro del
repositorio, en `pdd/sdp.py`.

## El ciclo completo

```text
Cada lunes, 7:00 a. m.  ──►  GitHub Actions: «Actualizar desde la SDP» (en el PC ejecutor del equipo)
                              1. busca en sdp.gov.co los archivos del Plan BCS
                              2. descarga los de cortes nuevos (data/raw + FUENTES.csv)
                              3. los agrega a Silver
                              4. reconstruye Gold, el tablero y las verificaciones
                              5. si todo pasa, abre un pull request
El equipo revisa y hace el merge  ──►  «Revisión automática» corre en main
                                       ──►  «Publicar tablero en GitHub Pages»: la página se actualiza
```

Si la SDP no ha publicado nada nuevo, el flujo termina sin cambiar ningún archivo. El único paso humano es
aprobar el pull request: la SDP cambia a veces el formato o el nombre de sus archivos, y conviene que una
persona mire el resultado antes de publicarlo.

## Qué descarga y de dónde

El scraper recorre las páginas «Seguimiento a los Compromisos del Plan de Desarrollo BCS» de la SDP (las
direcciones terminadas en `-avance-pdd`, `-gestion-inversion`, `-gestion` e `-inversion`, con sus sufijos
`-0`, `-1`…) y reconoce tres tipos de archivo:

| Tipo | Ejemplo de nombre | Va a |
|---|---|---|
| Avance del Plan (Excel) | `01_avancefisico20260930.xlsx` | `data/raw/avance_plan/<año>/<corte>/` |
| Gestión-Inversión (Excel) | `planacciongestioninversion20260930_ver20261027.xlsx` | `data/raw/gestion_inversion/<año>/<corte>/` |
| Reporte por entidad (PDF de gestión-inversión) | `planacciongestioninversion20260630_entidades.pdf` | igual que el anterior |

El corte se toma de la primera fecha de fin de trimestre del nombre (sirve también para nombres irregulares
como `02_avancefisico20241231_act20250219.xlsx`). Un PDF solo se conserva si su portada confirma que es el
reporte por entidad del Plan 17 de ese corte. Cada archivo queda registrado en `data/FUENTES.csv` con su URL y
su huella SHA-256.

## Cómo se construye Silver

`pdd/sdp.py` agrega los cortes nuevos a los tres consolidados de Silver (`avance_plan/meta_producto.csv`,
`avance_plan/indicador.csv` y `gestion_inversion/gestion_inversion.csv`) con el mismo formato que ya tienen:
reconoce las tres versiones de encabezados que ha usado la SDP, copia los textos tal cual y escribe los números
como están en el archivo. **Nunca reescribe un corte que ya está.**

Para comprobar que la construcción es fiel, `scripts/validar_scraper.py` reconstruye desde los Excel originales
cada corte que ya está en Silver y lo compara fila por fila: **11.117 filas, 11.110 idénticas y 7 que difieren
solo en la decimosexta cifra de un valor en pesos constantes; ninguna distinta.** Esta comprobación corre en
cada pull request.

Además se simuló un corte nuevo de punta a punta: se quitó septiembre de 2026, el flujo lo volvió a descargar de
la SDP (archivos idénticos, misma huella) y regeneró todo; las tablas Gold salieron idénticas a las publicadas y
`reproducir.py` dio «todo coincide».

## Uso manual

```text
python scripts/actualizar_desde_sdp.py --solo-buscar   # qué hay publicado y qué falta
python scripts/actualizar_desde_sdp.py                 # descarga y regenera todo si hay algo nuevo
python scripts/validar_scraper.py                      # el scraper reproduce Silver
```

También se puede lanzar el flujo a mano desde el botón «Actualizar cifras» del README, o en GitHub: **Actions → Actualizar desde la SDP → Run workflow**.

## Dónde corre: un PC del equipo (la SDP bloquea a GitHub)

La primera prueba en los servidores de GitHub mostró que **sdp.gov.co no responde desde fuera de Colombia**
(IPv4 e IPv6 sin conexión; `Network is unreachable`). Por eso el flujo corre en un PC del equipo registrado como
**ejecutor propio** («self-hosted runner»). El botón «Run workflow» se puede usar desde cualquier lugar, incluso el
celular, pero el trabajo lo hace ese PC, que debe estar encendido y con internet. Si un lunes está apagado, el
trabajo espera en cola y corre cuando el PC se conecte, o basta con usar el botón después.

Sin ejecutor propio el flujo corre en GitHub y **falla en rojo en un minuto, diciendo que no hay conexión con la
SDP**: nunca da un falso «sin cortes nuevos».

### Instalarlo (una sola vez, unos 10 minutos, en Windows)

Requisitos en el PC: Git para Windows (trae Git Bash) y conexión a internet. Python, Node y las librerías los
instala el propio flujo.

1. En GitHub: **Settings → Actions → Runners → New self-hosted runner**, sistema **Windows**, arquitectura **x64**.
2. GitHub muestra unos comandos para PowerShell. Ejecútelos en orden en el PC, en una carpeta como `C:\actions-runner`:
   descargan el ejecutor y lo registran con un código temporal que GitHub genera en esa misma página (no lo
   comparta). Cuando pregunte si instalarlo como servicio, responda **Y**: así arranca solo al prender el PC.
3. En GitHub: **Settings → Secrets and variables → Actions → pestaña Variables → New repository variable**:
   nombre `EJECUTOR_SDP`, valor `self-hosted`.
4. Pruebe con el botón del README: **Run workflow → Run workflow**. En la pestaña Actions debe aparecer
   «1/3 Buscando publicaciones en sdp.gov.co… 16 archivos publicados».

Para volver a correr en GitHub, borre la variable `EJECUTOR_SDP`.

### Encenderlo y actualizar con un doble clic

Si el ejecutor no quedó instalado como servicio, se apaga al reiniciar el PC. En la raíz del proyecto está
**`Actualizar cifras.cmd`**. Con un doble clic:

1. si el ejecutor no está encendido, lo abre en una ventana aparte («Ejecutor GitHub - no cerrar»), con Git
   Bash en el PATH, que el flujo necesita;
2. lanza el flujo «Actualizar desde la SDP» (con GitHub CLI, `gh`; si no está instalado, abre la página del
   flujo para pulsar **Run workflow**);
3. abre la página del flujo para ver el avance.

Supone que el ejecutor está en `C:\actions-runner`, como en el paso 2. Para tenerlo a mano: clic derecho →
**Enviar a → Escritorio (crear acceso directo)**.

**Seguridad.** El repositorio es público. Este flujo solo se dispara por la programación semanal o por el botón
(que exige permiso de escritura); nunca por pull requests, de modo que el código de un tercero no llega a ejecutarse
en el PC del equipo. La revisión automática de los PR sigue corriendo en los servidores de GitHub.

## Requisito en GitHub (una sola vez)

Para que el flujo pueda abrir el pull request, quien administre el repositorio debe activar
**Settings → Actions → General → Workflow permissions → «Allow GitHub Actions to create and approve pull
requests»**. Si no está activo, el flujo deja igual la rama con los cambios y avisa para abrir el PR a mano.

Nota técnica: los pull requests que abre GitHub Actions no disparan otros flujos (es una regla de GitHub para
evitar ciclos). Por eso este flujo ejecuta él mismo las pruebas, la validación del scraper y la reproducción
completa antes de abrir el PR; y al hacer el merge, la revisión automática vuelve a correr en `main`.

## Qué puede requerir atención

- **Una entidad nueva** sin nombre normalizado: `normalizar_entidades.py` lo avisa en el registro del PR; hay
  que agregarla a `data/raw/Normalizacion_Entidades.xlsx`.
- **Un cambio de formato de la SDP** (nuevos encabezados u hojas): el flujo falla antes de abrir el PR y el
  registro dice en qué paso.
- **Un corte con Avance del Plan pero sin Gestión-Inversión todavía:** se incorpora el avance; el dinero de ese
  corte entra cuando la SDP publique su Excel (el flujo lo detecta la semana siguiente).

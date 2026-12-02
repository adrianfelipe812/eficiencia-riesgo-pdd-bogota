# Publicación del tablero en GitHub Pages

El flujo `.github/workflows/pages.yml` publica el tablero como página web, para abrirlo con un enlace (también
desde el celular) sin descargar el repositorio:

**https://adrianfelipe812.github.io/eficiencia-riesgo-pdd-bogota/** (lleva directo al tablero)

## Cuándo se publica

Solo se publican versiones verificadas. Cada vez que llega un cambio a `main`, primero corre la
[revisión automática](REVISION_AUTOMATICA.md); si termina bien, el flujo de Pages publica esa misma versión.
Si la revisión falla, la página sigue mostrando la última versión que sí pasó. También se puede publicar a
mano desde la pestaña «Actions» → «Publicar tablero en GitHub Pages» → «Run workflow».

## Qué se publica

| En el sitio | De dónde sale | Para qué |
|---|---|---|
| `tablero/index.html` | `tablero/index.html` | El tablero, con sus datos incluidos |
| `data/raw/avance_plan/` | igual en el repositorio | Excel de Avance del Plan que descargan los botones de la barra lateral |
| `data/raw/gestion_inversion/` | igual en el repositorio | Excel de Gestión-Inversión y PDF por entidad que descargan esos botones |
| `index.html` | se crea al publicar | Redirige al tablero |

En total, unos 45 MB. No se publican el código, las tablas Gold, el tablero SEGPLAN de la clase ni la
tabla de normalización de entidades. El repositorio ya es público; la página solo hace más fácil abrir el
tablero.

## Activación (una sola vez)

Quien administre el repositorio en GitHub:

1. **Settings → Pages**.
2. En **Build and deployment → Source**, elegir **GitHub Actions**.
3. Ir a **Actions → Publicar tablero en GitHub Pages → Run workflow** (rama `main`) para la primera
   publicación, o esperar al siguiente cambio en `main`.

A los pocos minutos la dirección de arriba muestra el tablero. Si el paso 2 no se hace, el flujo falla en
«Publicar» con un aviso de que Pages no está activado; no afecta nada más.

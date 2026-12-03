# Revisión automática en GitHub

Cada vez que alguien abre o actualiza un pull request, y cada vez que llega un cambio a `main`, GitHub
ejecuta la revisión definida en `.github/workflows/revision.yml`. El resultado aparece en el PR como una
marca verde (todo bien) o roja (algo falló), con el detalle de cada paso en la pestaña «Checks».

## Qué revisa

| Paso | Qué comprueba | Si falla |
|---|---|---|
| 1. Pruebas automáticas | `python -m pytest -q` | Alguna función dejó de hacer lo esperado |
| 2. Plantilla del tablero | Reconstruye `tablero/plantilla_foco.html` con los `scripts/ajustar_*.py`, revisa la sintaxis del programa con Node y confirma que coincide con la que está en el repositorio | Un ajuste tiene un error que dejaría el tablero en blanco, o se cambió un script sin regenerar la plantilla |
| 3. Muestra contra la SDP | `python scripts/validar_muestra.py`: metas y actividades del tablero frente a los Excel originales | Una cifra del tablero no coincide con la fuente |
| 4. Scraper | `python scripts/validar_scraper.py`: el scraper del repositorio reproduce Silver desde los Excel originales | Un cambio en `pdd/sdp.py` altera cómo se leen los archivos de la SDP |
| 5. Reproducción completa | `python scripts/reproducir.py`: huellas de los archivos de entrada, reconstrucción de Gold, controles de calidad, auditoría contra los originales y tablero publicado | Las tablas o el tablero publicados no salen de los datos y el código del repositorio |

Se usan Python 3.14 y las versiones exactas de `requirements.txt`, las mismas con las que se generaron
los resultados. La revisión completa tarda unos minutos, sobre todo por el paso 4, que vuelve a entrenar el
modelo. Si llega un cambio nuevo al mismo PR, la revisión anterior se cancela.

## Qué hacer si sale en rojo

1. Abra el PR, pestaña «Checks», y mire qué paso falló y su mensaje.
2. Reproduzca el paso en su equipo con el mismo comando de la tabla.
3. Lo más común: se cambió un script del tablero y no se regeneró. Se corrige con:

```text
python scripts/construir_plantilla.py
python scripts/generar_tablero.py
```

   Si se cambiaron datos o código de Gold, además `python scripts/construir_gold.py`.

## Bloquear el merge si la revisión falla (opcional)

Por defecto GitHub muestra el resultado pero deja hacer merge. Para exigir la marca verde, quien
administre el repositorio debe ir a **Settings → Branches → Add branch ruleset** (o *branch protection
rule*) para `main`, activar **Require status checks to pass** y elegir «Pruebas, tablero y reproducción».

## Costo

En un repositorio público GitHub Actions es gratis. En uno privado, el plan gratuito incluye 2.000 minutos
al mes; cada revisión usa unos pocos.

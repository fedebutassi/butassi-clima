# butassi-clima

Stories de clima (1080×1920) para @butassihnos: pronóstico semanal y alertas del SMN para la zona
de Butassi Hermanos (Río Tercero y Corralito, Tercero Arriba; también Río Segundo y Calamuchita).

## Requisitos
- Python 3 con `playwright` y Chromium (`pip install playwright && playwright install chromium`).
- Fuente Inter instalada (si no está, usa la del sistema).
- Acceso de red a `ssl.smn.gob.ar` (pronóstico). Las alertas se leen con el navegador de Claude Desktop.

## Pronóstico semanal
```
./semana.sh            # -> salida/semana/1-clima-semana.png, 2-dia-por-dia.png, 3-planificar.png
```
Fuente: datos abiertos del SMN (pron5d), estación PILAR_OBS (la más cercana a la zona; no hay punto en Río Tercero).
Es salida de modelo numérico: sin probabilidades ni "tormenta"; las piezas lo dicen en el pie.

## Alertas
1. Abrir https://www.smn.gob.ar/alertas_area?loc=811 en el navegador integrado y ejecutar `smn_alertas.js`.
2. Guardar el resultado como `alertas_raw.json`.
3. `./alerta.sh alertas_raw.json AAAA-MM-DD` → una story por alerta de hoy/mañana que toque la zona foco.

smn_alertas.js no usa token: lee las páginas públicas de cada área (tarda hasta ~30 s).

Niveles: 3 amarilla · 4 naranja · ≥5 roja. Eventos según el catálogo del propio SMN (41 tormentas, 37 lluvias, 39 viento…).
La descripción solo usa datos del texto oficial (mm, ráfagas, granizo).

## Pizarra diaria (story 1080×1920)
```
python3 pizarra.py pizarra.json            # -> salida/pizarra/pizarra-AAAA-MM-DD.png
```
Mismo diseño que la pizarra de siempre, logo más chico y @butassihnos junto a la web, todo dentro
de la zona segura de stories. Formato del JSON arriba de `pizarra.py`; ejemplo en
`tests/pizarra_2026-10-26.json`. Íconos y logo en `assets/pizarra/`, fuente Open Sans (OFL) en `assets/fonts/`.

## Resumen semanal (carrusel de feed, viernes)
```
./resumen.sh resumen.json   # -> salida/resumen/1-tapa.png, 2-precios.png, 3..-tema.png, N-cierre.png
```
Placas 1080×1350 (4:5): tapa, pizarra de Rosario lunes vs. viernes, 0 a 2 temas y cierre.
Sigue el design system de Butassi Hnos. (verdes de marca, dorado Cosecha como acento, tarjetas blancas)
con foto de fondo y lavado verde. Fondos en `assets/fondos/` (ver su README); si falta uno, usa `campo.jpg`.
`resumen.json` lo arma la tarea programada del viernes con datos verificados en fuente primaria;
el formato está documentado arriba de `resumen.py`. La variación de precios la calcula el script.
Si un texto es demasiado largo o no entra en la placa, el script termina con error y dice qué acortar.
Para probar: `./resumen.sh tests/resumen_muestra.json` (sale marcada "MUESTRA · NO PUBLICAR").

## Reel de lluvia (video 1080×1920, MP4)
```
./reel.sh datos/lluvia_AAAA-MM-DD.json            # -> salida/lluvia/<fecha>/reel.mp4 y reel-portada.png
./reel.sh datos/lluvia_AAAA-MM-DD.json escenas    # una imagen fija por escena, para revisar antes
./reel.sh datos/lluvia_AAAA-MM-DD.json cuadros    # una captura por segundo
```
Mismo JSON y misma identidad que el carrusel de `lluvia_madrugada.py`, como reel de 23 s a 30 fps hecho con
Remotion (carpeta `reel/`). Escenas: gancho, mapa, ranking, qué pasó y cierre con el pluviómetro. Sin audio:
la música se agrega en Instagram. Todo el texto va dentro de la zona segura (y 250–1500, márgenes 80/130 px).

- `reel/preparar.py` valida el JSON y arma los datos del video: usa las coordenadas de `lluvia.py` y
  `lluvia_madrugada.py`, el `bbox` si viene, la misma fórmula de los círculos y ubica las etiquetas del mapa
  para que no se pisen (si algo se toca, avisa). Si falta `bajada`, `cierre_ranking` o `nota_mapa`, omite ese
  elemento y lo avisa. Una localidad nueva se agrega en `COORDS` / `SIN_ESTACION`, igual que para el carrusel.
- Requisitos: Node 18+ (la primera vez `reel.sh` corre `npm install`) y Python 3 con lo mismo del carrusel.
  Usa el Chrome/Chromium instalado; otro navegador se indica con `REMOTION_BROWSER=/ruta`.
- Fuentes: Inter (paquete `@fontsource/inter`) y Open Sans de `assets/fonts/`, cargadas antes de renderizar.
- Para ver y ajustar en vivo: `cd reel && npm run studio` (usa `src/ejemplo.json`, datos de prueba).

## Archivos
- `parse_smn.py` resumen diario del pron5d · `alertas.py` alertas → datos de story · `render.py` plantillas y PNG
- `mapa.py` mapa de departamentos (geometrías IGN en `assets/`) · `assets/logo.png` logo · `assets/icons/` Lucide (ISC)
- `tests/` datos reales de ejemplo (21/10/2026) para probar sin red.

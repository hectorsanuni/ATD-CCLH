# CLAUDE.md — ConcertFinder (ATD-CCLH)

Proyecto de grupo (4 personas) de **Adquisición y Tratamiento de Datos (ATD), UPV 2026/27**.
ConcertFinder agrega conciertos de una ciudad (por defecto Valencia) desde varias fuentes, los limpia y los unifica en un único dataset.

## Estado y entrega actual

- **Entrega 3** ("Entregable Proyecto III"): lunes **23/11/2026 23:55** en PoliformaT, en PDF. Alcance: fase 1 (adquisición) + fase 2 (limpieza/normalización). SQLite, servidor y panel son del Proyecto IV: no adelantarlos.
- Rama de trabajo: `entrega3`. Las primeras pruebas del grupo están en `prototipos/` y **no forman parte** del flujo de `main.py`.
- `main.py` y `config.py` ya están escritos. Los paquetes `adquisicion/` y `limpieza/` existen pero están vacíos (solo `__init__.py`): hay que implementar sus módulos según la estructura de abajo.
- El plan detallado, con checklist y calendario, está en `docs/entregable3/PLAN.md`, y la rúbrica oficial literal en `docs/entregable3/RUBRICA.md`. **Leer los dos antes de trabajar.**
- Resumen de la rúbrica (10 pt): descripción **+ flujo de datos** (5), ejecución como **un único flujo** con el scraping conectado al resto de módulos (4), filtrado para homogeneizar (1). Restan −10 cada uno: no ser PDF, faltar nombres y apellidos de los integrantes, faltar índices (de secciones y de tablas/figuras), faltar la sección de IA con los modelos concretos.

## Contexto

`docs/` (ver `docs/README.md`):
- `entregable3/PLAN.md` y `RUBRICA.md`: plan y rúbrica de esta entrega. `PLAN.md` usa las rutas de la carpeta original de la asignatura; las equivalencias están en `docs/README.md`.
- `entregable2/codigo/`: scripts de adquisición del Entregable 2 (Conciertos.club, Ticketmaster, Last.fm + MusicBrainz). **Son el punto de partida** de `adquisicion/`.
- `entregable2/Entregable2_ATD.md`: el **modelo común de datos** (tabla 5) y la descripción de las fuentes.
- Los `.docx` tienen una versión `.md` al lado.

`material_clase/` (**solo en local**, en `.gitignore`):
- `practicas/` (L1–L7) y `teoria/` (UD1–UD5): **de aquí salen las herramientas que podemos usar**. Cada PDF tiene un `.txt` al lado para buscar con grep. Si la carpeta no está, ver `material_clase/README.md`.

## Estructura objetivo

```
main.py                  único punto de entrada
config.py                ciudad, rutas data/*, claves (.env), User-Agent, pausas entre peticiones
adquisicion/
  conciertosclub.py      obtener(ciudad) -> list[dict]   (requests + BeautifulSoup)
  ticketmaster.py        obtener(ciudad) -> list[dict]   (Discovery API, con paginación)
  enriquecimiento.py     obtener(artistas) -> dict[artista, info]  (Last.fm + MusicBrainz, con caché)
limpieza/
  normalizar.py          texto, fechas, precios, ciudad, recinto
  generos.py             correspondencias -> taxonomía común
  deduplicar.py          duplicados dentro de una fuente y entre fuentes
  limpiar.py             ejecutar(eventos_cc, eventos_tm, info_artistas, ciudad) -> (DataFrame, informe)
data/raw/                respuestas sin tocar, con fecha en el nombre (en .gitignore)
data/intermedio/         salida de la fase 1, la que reutiliza --sin-descarga (en .gitignore)
data/processed/          eventos_limpios.csv/.json + informe_calidad.json
docs/                    entregables, plan interno, plan + rúbrica de la entrega (y el documento PDF)
prototipos/              primeras pruebas del grupo, fuera del flujo
material_clase/          prácticas y teoría (solo en local)
tasks/                   lessons.md (y todo.md si hace falta)
```

Contrato que espera `main.py`:
- Los eventos llevan la clave `"artista"`.
- `info_artistas[a]` lleva `lastfm_ok` y `mb_ok`.
- El `informe` lleva `pasos` (lista de `{paso, antes, despues}`) y `duplicados_fusionados`.
- El DataFrame lleva `precio_min` y `genero` (con `"Otros"` como valor por defecto).

Modelo común (fase 2): `id_evento, fuente, artista, artista_norm, mbid, fecha_hora, ciudad, recinto, genero, precio_min, precio_max, oyentes_lastfm, url`.

## Comandos

```bash
pip install -r requirements.txt      # requests, beautifulsoup4, pandas
cp .env.example .env                  # rellenar TICKETMASTER_API_KEY y LASTFM_API_KEY
python main.py                        # fase 1 + fase 2
python main.py --sin-descarga         # solo la limpieza, con la última descarga (no gasta llamadas a las APIs)
python main.py --ciudad Madrid
```

## Reglas del proyecto

- **Usar las herramientas vistas en clase** y decir de qué práctica o tema sale cada una (tabla de la sección 1b de `PLAN.md`): `requests` (`params`, `headers`, `timeout`, `raise_for_status`), BeautifulSoup (`find_all`, `select`, `get_text`), `json`/`csv`, `re`, `datetime`, pandas, distancias Levenshtein y Jaccard (UD3) para los duplicados, y OpenRefine para explorar los géneros. Nada de librerías exóticas si hay una opción vista en clase. Selenium no hace falta: Conciertos.club sirve el HTML completo.
- **Marcar el código generado con IA:** `# INICIO BLOQUE GENERADO CON IA (<modelo concreto>, Anthropic) — revisado por el grupo` … `# FIN BLOQUE GENERADO CON IA`. Es obligatorio por la rúbrica (−10 si falta), y cada miembro tiene que poder defender su parte.
- **Claves:** solo en `.env`, que nunca se sube. Se leen con `config.clave_obligatoria(...)`. No escribir claves en el código ni en los crudos.
- **Cortesía HTTP:** usar `config.HEADERS` y `config.TIMEOUT`, y respetar las pausas de `config` (Ticketmaster 5 peticiones/s, MusicBrainz 1 petición/s, 2 s entre páginas de scraping). Las consultas a artistas pasan por la caché (`config.CACHE_ARTISTAS`).
- **Robustez:** si a un evento le falta un campo, se devuelve `None` en vez de romper el programa (patrón `getTitle` de la L2).
- **Trazabilidad:** cada filtro de la fase 2 anota cuántas filas entran y salen en el informe. Esas cifras forman la tabla "antes/después" del documento.
- Código, comentarios y mensajes por consola en **español**, con un estilo sencillo y fácil de explicar en la defensa.

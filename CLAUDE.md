# CLAUDE.md — ConcertFinder (ATD-CCLH)

Proyecto de grupo (4 personas) de **Adquisición y Tratamiento de Datos (ATD), UPV 2026/27**.
ConcertFinder agrega conciertos de una ciudad (por defecto Valencia) desde varias fuentes, los limpia y los unifica en un único dataset.

## Estado y entrega actual

- **Entrega 3** ("Entregable Proyecto III"): lunes **23/11/2026 23:55** en PoliformaT, en PDF. Alcance: fase 1 (adquisición) + fase 2 (limpieza/normalización). SQLite, servidor y panel son del Proyecto IV: no adelantarlos.
- Rama de trabajo: `entrega3`. Las primeras pruebas del grupo están en `prototipos/` y **no forman parte** del flujo de `main.py`.
- **Fase 1 (adquisición) hecha y probada:** `main.py` + `adquisicion/` (reescritos de forma sencilla el 23/11). **Fase 2 hecha y probada:** `limpieza/limpiar.py` (un solo fichero, sin taxonomía de géneros: se usan los tags de Last.fm).
- **Forma de trabajar:** el grupo tiene que poder entender y defender cada línea. Código al nivel de las prácticas L1–L4 (funciones cortas, sin helpers genéricos ni abstracciones), un fichero cada vez, explicado bloque a bloque antes de pasar al siguiente. Ante la duda, la versión más simple.
- Ejemplo real de la fase 1 (crudo → extractores → resultado) en `docs/entregable3/ejemplos/`.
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

## Estructura

```
main.py                  único punto de entrada: lee .env (cargar_env), pide la ciudad con input() y encadena las fases
adquisicion/             cada módulo es independiente (sus URLs y cabeceras) y se puede probar solo: python adquisicion/<x>.py
  conciertosclub.py      obtener(ciudad) -> list[dict]   (requests + BeautifulSoup, microdatos schema.org)
  ticketmaster.py        obtener(ciudad) -> list[dict]   (Discovery API, paginación, locale=*)
  enriquecimiento.py     obtener(artistas) -> {artista: {oyentes, tags, mbid}}  (Last.fm + MusicBrainz, caché)
limpieza/limpiar.py      unir() -> DataFrame común; 5 filtros opcionales (FILTROS, el usuario elige en main); guardar()
data/raw/                respuestas sin tocar con fecha en el nombre + cache_artistas.json (en .gitignore)
data/processed/          eventos_limpios.csv + informe_filtros.csv (filas antes/después de cada filtro)
docs/                    entregables, plan interno, plan + rúbrica de la entrega (y el documento PDF)
prototipos/              primeras pruebas del grupo, fuera del flujo
material_clase/          prácticas y teoría (solo en local)
tasks/                   lessons.md (y todo.md si hace falta)
```

Salida de la fase 1 (lo que recibirá la limpieza; los datos llegan SIN limpiar):
- Conciertos.club: `fuente, artista, fecha ('2026-11-24T20:00'), sala, ciudad ('Valencia, Valencia'), estilo ('/ Rock/...'), precio ('18/23€', '' o None), url`
- Ticketmaster: `fuente, artista, titulo, fecha ('2026-12-07'), hora ('20:30:00'), sala, ciudad, genero, precio_min, precio_max, url`
- `info_artistas`: `{artista: {"oyentes": int|None, "tags": [str], "mbid": str|None}}`

Tabla de la fase 2 (`unir`): `fuente, artista, titulo, fecha (AAAA-MM-DD), hora (HH:MM), sala, ciudad (municipio), precio_min, precio_max, url, tags_lastfm, oyentes, mbid`.
Decisiones: fecha de Conciertos.club sacada del número POSIX de la url cuando lo hay (la web repite startDate en conciertos con varias fechas); repetidos por fuente+artista+fecha+hora+sala (con hora para no juntar los 'Candlelight'); entre fuentes por artista normalizado + fecha, se queda el de Conciertos.club.

## Comandos

```bash
pip install -r requirements.txt      # requests, beautifulsoup4, pandas
cp .env.example .env                  # rellenar TICKETMASTER_API_KEY y LASTFM_API_KEY
python main.py                        # desde la carpeta del proyecto; pregunta la ciudad (Enter = Valencia)
printf '\n\n\n\n\n\n' | python main.py   # sin interacción: Enter a la ciudad y a los 5 filtros
python adquisicion/conciertosclub.py  # probar un módulo solo (los de API necesitan el .env cargado)
```

La primera ejecución para una ciudad tarda ~15 min (MusicBrainz: 1 petición/s y muchos 503); después, la caché la deja en ~1 min.

## Reglas del proyecto

- **Usar las herramientas vistas en clase** y decir de qué práctica o tema sale cada una (tabla de la sección 1b de `PLAN.md`): `requests` (`params`, `headers`, `timeout`, `raise_for_status`), BeautifulSoup (`find_all`, `select`, `get_text`), `json`/`csv`, `re`, `datetime`, pandas, distancias Levenshtein y Jaccard (UD3) para los duplicados, y OpenRefine para explorar los géneros. Nada de librerías exóticas si hay una opción vista en clase. Selenium no hace falta: Conciertos.club sirve el HTML completo.
  - Antes de añadir una herramienta, comprobar si sale en `material_clase/` (grep en los `.txt`) y avisar si no sale. Robots.txt (`urllib.robotparser`) se quitó por esto.
  - Aceptadas aunque no salen en clase (justificarlas en el documento): `unicodedata` (quitar tildes) y `pathlib` (rutas).
- **Marcar el código generado con IA:** `# INICIO BLOQUE GENERADO CON IA (<modelo concreto>, Anthropic) — revisado por el grupo` … `# FIN BLOQUE GENERADO CON IA`. Es obligatorio por la rúbrica (−10 si falta), y cada miembro tiene que poder defender su parte.
- **Claves:** solo en `.env`, que nunca se sube. `main.cargar_env()` las pasa a variables de entorno y cada módulo las lee con `os.getenv(...)`. No escribir claves en el código ni en los crudos, y **no imprimir el error completo de `requests`** en peticiones con clave (incluye la URL con la clave).
- **Cortesía HTTP:** User-Agent identificativo, `timeout`, pausas (Ticketmaster 0,25 s; MusicBrainz 1,1 s + reintento si responde 503). Las consultas de artistas pasan por la caché `data/raw/cache_artistas.json`.
- **Robustez:** si a un evento le falta un campo, se devuelve `None` en vez de romper el programa (patrón `getTitle` de la L2).
- **Trazabilidad:** cada filtro de la fase 2 anota cuántas filas entran y salen en el informe. Esas cifras forman la tabla "antes/después" del documento.
- Código, comentarios y mensajes por consola en **español**, con un estilo sencillo y fácil de explicar en la defensa.

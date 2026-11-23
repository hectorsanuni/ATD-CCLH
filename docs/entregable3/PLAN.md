# Plan — Entregable Proyecto III (ATD, ConcertFinder)

**Entrega:** lunes 23/11/2026 a las 23:55 en PoliformaT ("Entregable Proyecto III", la sube un solo miembro).
**Alcance:** fases 1 y 2 del plan interno, es decir, la adquisición completa (APIs + scraping) y la limpieza/normalización. SQLite (fase 3), cliente/servidor y panel quedan para el Proyecto IV.
**Punto de partida:** los 3 scripts del Entregable 2 (`2º/ATD/Proyecto/Entregable2/codigo/`). Lo que hay ahora en `main` de ATD-CCLH (`scrp1.py`, `test_lastfm.py`...) no se tiene en cuenta.

---

## 1. Qué puntúa la rúbrica y cómo lo cubrimos

| Criterio | Puntos | Cómo lo cubrimos |
|---|---|---|
| Fichero PDF | −10 si no | Se genera el .docx y se exporta a PDF. Antes de subir, comprobar que el archivo es .pdf |
| Integrantes | −10 si no | Portada y sección 1 con los 4 nombres completos |
| Índices | −10 si no | Índice de secciones, de tablas y de figuras (actualizar campos en Word antes de exportar) |
| Credenciales IA | −10 si no | Sección con una tabla: qué hizo la IA, con qué modelo concreto y qué revisamos nosotros. Bloques de código marcados `# INICIO/FIN BLOQUE GENERADO CON IA` |
| Descripción del proyecto | 0 / 2 / **5** | Para sacar el 5 hay que explicar el proyecto **y el flujo de los datos**: fuentes → crudo → limpieza → dataset unificado. Con un diagrama |
| Justificación del funcionamiento | 0–**4** | Para el 4 hace falta que todo se ejecute **como un único proyecto con un flujo lógico**: un solo `python main.py` que encadena scraping → APIs → limpieza. El scraping tiene que estar **conectado** con lo demás (los artistas scrapeados se enriquecen con Last.fm/MusicBrainz y se cruzan con Ticketmaster). Capturas de una ejecución completa |
| Filtrado de datos | 0 / **1** | Fase 2: filtros y normalización con pandas para homogeneizar. Tabla "antes/después" de cada filtro |

Máximo: 10 puntos. Los cuatro primeros solo restan; los puntos salen de descripción + flujo (5), funcionamiento conjunto (4) y filtrado (1).

---

## 1b. Herramientas vistas en la asignatura (y dónde las usamos)

Revisado el 19/11 sobre las prácticas L1–L7 y la teoría UD1–UD5 (descargadas de PoliformaT a `2º/ATD/Prácticas` y `2º/ATD/Teoría`). La idea es usar **lo de clase** y nombrarlo en el documento, para que se vea el vínculo con la asignatura y cada uno pueda defender el código.

| Herramienta | Dónde se ve | Uso en esta entrega |
|---|---|---|
| `requests.get` con `headers`, `params`, `timeout`; `raise_for_status()` + `try/except requests.exceptions.HTTPError` | L1, UD2 s1 | Todas las descargas. `params=` para la consulta a Ticketmaster/Last.fm/MusicBrainz |
| Cabeceras de respuesta (`Content-Type`, límites de peticiones) | L1, L4 | Comprobar el tipo y respetar el límite de peticiones (Ticketmaster 5/s, MusicBrainz 1/s) |
| BeautifulSoup: `find`, `find_all`, `select`, `get_text`, `class_`, `"html.parser"` | L2, UD2 s3 | Scraper de Conciertos.club (ya lo usa: `find_all(itemtype=MusicEvent)`, `select_one("span.precio_wrap")`) |
| Funciones de scraping que **capturan errores** (tipo `getTitle`) | L2 ej. 7 | Si un evento no tiene sala/precio no se rompe el scraper: devuelve `None` |
| Módulo `csv` y `json` (`json.loads`, `json.dumps(indent=4)`) | L2 ej. 6, L4, UD1 | Guardar crudos y procesados |
| Selenium (`find_element`, `click`, bucle "cargar más") | L3, UD2 s4 | **No hace falta**: Conciertos.club sirve el HTML completo. Se dice en el documento como decisión justificada |
| API REST con clave/token en cabecera o parámetro, JSON | L4, UD2 s5 (AEMET) | Ticketmaster (`apikey`), Last.fm (`api_key`), MusicBrainz (sin clave, User-Agent) |
| `re`, `strip`, `split` | UD3 p12, L2 ej. 5 | Precios ("10€", "Desde 15 €"), recinto ("Loco Club. Valencia"), espacios |
| `datetime` y formatos de fecha (DD/MM/AAAA, ISO, POSIX) | UD3 p11 | Unificar fechas de las dos fuentes |
| Distancias de cadenas: Hamming, **Levenshtein**, coseno, **Jaccard** (`difflib`, `textdistance`) | UD3 p6–8, p12 | Duplicados entre fuentes: Levenshtein normalizado para nombres casi iguales y Jaccard por palabras para "Hombres G - Los Mejores Años…" frente a "Hombres G" |
| pandas: `drop_duplicates`, `fillna`, `astype`, filtrado `df[cond]`, columnas nuevas | UD3 p13–14 | Todo el pipeline de limpieza |
| OpenRefine: facet, transform, **cluster and edit** | L6, UD3 p15–17 | Explorar los estilos de Conciertos.club y los géneros de Ticketmaster, agrupar variantes con *cluster* y usar el resultado para escribir la tabla de `generos.py`. Captura para el documento |
| Flask (`@app.route`, `jsonify`) y sockets UDP/TCP | L5, L7, UD5 | **No entra ahora**: es el Proyecto IV (servidor de consultas) |

---

## 2. Estructura del código (repo ATD-CCLH, rama nueva `entrega3`)

```
ATD-CCLH/
├── main.py                  ← único punto de entrada: python main.py
├── config.py                ← ciudad, rutas y claves (leídas de .env)
├── adquisicion/
│   ├── conciertosclub.py    ← scraping (requests + BeautifulSoup)
│   ├── ticketmaster.py      ← Discovery API con paginación
│   └── enriquecimiento.py   ← Last.fm + MusicBrainz, con caché
├── limpieza/
│   ├── normalizar.py        ← texto, fechas, precios, ciudad, recinto
│   ├── generos.py           ← correspondencias → taxonomía común
│   ├── deduplicar.py        ← duplicados entre fuentes
│   └── limpiar.py           ← pipeline pandas: crudo → eventos limpios
├── data/raw/                ← respuestas sin tocar, con fecha en el nombre
├── data/processed/          ← eventos_limpios.csv / .json + informe_calidad.json
├── requirements.txt
├── .env.example             ← TICKETMASTER_API_KEY, LASTFM_API_KEY (el .env real no se sube)
└── README.md                ← cómo instalar y ejecutar
```

Flujo de `main.py` (lo que se enseña en el documento):

```
1. conciertosclub.obtener()   → data/raw/conciertosclub_<fecha>.html  + lista de eventos
2. ticketmaster.obtener()     → data/raw/ticketmaster_p<n>_<fecha>.json + lista de eventos
3. enriquecimiento.obtener(artistas de 1 y 2)  → oyentes, tags y MBID por artista
4. limpiar.ejecutar(1, 2, 3)  → data/processed/eventos_limpios.csv
5. Resumen por pantalla: eventos por fuente, cuántos quita cada filtro, duplicados fusionados
```

Opciones útiles: `python main.py --sin-descarga` (reutiliza el último crudo, para no machacar las APIs mientras se prueba la limpieza).

---

## 3. Fase 1 — Adquisición

- [ ] **1.1** Crear la rama `entrega3` y la estructura de carpetas; `requirements.txt`, `.env.example`, `.gitignore` (`.env`, `__pycache__`)
- [ ] **1.2** Conciertos.club: pasar `adq_conciertosclub.py` a una función `obtener()` que devuelva lista de dicts y guarde el HTML crudo. Pausa entre peticiones, User-Agent, control de errores HTTP
- [ ] **1.3** Ticketmaster: pasar `adq_ticketmaster.py` a `obtener()`. **Paginación** (`size`, `page` hasta `totalPages`), filtros `countryCode=ES`, `city=Valencia`, `classificationName=music`; gestión de 429/5xx con reintento; guardar cada página cruda. Necesita la clave (`TICKETMASTER_API_KEY`)
- [ ] **1.4** Enriquecimiento: recibe los artistas **de las dos fuentes** (esto es lo que conecta el scraping con las APIs). Caché en `data/raw/cache_artistas.json` para no repetir consultas; MusicBrainz a 1 petición/s con User-Agent identificativo. Guardar oyentes, top tags y MBID
- [ ] **1.5** `main.py` que encadene 1.2 → 1.3 → 1.4 y muestre un resumen
- [ ] **1.6** Ejecutar todo una vez y guardar la salida de consola (`salida_main.txt`) para las capturas

**Hecho cuando:** `python main.py` termina sin errores desde un clon limpio y deja los crudos en `data/raw/`.

---

## 4. Fase 2 — Limpieza y normalización (el criterio "filtrado")

Todo con pandas. Cada paso anota cuántas filas entran y salen en `informe_calidad.json` (luego es la tabla del documento).

- [ ] **2.1** Pasar cada fuente al **modelo común** (tabla 5 del Entregable 2): `id_evento, fuente, artista, artista_norm, mbid, fecha_hora, ciudad, recinto, genero, precio_min, precio_max, oyentes_lastfm, url`
- [ ] **2.2** Filtros de registros:
  - quitar eventos ya pasados (fecha < hoy)
  - quitar registros sin artista o sin fecha
  - quitar lo que no es un concierto (en Ticketmaster salen entradas "VIP Packages", parking, etc.)
  - quedarse solo con la ciudad pedida
- [ ] **2.3** Normalización de campos:
  - `artista_norm`: minúsculas, sin tildes (`unicodedata`), sin signos, espacios simples
  - `fecha_hora`: todo a ISO 8601 en Europe/Madrid (Ticketmaster da UTC con `Z`, Conciertos.club da hora local)
  - precios: "10€", "10,50 €", "Gratis", "Desde 15€" → número en euros; vacío si no hay
  - ciudad: "València" → "Valencia"; recinto: "Loco Club. Valencia" → "Loco Club"
- [ ] **2.4a** OpenRefine (como en L6): cargar el CSV crudo unido, *facet* sobre estilo/género y *cluster and edit* para ver qué variantes hay. Captura para el documento
- [ ] **2.4** Géneros: diccionario de correspondencias en `generos.py` de los estilos de Conciertos.club ("Rock and roll/Garage", "Jazz/Swing"...), los `genre` de Ticketmaster y los tags de Last.fm → taxonomía común (Rock, Pop, Electrónica, Hip-hop, Jazz/Blues, Metal, Indie, Folk/Cantautor, Tributos/Versiones, Otros). Si la fuente no da género, se usa el tag de Last.fm
- [ ] **2.5** Duplicados:
  - dentro de una fuente: mismo artista_norm + fecha + recinto
  - entre fuentes: misma fecha + misma ciudad + artista parecido, con las distancias de UD3: Levenshtein normalizado (`textdistance` o `difflib.SequenceMatcher` ≥ 0,85) o Jaccard por palabras ≥ 0,5 para nombres con texto extra. Se fusionan en un registro con `fuente = "conciertos_club|ticketmaster"` y se completa el precio con el que lo tenga
  - revisar a mano una muestra de los emparejamientos y anotar si hay falsos positivos
- [ ] **2.6** Guardar `eventos_limpios.csv` y `.json` en `data/processed/` y sacar 2 o 3 cifras para el documento (eventos finales, % con precio, % con género, nº de duplicados fusionados) y un gráfico sencillo (eventos por género y fuente)

**Hecho cuando:** `python main.py` produce `eventos_limpios.csv` con el esquema común, sin eventos pasados, con precios numéricos y géneros de la taxonomía.

---

## 5. Documento (PDF)

Mismo estilo llano que el Entregable 2 simple. Se genera con un `build_docx.py` adaptado del Entregable 2 y se exporta a PDF.

1. Portada + índice de secciones, de tablas y de figuras
2. Integrantes
3. Descripción del proyecto y **flujo de los datos** (diagrama: fuentes → `data/raw` → limpieza → `eventos_limpios.csv` → (Proyecto IV) SQLite y servidor)
4. Funcionamiento: cómo se ejecuta (`python main.py`), qué hace cada módulo y en qué orden, captura de una ejecución completa
5. Adquisición: cifras por fuente (eventos, páginas, artistas enriquecidos)
6. Limpieza y filtrado: tabla de cada filtro con filas antes/después, ejemplos reales "antes → después" (precio, fecha, género, artista), duplicados encontrados
7. Resultado: muestra del dataset limpio y un gráfico
8. Estado y siguientes pasos (fases 3–5 para el Proyecto IV)
9. Uso de IA: tabla qué / modelo concreto / revisión
10. Referencias y enlace al repositorio

- [ ] **D.1** Capturas: ejecución de `main.py`, muestra del CSV crudo vs limpio, gráfico
- [ ] **D.2** Redactar y generar el .docx; actualizar campos de índices en Word
- [ ] **D.3** Exportar a PDF y revisar: integrantes, 3 índices, sección IA, que se abran las figuras
- [ ] **D.4** Subirlo a PoliformaT (un solo miembro) antes del lunes 23 a las 23:55

---

## 6. Calendario

| Día | Qué |
|---|---|
| Jue 19 | Validar plan, reparto en el grupo, rama `entrega3` con la estructura (1.1) |
| Vie 20 | Fase 1 completa (1.2–1.6) |
| Sáb 21 | Libre (o margen si algo se retrasa) |
| Dom 22 | Fase 2 completa (2.1–2.6) |
| Lun 23 | Documento, PDF y entrega (D.1–D.4). Subir antes de la noche |

Reparto sugerido (roles del plan interno): APIs (1.3, 1.4) · scraping (1.2, 2.2) · limpieza y duplicados (2.3–2.5) · `main.py`, documento y entrega (1.5, D.*).

---

## 7. Riesgos

- **Clave de Ticketmaster:** sin ella no hay segunda fuente y el cruce entre fuentes no se puede enseñar. Conseguirla el jueves.
- **Ticketmaster no publica precios en Valencia** (0 de 32 en el Entregable 2): el precio vendrá casi siempre de Conciertos.club. Hay que decirlo en el documento como hallazgo, no como fallo.
- **Pocos solapes entre fuentes** (salas pequeñas frente a recintos grandes): puede que haya muy pocos duplicados reales. También es un resultado; se enseña con los que haya.
- **Código de IA:** todo bloque generado se marca y cada miembro debe poder defender su parte (si no, la nota máxima del proyecto pasa a 3).
- **Repositorio privado:** la asignatura pide repositorio público al final; decidir si se hace público ya para enlazarlo en el documento.

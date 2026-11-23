**ConcertFinder**

Agregación, limpieza y consulta de conciertos en vivo de Valencia

**Entregable 2 — Propuesta formal y primera obtención de datos**

Héctor Sánchez Gómez

Candela Aparisi Franch

Candela Bonastre Godoy

Laura Monroig Morales

Adquisición y Transmisión de Datos (ATD) — Grado en Ciencia de Datos\
Universitat Politècnica de València · Curso 2026/2027\
2 de noviembre de 2026

**Índice de contenidos**

1\. Integrantes del grupo

2\. Descripción final del proyecto

2.1. Contexto y motivación

2.2. Objetivo principal

2.3. Objetivos específicos

2.4. Preguntas que el sistema permitirá responder

3\. Fuentes de datos

4\. Obtención de datos: demostración

4.1. Conciertos.club (web scraping)

4.2. Last.fm y MusicBrainz (APIs REST)

4.3. Ticketmaster Discovery API

4.4. Problemas encontrados y qué implican

5\. Arquitectura y modelo de datos

6\. Fases de desarrollo y planificación

7\. Riesgos y plan de contingencia

8\. Herramientas y tecnologías

9\. Uso de inteligencia artificial

10\. Referencias

**Índice de tablas**

Tabla 1. Integrantes del grupo

Tabla 2. Fuentes de datos del proyecto

Tabla 3. Muestra de los primeros eventos extraídos (datos reales, sin limpiar)

Tabla 4. Resumen de cobertura de la primera adquisición

Tabla 5. Modelo de datos común (esquema unificado)

Tabla 6. Fases de desarrollo y entregas

Tabla 7. Riesgos identificados y medidas de contingencia

Tabla 8. Uso de inteligencia artificial en este entregable

**Índice de figuras**

Figura 1. Agenda de Valencia en Conciertos.club, que es la página que scrapeamos (captura del 2/11/2026; se ha ocultado el aviso de cookies)

Figura 2. Ejecución real del scraper: 298 eventos extraídos

Figura 3. Respuesta JSON de Last.fm (artist.getInfo) para The Vintage Caravan: oyentes = 48 560

Figura 4. Respuesta JSON de MusicBrainz para el mismo artista; el MBID coincide con el que devuelve Last.fm

Figura 5. Ejecución real del enriquecimiento de los 25 primeros artistas

Figura 6. Respuesta JSON de la Ticketmaster Discovery API (events.json, música en Valencia)

Figura 7. Ejecución real del cliente de la Ticketmaster Discovery API: 32 eventos

Figura 8. Primer análisis de los datos obtenidos: estilos más frecuentes y distribución de precios

Figura 9. Arquitectura general de ConcertFinder

# 1. Integrantes del grupo

| **Nombre y apellidos** | **Titulación**                  |
|------------------------|---------------------------------|
| Héctor Sánchez Gómez   | Grado en Ciencia de Datos (UPV) |
| Candela Aparisi Franch | Grado en Ciencia de Datos (UPV) |
| Candela Bonastre Godoy | Grado en Ciencia de Datos (UPV) |
| Laura Monroig Morales  | Grado en Ciencia de Datos (UPV) |

Tabla 1. Integrantes del grupo

Cada fase se reparte entre los cuatro integrantes y todos deben poder explicar y defender cualquier parte del código. Para esta entrega, el repositorio del grupo ya tiene scripts de prueba de Last.fm y de scraping en ramas separadas.

# 2. Descripción final del proyecto

## 2.1. Contexto y motivación

La oferta de música en vivo de una ciudad está repartida entre muchas plataformas: grandes vendedores de entradas, agendas locales y webs de las propias salas. Para un aficionado es difícil verla toda junta, comparar precios o buscar por estilo y presupuesto. Además, cada fuente publica los datos de forma distinta: una API devuelve JSON con su propia clasificación de géneros y de precios, mientras que una agenda web los presenta en HTML con nombres de artista escritos de otra manera, estilos propios y campos vacíos. Integrar fuentes heterogéneas es el reto técnico central de ConcertFinder.

## 2.2. Objetivo principal

Diseñar e implementar un sistema que adquiera de forma automática datos de conciertos de Valencia desde fuentes heterogéneas (APIs REST y web scraping), los limpie y unifique en un modelo de datos común, los almacene en una base de datos y los ofrezca mediante una arquitectura cliente/servidor que responda a búsquedas con filtros (ciudad, fecha, precio máximo y estilo), acompañado de gráficas comparativas entre fuentes.

## 2.3. Objetivos específicos

- **OE1 · Adquisición por API.** Obtener los conciertos de gran formato de la Ticketmaster Discovery API, con paginación, clave de acceso y respeto del límite de peticiones.

- **OE2 · Web scraping.** Extraer la agenda de salas independientes de Conciertos.club con requests y BeautifulSoup, respetando su robots.txt y espaciando las peticiones.

- **OE3 · Enriquecimiento.** Completar cada artista con género y popularidad (oyentes) de Last.fm y con su identificador único de MusicBrainz.

- **OE4 · Limpieza y normalización.** Eliminar eventos pasados y registros incompletos; convertir precios a número en euros; unificar fechas, ciudades, nombres de artista y una taxonomía común de géneros; detectar los conciertos repetidos entre fuentes.

- **OE5 · Almacenamiento.** Guardar los datos normalizados en SQLite con un esquema común.

- **OE6 · Cliente/servidor.** Servidor (Flask y sockets TCP) que reciba una búsqueda con filtros y devuelva los conciertos en JSON.

- **OE7 · Visualización.** Gráficas comparativas: cobertura de cada fuente, precio por estilo y relación entre popularidad y precio.

## 2.4. Preguntas que el sistema permitirá responder

- ¿Qué conciertos hay en Valencia en un rango de fechas, de un estilo y por debajo de un precio?

- ¿Qué parte de la oferta cubre cada fuente y cuánto se solapan? ¿Qué eventos solo aparecen en la agenda local?

- ¿Hay relación entre la popularidad de un artista (oyentes en Last.fm) y el precio de su entrada?

- ¿Qué estilos son más frecuentes o más caros según la fuente?

# 3. Fuentes de datos

Las fuentes son públicas y gratuitas y de naturaleza distinta (dos APIs con clave, una API abierta y una web con HTML). En la sección 4 se demuestra con capturas el acceso real a cada una.

| **Fuente** | **Acceso** | **Datos que aporta** | **Requisitos** | **Estado (2/11/2026)** |
|----|----|----|----|----|
| Conciertos.club | Web scraping (requests + BeautifulSoup) | Artista, estilo, sala, ciudad, fecha, precio | HTML con microdatos schema.org; robots.txt permite /valencia | Obtenida: 298 eventos |
| Last.fm | API REST (JSON) | Etiquetas de género, oyentes, MBID | Clave gratuita | Obtenida: 18 de 25 artistas |
| MusicBrainz | API REST (JSON) | MBID y nombre canónico, país | Sin clave; 1 petición/s y User-Agent | Obtenida: 12 de 25 artistas |
| Ticketmaster Discovery | API REST (JSON) | Conciertos de gran formato, recinto, género, precio | Clave gratuita; 5 peticiones/s | Obtenida: 32 eventos |

Tabla 2. Fuentes de datos del proyecto

# 4. Obtención de datos: demostración

Hemos escrito un módulo de adquisición por fuente y lo hemos ejecutado el 2 de noviembre de 2026. Todos los datos crudos se guardan con la fecha de descarga, para poder repetir el proceso y revisar errores.

## 4.1. Conciertos.club (web scraping)

La agenda de Valencia (https://conciertos.club/valencia) es una página HTML. Antes de descargarla se consulta su robots.txt, que solo prohíbe /promotores y /flamenco, y se usa un User-Agent propio. Cada concierto viene marcado con microdatos schema.org (tipo MusicEvent), lo que permite extraer los campos con BeautifulSoup sin depender de la maquetación visual.

<figure>
<img src="media/image1.png" style="width:3.34646in;height:5.27997in" />
<figcaption><p>Figura 1. Agenda de Valencia en Conciertos.club, que es la página que scrapeamos (captura del 2/11/2026; se ha ocultado el aviso de cookies)</p></figcaption>
</figure>

<figure>
<img src="media/image2.png" style="width:5.90551in;height:2.25879in" />
<figcaption><p>Figura 2. Ejecución real del scraper: 298 eventos extraídos</p></figcaption>
</figure>

| **Fecha** | **Artista** | **Estilo** | **Sala** | **Precio** |
|----|----|----|----|----|
| 2026-11-02 21:00 | Eli Paperboy Reed | Soul/Funk | Loco Club. Valencia | no publicado |
| 2026-11-02 21:30 | Fruit Tones | Rock and roll/Garage | 16 Toneladas. Valencia | 10€ |
| 2026-11-03 20:00 | BLISS. TRIBUTO A MUSE | Versiones/Tributos | Loco Club. Valencia | 22€ |
| 2026-11-03 20:30 | DEEP FOREST | Electrónica/Dance | 16 Toneladas. Valencia | 30€ |
| 2026-11-04 19:30 | JAT JAZZ Concierto + Jam | Jazz/Swing | Black Note Club. Valencia | 10€ |
| 2026-11-04 20:30 | THE VINTAGE CARAVAN | Rock/Rock Alternativo | Loco Club. Valencia | 10€ |
| 2026-09-13 23:00 | Jam Black | Versiones/Tributos | Black Note Club. Valencia | 5€ |
| 2026-09-13 20:00 | Jam Session Hot Jazz | Jazz/Swing | Black Note Club. Valencia | 5€ |

Tabla 3. Muestra de los primeros eventos extraídos (datos reales, sin limpiar)

Resultado: 298 eventos de 36 salas distintas, entre el 13/09/2026 y el 28/12/2026. El precio aparece publicado en 264 eventos (89 %); de ellos, 244 se convierten directamente a número.

## 4.2. Last.fm y MusicBrainz (APIs REST)

Con los artistas extraídos de la agenda se consultaron ambas APIs para una muestra de 25 artistas, respetando el límite de 1 petición por segundo de MusicBrainz. Last.fm aporta etiquetas de género y número de oyentes (popularidad), y MusicBrainz un identificador único (MBID).

<figure>
<img src="media/image3.png" style="width:6.10236in;height:0.71512in" />
<figcaption><p>Figura 3. Respuesta JSON de Last.fm (artist.getInfo) para The Vintage Caravan: oyentes = 48 560</p></figcaption>
</figure>

<figure>
<img src="media/image4.png" style="width:6.10236in;height:0.59593in" />
<figcaption><p>Figura 4. Respuesta JSON de MusicBrainz para el mismo artista; el MBID coincide con el que devuelve Last.fm</p></figcaption>
</figure>

<figure>
<img src="media/image5.png" style="width:6.10236in;height:3.49461in" />
<figcaption><p>Figura 5. Ejecución real del enriquecimiento de los 25 primeros artistas</p></figcaption>
</figure>

| **Fuente** | **Consultas** | **Con resultado** | **Cobertura** |
|----|----|----|----|
| Conciertos.club (eventos con precio) | 298 | 264 | 89 % |
| Last.fm (artista encontrado) | 25 | 18 | 72 % |
| MusicBrainz (MBID encontrado) | 25 | 12 | 48 % |

Tabla 4. Resumen de cobertura de la primera adquisición

## 4.3. Ticketmaster Discovery API

Con la clave de API se descargaron 32 eventos de música de Valencia (Roig Arena, Sala Jerusalem, Sala Moon…), con paginación y guardando el JSON crudo. En esta consulta 0 eventos traen rango de precios: Ticketmaster no lo publica para estos conciertos, así que el precio dependerá sobre todo de Conciertos.club.

<figure>
<img src="media/image6.png" style="width:6.10236in;height:1.57326in" />
<figcaption><p>Figura 6. Respuesta JSON de la Ticketmaster Discovery API (events.json, música en Valencia)</p></figcaption>
</figure>

<figure>
<img src="media/image7.png" style="width:6.10236in;height:1.69151in" />
<figcaption><p>Figura 7. Ejecución real del cliente de la Ticketmaster Discovery API: 32 eventos</p></figcaption>
</figure>

## 4.4. Problemas encontrados y qué implican

<figure>
<img src="media/image8.png" style="width:6.10236in;height:1.99714in" />
<figcaption><p>Figura 8. Primer análisis de los datos obtenidos: estilos más frecuentes y distribución de precios</p></figcaption>
</figure>

- **Eventos pasados.** 16 eventos de la lista ya han pasado (fecha anterior al 2/11/2026), así que hay que filtrarlos.

- **Precio incompleto:** el precio falta en 34 eventos y en otros 20 viene en un formato que no es un simple número.

- **Nombres de artista:** Last.fm no encuentra los carteles dobles («Pagafantas + Teen Dwayne»), los tributos («BLISS. Tributo a Muse») ni las jam sessions. Hay que separar y normalizar el nombre del artista antes de enriquecer.

- **Ciudad:** hay salas fuera de la capital («Dublín. Gandía (Valencia)»), por lo que hay que distinguir entre ciudad y provincia al filtrar.

- **Géneros:** cada fuente usa estilos distintos («Pop-rock/Indie», «Rock/Rock Alternativo»…), lo que obliga a una taxonomía común de géneros.

# 5. Arquitectura y modelo de datos

El sistema sigue un flujo ETL (extracción, transformación y carga) y una capa de servicio cliente/servidor. Cada fuente tiene su módulo de adquisición, que guarda los datos crudos; un módulo común los transforma al modelo unificado y los carga en SQLite, que consulta el servidor.

<figure>
<img src="media/image9.png" style="width:6.10236in;height:2.09991in" />
<figcaption><p>Figura 9. Arquitectura general de ConcertFinder</p></figcaption>
</figure>

| **Campo** | **Tipo** | **Descripción y normalización** |
|----|----|----|
| id_evento | texto | Identificador interno único |
| fuente | texto | ticketmaster \| conciertos_club (ambas si el evento está duplicado) |
| artista / artista_norm | texto | Nombre original y normalizado (minúsculas, sin tildes ni signos; carteles dobles separados) |
| mbid | texto | Identificador de MusicBrainz, si se encuentra |
| fecha_hora | ISO 8601 | Unificada a la zona horaria Europe/Madrid |
| ciudad / recinto | texto | Nombres normalizados; distinción ciudad/provincia |
| genero | categoría | Taxonomía común (Rock, Pop, Electrónica, Hip-hop, Jazz/Blues, Metal, Otros…) |
| precio_min / precio_max | decimal (EUR) | Convertidos a número; nulo si la fuente no lo publica |
| oyentes_lastfm | entero | Popularidad del artista |
| url | texto | Enlace a la ficha original |

Tabla 5. Modelo de datos común (esquema unificado)

# 6. Fases de desarrollo y planificación

| **Fase** | **Contenido** | **Entrega** |
|----|----|----|
| 1\. Adquisición | Módulos por fuente (API, scraping), datos crudos con fecha de descarga. Primera versión hecha en este entregable. | Proyecto II / III |
| 2\. Limpieza y normalización | pandas (y OpenRefine para explorar): eventos pasados, precios, fechas, ciudades, géneros, duplicados entre fuentes. | Proyecto III |
| 3\. Almacenamiento | Carga en SQLite sin duplicados entre ejecuciones y con fecha de actualización. | Proyecto III |
| 4\. Cliente/servidor | Servidor Flask con endpoint /eventos con filtros y un servicio equivalente sobre sockets TCP con mensajes JSON. | Proyecto IV |
| 5\. Visualización | Gráficas de cobertura, precio por estilo y popularidad frente a precio. | Proyecto IV |
| 6\. Documentación y presentación | Portafolio, código en el repositorio y exposición oral. | Presentación |

Tabla 6. Fases de desarrollo y entregas

# 7. Riesgos y plan de contingencia

| **Riesgo** | **Impacto** | **Medida** |
|----|----|----|
| Eventos sin precio publicado (hoy: 34 de 298) | Medio en el filtro por precio | Tratar el precio como opcional e indicar «precio no disponible» |
| Cambio en el HTML de Conciertos.club | Alto en el scraper | Guardar el HTML crudo, aislar el parseo en una función y apoyarse en microdatos schema.org, que son más estables que las clases CSS |
| Límites de las APIs | Medio | Pausas entre peticiones y caché de las respuestas |
| Artistas que Last.fm/MusicBrainz no reconocen (hoy: 7 de 25) | Medio en la popularidad | Normalizar y separar nombres; dejar el campo vacío si no hay coincidencia fiable |
| Ticketmaster no publica precios en los eventos de Valencia (0 de 32) | Medio en el filtro por precio | Usar el precio de Conciertos.club y mostrar «precio no disponible» en el resto |
| Falsos duplicados entre fuentes | Medio | Comparar artista + fecha + ciudad y revisar una muestra a mano |

Tabla 7. Riesgos identificados y medidas de contingencia

# 8. Herramientas y tecnologías

Python 3 con requests, BeautifulSoup4, pandas, sqlite3, Flask, socket, matplotlib/plotly, OpenRefine para la exploración inicial, y Git/GitHub para el control de versiones.

# 9. Uso de inteligencia artificial

| **Elemento** | **Herramienta / modelo** | **Uso** |
|----|----|----|
| Redacción y estructura de este documento | Claude (Sonnet 5.5, Anthropic) | Borrador a partir de la propuesta del grupo y de los datos obtenidos; revisado por el equipo |
| Scripts de adquisición (scraping, Last.fm/MusicBrainz, Ticketmaster) | Claude (Sonnet 5.5, Anthropic) | Generación del código, ejecutado por el grupo; resultados verificados con las capturas |
| Diagrama de arquitectura y gráficas | Claude (Sonnet 5.5, Anthropic) con matplotlib | Generados con código a partir de los datos reales |

Tabla 8. Uso de inteligencia artificial en este entregable

En el código, cada bloque generado con IA se marcará con comentarios «INICIO/FIN BLOQUE GENERADO CON IA».

# 10. Referencias

- Ticketmaster Discovery API: https://developer.ticketmaster.com/products-and-docs/apis/discovery-api/v2/

- Conciertos.club, agenda de Valencia: https://conciertos.club/valencia

- Last.fm API: https://www.last.fm/api

- MusicBrainz API: https://musicbrainz.org/doc/MusicBrainz_API

- Mitchell, R. (2018). Web Scraping with Python (2.ª ed.). O'Reilly Media.

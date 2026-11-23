**LiveMap VLC**

Plataforma de agregación, normalización y consulta\
de eventos de música en vivo

*Entregable 1 — Propuesta inicial del proyecto*

**Integrantes del grupo**

\[Nombre Apellido1 Apellido2\]

\[Nombre Apellido1 Apellido2\]

\[Nombre Apellido1 Apellido2\]

\[Nombre Apellido1 Apellido2\]

Adquisición y Transmisión de Datos (ATD) — Grado en Ciencia de Datos

Universitat Politècnica de València — Curso 2026/2027

Grupo: \[ \] · Fecha: \[ \] de octubre de 2026

Índice de contenidos

[1. Integrantes del grupo [3](#integrantes-del-grupo)](#integrantes-del-grupo)

[2. Descripción inicial del proyecto [3](#descripción-inicial-del-proyecto)](#descripción-inicial-del-proyecto)

[2.1. Contexto y motivación [3](#contexto-y-motivación)](#contexto-y-motivación)

[2.2. Objetivo principal [3](#objetivo-principal)](#objetivo-principal)

[2.3. Objetivos específicos [3](#objetivos-específicos)](#objetivos-específicos)

[2.4. Preguntas que el sistema permitirá responder [4](#preguntas-que-el-sistema-permitirá-responder)](#preguntas-que-el-sistema-permitirá-responder)

[3. Fuentes de datos [4](#fuentes-de-datos)](#fuentes-de-datos)

[4. Arquitectura del sistema [5](#arquitectura-del-sistema)](#arquitectura-del-sistema)

[4.1. Modelo de datos común [5](#modelo-de-datos-común)](#modelo-de-datos-común)

[5. Fases de desarrollo [5](#fases-de-desarrollo)](#fases-de-desarrollo)

[6. Riesgos y plan de contingencia [7](#riesgos-y-plan-de-contingencia)](#riesgos-y-plan-de-contingencia)

[7. Herramientas y tecnologías [7](#herramientas-y-tecnologías)](#herramientas-y-tecnologías)

[8. Uso de inteligencia artificial [7](#uso-de-inteligencia-artificial)](#uso-de-inteligencia-artificial)

[9. Referencias [7](#referencias)](#referencias)

Índice de tablas

[Tabla 1. Integrantes del grupo y reparto inicial de roles [3](#_Toc242464601)](#_Toc242464601)

[Tabla 2. Fuentes de datos del proyecto [4](#_Toc242464602)](#_Toc242464602)

[Tabla 3. Modelo de datos común (esquema unificado) [5](#_Toc242464603)](#_Toc242464603)

[Tabla 4. Correspondencia entre fases y entregas [6](#_Toc242464604)](#_Toc242464604)

[Tabla 5. Riesgos identificados y medidas de contingencia [7](#_Toc242464605)](#_Toc242464605)

[Tabla 6. Uso de inteligencia artificial en este entregable [7](#_Toc242464606)](#_Toc242464606)

Índice de figuras

[Figura 1. Arquitectura general del sistema [5](#_Toc242464607)](#_Toc242464607)

[Figura 2. Planificación temporal de las fases [6](#_Toc242464608)](#_Toc242464608)

# 1. Integrantes del grupo

| **Nombre y apellidos** | **Correo UPV** | **Rol principal en el proyecto** |
|----|----|----|
| \[Integrante 1\] | \[usuario\]@upv.edu.es | Adquisición vía APIs REST (Ticketmaster, Last.fm, MusicBrainz) |
| \[Integrante 2\] | \[usuario\]@upv.edu.es | Web scraping (Conciertos.club) y control de calidad del HTML |
| \[Integrante 3\] | \[usuario\]@upv.edu.es | Limpieza, normalización, deduplicación y base de datos |
| \[Integrante 4\] | \[usuario\]@upv.edu.es | Arquitectura cliente/servidor y panel de visualización |

<span id="_Toc242464601" class="anchor"></span>Tabla 1. Integrantes del grupo y reparto inicial de roles

Los roles indican la responsabilidad principal de cada miembro; todas las fases se revisarán en común y cada integrante debe ser capaz de explicar y defender cualquier parte del código.

# 2. Descripción inicial del proyecto

## 2.1. Contexto y motivación

En la actualidad, la oferta de música en vivo (conciertos, festivales y actuaciones en salas independientes) está repartida entre muchas plataformas: grandes vendedores de entradas, agendas culturales locales y webs de las propias salas. Para un aficionado, esta dispersión dificulta encontrar los eventos de una ciudad concreta, comparar precios de entrada y buscar según su presupuesto o sus gustos musicales.

Además, cada fuente publica la información en un formato distinto: una API REST devuelve JSON con su propia clasificación de géneros y su propio formato de precios, mientras que una agenda web presenta la información en HTML, con nombres de artistas escritos de otra forma, géneros propios o campos vacíos. Un mismo concierto puede aparecer en varias fuentes con datos diferentes. Integrar estas fuentes heterogéneas es precisamente el reto técnico central del proyecto.

## 2.2. Objetivo principal

Diseñar e implementar un sistema integral que adquiera de forma automatizada datos de eventos musicales desde fuentes heterogéneas (APIs REST y web scraping), los limpie, normalice y unifique en un modelo de datos común, los almacene y los ofrezca a través de una arquitectura cliente/servidor que responda a consultas con filtros dinámicos (ciudad, fecha, precio máximo y estilo musical), complementado con un panel de visualización y estadísticas comparativas entre fuentes.

## 2.3. Objetivos específicos

- **OE1 — Adquisición vía API REST.** Obtener eventos musicales de gran formato mediante peticiones HTTP a la Ticketmaster Discovery API (filtrando por país ES, ciudad y clasificación «music»), gestionando paginación, clave de acceso y límites de peticiones.

- **OE2 — Web scraping.** Extraer la programación de salas independientes de la agenda Conciertos.club con requests y BeautifulSoup, respetando su robots.txt y espaciando las peticiones.

- **OE3 — Enriquecimiento.** Completar cada artista con su género y popularidad (oyentes) mediante la API de Last.fm, y unificar sus nombres con el identificador único de MusicBrainz.

- **OE4 — Limpieza y normalización.** Eliminar eventos pasados y registros incompletos, convertir precios a valores numéricos en euros, unificarfechas, ciudades y una taxonomía común de géneros.

- **OE5 — Detección de duplicados entre fuentes.** Identificar un mismo concierto publicado en varias fuentes comparando artista normalizado, fecha y ciudad, y fusionar la información en un único registro.

- **OE6 — Almacenamiento.** Guardar los datos normalizados en una base de datos SQLite con un esquema común.

- **OE7 — Arquitectura cliente/servidor.** Desarrollar un servidor (API REST con Flask y un servicio sobre sockets TCP) que reciba consultas con filtros y devuelva los eventos coincidentes en JSON.

- **OE8 — Visualización y análisis.** Construir un panel interactivo que muestre los resultados y estadísticas comparativas: cobertura de cada fuente, precio medio por género, relación entre popularidad del artista y precio, y distribución de eventos por sala y fecha.

## 2.4. Preguntas que el sistema permitirá responder

- ¿Qué conciertos hay en Valencia (u otra ciudad) en un rango de fechas, de un estilo y por debajo de un precio?

- ¿Qué parte de la oferta cubre cada fuente y cuánto se solapan? ¿Qué eventos solo aparecen en la agenda local?

- ¿Existe relación entre la popularidad de un artista (oyentes en Last.fm) y el precio de su entrada?

- ¿Qué géneros son más caros o más frecuentes según la fuente y la ciudad?

# 3. Fuentes de datos

La base del proyecto son fuentes públicas y gratuitas, de naturaleza distinta, que permiten comparar y cruzar información. Se ha verificado el acceso a cada una mediante peticiones de prueba (octubre de 2026).

| **Fuente** | **Tipo de acceso** | **Datos que aporta** | **Formato / requisitos** |
|----|----|----|----|
| Ticketmaster Discovery API | API REST (HTTP GET) | Eventos de gran formato: artista, fecha, recinto, ciudad, clasificación (segment/genre/subGenre), rango de precios | JSON · clave gratuita (apikey) · 5 peticiones/s |
| Conciertos.club | Web scraping (requests + BeautifulSoup) | Agenda local de salas independientes: artista, estilo, fecha, sala, ciudad y precio cuando existe | HTML con JSON embebido · robots.txt permite la agenda |
| Last.fm API | API REST | Etiquetas de género y número de oyentes por artista | JSON · clave gratuita |
| MusicBrainz API | API REST | Identificador único (MBID) y nombre canónico del artista | JSON · sin clave · 1 petición/s y User-Agent identificativo |

<span id="_Toc242464602" class="anchor"></span>Tabla 2. Fuentes de datos del proyecto

# 4. Arquitectura del sistema

El sistema sigue un flujo ETL (extracción, transformación y carga) seguido de una capa de servicio cliente/servidor. Cada fuente tiene su propio módulo de adquisición que guarda los datos crudos sin modificar; después un módulo común los transforma al modelo unificado y los carga en la base de datos, que el servidor consulta para responder a los clientes.

<figure>
<img src="media/image1.png" style="width:6.29921in;height:3.27559in" />
<figcaption><p><span id="_Toc242464607" class="anchor"></span>Figura 1. Arquitectura general del sistema</p></figcaption>
</figure>

## 4.1. Modelo de datos común

Todas las fuentes se transforman a un único esquema. Esto permite consultarlas a la vez y compararlas:

| **Campo** | **Tipo** | **Descripción y normalización aplicada** |
|----|----|----|
| id_evento | texto | Identificador interno único |
| fuente | texto | ticketmaster \| conciertos_club (lista si el evento está en varias) |
| artista / artista_norm | texto | Nombre original y normalizado (minúsculas, sin tildes ni signos) |
| mbid | texto | Identificador MusicBrainz del artista (si se encuentra) |
| fecha_hora | fecha ISO 8601 | Unificada a zona horaria Europe/Madrid (las fuentes usan formatos distintos, p. ej. Unix) |
| ciudad / recinto | texto | Nombres normalizados (p. ej. «València» → «Valencia») |
| genero | categoría | Taxonomía común (Rock, Pop, Electrónica, Hip-hop, Jazz/Blues, Metal, Indie, Otros…) |
| precio_min / precio_max | decimal (EUR) | Convertidos a número y a euros; nulo si la fuente no lo publica |
| oyentes_lastfm | entero | Popularidad del artista |
| url | texto | Enlace a la ficha original del evento |

<span id="_Toc242464603" class="anchor"></span>Tabla 3. Modelo de datos común (esquema unificado)

# 5. Fases de desarrollo

El proyecto se desarrolla en seis fases, alineadas con los contenidos de la asignatura y con las cuatro entregas acumulativas.

- **Fase 1 — Adquisición de datos (UD2: HTTP, scraping, API REST).** Módulos independientes por fuente: cliente de la Ticketmaster API con paginación y gestión de errores HTTP; scraper de Conciertos.club con requests y BeautifulSoup (y Selenium solo si alguna página requiere contenido dinámico); clientes de Last.fm y MusicBrainz. Se guardan los datos crudos con fecha de descarga.

- **Fase 2 — Limpieza y normalización (UD3: filtrado de datos).** Con pandas (y OpenRefine para la exploración inicial): eliminación de eventos pasados y registros incompletos, conversión de precios de texto a número en EUR, unificación de fechas, ciudades y géneros, y detección de duplicados entre fuentes por artista normalizado + fecha + ciudad, con comparación aproximada de cadenas.

- **Fase 3 — Almacenamiento.** Carga en SQLite con el modelo común, evitando duplicados en ejecuciones sucesivas y guardando la fecha de actualización.

- **Fase 4 — Arquitectura cliente/servidor (UD2 REST/Flask y UD5: sockets).** Servidor con Flask que expone endpoints de consulta (p. ej. /eventos?ciudad=Valencia&precio_max=30&genero=Rock) y un servicio equivalente sobre sockets TCP con un protocolo de mensajes JSON propio.

- **Fase 5 — Visualización y análisis.** Panel interactivo con filtros y gráficas: cobertura y solapamiento de fuentes, precio por género, popularidad frente a precio y calendario de eventos.

- **Fase 6 — Documentación y presentación.** Portafolio incremental, repositorio público de código, apartado de uso de IA y exposición final.

| **Entrega** | **Fecha límite** | **Contenido** |
|----|----|----|
| Proyecto I | 04/10/2026 | Propuesta inicial: tema, objetivos, fuentes y fases (este documento) |
| Proyecto II | 25/10/2026 | Propuesta en firme: fuentes validadas, primeras extracciones y modelo de datos |
| Proyecto III | 22/11/2026 | Adquisición (APIs + scraping), limpieza y almacenamiento completos |
| Proyecto IV | 06/12/2026 | Sistema completo con modelo cliente/servidor y visualización |
| Presentación | Diciembre 2026 | Exposición oral ante el resto del alumnado |

<span id="_Toc242464604" class="anchor"></span>Tabla 4. Correspondencia entre fases y entregas

<figure>
<img src="media/image2.png" style="width:6.29921in;height:2.26772in" />
<figcaption><p><span id="_Toc242464608" class="anchor"></span>Figura 2. Planificación temporal de las fases</p></figcaption>
</figure>

# 6. Riesgos y plan de contingencia

| **Riesgo** | **Impacto** | **Medida prevista** |
|----|----|----|
| Muchos eventos sin precio publicado | Alto en el filtro de precio | Medir la cobertura de precios en la Fase 1; tratar el precio como opcional e indicar «precio no disponible» |
| Cambio en la estructura HTML de Conciertos.club | Alto en el scraper | Guardar el HTML crudo, aislar los selectores en un único módulo y añadir comprobaciones automáticas |
| Límites de peticiones de las APIs | Medio | Respetar los límites con pausas entre peticiones y caché local de respuestas |
| Géneros incompatibles entre fuentes | Medio | Tabla de correspondencias hacia una taxonomía común, completada con las etiquetas de Last.fm |
| Falsos duplicados o duplicados no detectados | Medio | Combinar varios campos (artista, fecha, ciudad) y revisar manualmente una muestra |

<span id="_Toc242464605" class="anchor"></span>Tabla 5. Riesgos identificados y medidas de contingencia

# 7. Herramientas y tecnologías

- **Lenguaje:** Python 3.

- **Adquisición:** requests, BeautifulSoup4 y Selenium (si fuera necesario).

- **Procesamiento:** pandas, OpenRefine, json, datetime, unicodedata y difflib.

- **Almacenamiento:** SQLite (módulo sqlite3).

- **Comunicación:** Flask (API REST) y socket (TCP).

- **Visualización:** matplotlib/plotly en un panel web.

- **Gestión:** Git y repositorio público en GitHub.

# 8. Uso de inteligencia artificial

Siguiendo la normativa de la asignatura, se indica qué contenido ha sido generado o asistido con IA y el modelo utilizado:

| **Elemento** | **Herramienta / modelo** | **Uso** |
|----|----|----|
| Redacción y estructura de este documento | Claude (Opus 5.5, Anthropic) | Borrador de la estructura y del texto a partir de la idea del grupo; revisado por el equipo |
| Figuras de arquitectura y planificación | Claude (Opus 5.5, Anthropic) | Generación de los diagramas |
| Verificación de las fuentes de datos | Claude (Opus 5.5, Anthropic) | Peticiones de prueba para comprobar la disponibilidad de las APIs y la web |

<span id="_Toc242464606" class="anchor"></span>Tabla 6. Uso de inteligencia artificial en este entregable

En el código de entregas posteriores, cualquier bloque generado con IA se marcará con comentarios «INICIO/FIN BLOQUE GENERADO CON IA».

# 9. Referencias

- Ticketmaster Discovery API: https://developer.ticketmaster.com/products-and-docs/apis/discovery-api/v2/

- Conciertos.club, agenda de conciertos: https://conciertos.club/valencia

- Last.fm API: https://www.last.fm/api

- MusicBrainz API: https://musicbrainz.org/doc/MusicBrainz_API

- Mitchell, R. (2018). Web Scraping with Python (2.ª ed.). O'Reilly Media.

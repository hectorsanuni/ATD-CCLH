**Proyecto ATD — ConcertFinder**

Entregable 2 — Propuesta formal y primera obtención de datos

Adquisición y Transmisión de Datos (ATD) · Grado en Ciencia de Datos · UPV · 2 de noviembre de 2026

**Índice**

[1. Integrantes [1](#integrantes)](#integrantes)

[2. Descripción del proyecto [1](#descripción-del-proyecto)](#descripción-del-proyecto)

[3. Fuentes de datos [2](#fuentes-de-datos)](#fuentes-de-datos)

[4. Obtención de datos (capturas) [2](#obtención-de-datos-capturas)](#obtención-de-datos-capturas)

[5. Fases [4](#fases)](#fases)

[6. Uso de IA [5](#uso-de-ia)](#uso-de-ia)

**Índice de tablas**

Tabla 1. Fuentes de datos y estado de la obtención

**Índice de figuras**

[Figura 1. Agenda de Valencia en Conciertos.club, la web que scrapeamos (se ha ocultado el aviso de cookies) [3](#_Toc244554344)](#_Toc244554344)

[Figura 2. Salida del scraper: 298 eventos extraídos [3](#_Toc244554345)](#_Toc244554345)

[Figura 3. Respuesta de la API de Ticketmaster (eventos de música en Valencia) [4](#_Toc244554346)](#_Toc244554346)

[Figura 4. Salida del cliente de la Ticketmaster Discovery API: 32 eventos de Valencia [4](#_Toc244554347)](#_Toc244554347)

[Figura 5. Respuesta de la API de Last.fm para The Vintage Caravan (48 560 oyentes) [4](#_Toc244554348)](#_Toc244554348)

[Figura 6. Respuesta de MusicBrainz para el mismo artista; el identificador coincide con el de Last.fm [4](#_Toc244554349)](#_Toc244554349)

# 1. Integrantes

- Héctor Sánchez Gómez

- Candela Aparisi Franch

- Candela Bonastre Godoy

- Laura Monroig Morales

# 2. Descripción del proyecto

Los conciertos de una ciudad están repartidos entre muchas webs (venta de entradas, agendas locales, salas), cada una con su formato, así que es difícil verlos todos juntos y compararlos. ConcertFinder junta automáticamente los conciertos de Valencia de varias fuentes (APIs y web scraping), los limpia y unifica en un mismo formato, los guarda en una base de datos SQLite y permite buscarlos por ciudad, fecha, precio y estilo desde un cliente conectado a un servidor, con algunas gráficas comparativas.

# 3. Fuentes de datos

| Fuente | Cómo | Para qué | ¿Hemos podido obtener datos? |
|----|----|----|----|
| Conciertos.club | Web scraping (BeautifulSoup) | Conciertos de salas pequeñas | Sí: 298 eventos |
| Last.fm | API REST | Género y popularidad del artista | Sí: 18 de 25 artistas |
| MusicBrainz | API REST | Identificador único del artista | Sí: 12 de 25 artistas |
| Ticketmaster | API REST | Conciertos grandes | Sí: 32 eventos |

Tabla 1. Fuentes de datos y estado de la obtención

# 4. Obtención de datos (capturas)

Hemos ejecutado los scripts el 2 de noviembre de 2026. De Conciertos.club salieron 298 eventos con artista, estilo, sala, fecha y precio (el precio aparece en 264). De Ticketmaster, 32 eventos de Valencia (sin precio publicado). Para los primeros 25 artistas consultamos Last.fm (oyentes y género) y MusicBrainz (identificador).

- Ticketmaster Discovery API: https://developer.ticketmaster.com/products-and-docs/apis/discovery-api/v2/

- Conciertos.club, agenda de Valencia: https://conciertos.club/valencia

- Last.fm API: https://www.last.fm/api

- MusicBrainz API: https://musicbrainz.org/doc/MusicBrainz_API

<figure>
<img src="media/image1.png" style="width:2.95276in;height:4.65879in" />
<figcaption><p><span id="_Toc244554344" class="anchor"></span>Figura 1. Agenda de Valencia en Conciertos.club, la web que scrapeamos (se ha ocultado el aviso de cookies)</p></figcaption>
</figure>

<figure>
<img src="media/image2.png" style="width:5.70866in;height:2.1835in" />
<figcaption><p><span id="_Toc244554345" class="anchor"></span>Figura 2. Salida del scraper: 298 eventos extraídos</p></figcaption>
</figure>

<img src="media/image3.png" style="width:5.70928in;height:2.95236in" /><img src="media/image4.png" style="width:5.70866in;height:1.47176in" />

<figure>
<img src="media/image5.png" style="width:5.70866in;height:1.58238in" />
<figcaption><p><span id="_Toc244554346" class="anchor"></span>Figura 3. Respuesta de la API de Ticketmaster y Dev page(eventos de música en Valencia)</p></figcaption>
</figure>

<figure>
<img src="media/image6.png" style="width:5.70866in;height:0.66898in" />
<figcaption><p><span id="_Toc244554347" class="anchor"></span>Figura 4. Salida del cliente de la Ticketmaster Discovery API: 32 eventos de Valencia</p></figcaption>
</figure>

<figure>
<img src="media/image7.png" style="width:5.70866in;height:0.55749in" />
<figcaption><p><span id="_Toc244554348" class="anchor"></span>Figura 5. Respuesta de la API de Last.fm para The Vintage Caravan (48 560 oyentes)</p></figcaption>
</figure>

<span id="_Toc244554349" class="anchor"></span>Figura 6. Respuesta de MusicBrainz para el mismo artista; el identificador coincide con el de Last.fm

Problemas vistos en los datos, que resolveremos en la fase de limpieza: hay eventos ya pasados, faltan precios en algunos eventos, los carteles dobles y los tributos no se encuentran en Last.fm y cada fuente usa sus propios estilos.

# 5. Fases

- Fase 1 — Obtener los datos (ya probada en este entregable): APIs y scraping con requests y BeautifulSoup.

- Fase 2 — Limpiar: quitar duplicados y eventos pasados, pasar precios a euros y unificar fechas, ciudades y géneros.

- Fase 3 — Guardar los datos en SQLite.

- Fase 4 — Cliente/servidor: un servidor recibe la búsqueda con filtros y devuelve los conciertos.

- Fase 5 — Mostrar los resultados y algunas gráficas.

# 6. Uso de IA

Hemos usado Claude (Sonnet 5.5) para ayudarnos a redactar este documento y a escribir los scripts de obtención de datos; los hemos ejecutado nosotros y las capturas son de esas ejecuciones.

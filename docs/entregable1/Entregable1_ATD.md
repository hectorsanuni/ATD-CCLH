Entregable 1 – Propuesta inicial

Integrantes:

- Héctor Sánchez Gómez

- Candela Aparisi Franch

- Candela Bonastre Godoy

- Laura Monroig Morales

**Índice**

[1. Descripción del proyecto [2](#descripción-del-proyecto)](#descripción-del-proyecto)

[2. Objetivo [2](#objetivo)](#objetivo)

[3. Fuentes de datos [2](#fuentes-de-datos)](#fuentes-de-datos)

[4. Cómo lo vamos a hacer (fases) [2](#cómo-lo-vamos-a-hacer-fases)](#cómo-lo-vamos-a-hacer-fases)

[5. Uso de IA [2](#uso-de-ia)](#uso-de-ia)

**Índice de tablas**

Tabla 1. Fuentes de datos [2](#_Toc242465473)

# 1. Descripción del proyecto

Los conciertos de una ciudad están repartidos entre muchas webs (venta de entradas, agendas locales, salas), así que es difícil verlos todos juntos y compararlos. Queremos hacer un programa que junte los conciertos de varias fuentes (pequeños y grandes) en un mismo sitio y permita buscarlos por ciudad, fecha, precio y estilo.

# 2. Objetivo

Recoger automáticamente datos de conciertos de distintas fuentes (APIs y web scraping), limpiarlos y unificarlos, guardarlos y poder consultarlos desde un cliente conectado a un servidor.

# 3. Fuentes de datos

<span id="_Toc242465473" class="anchor"></span>Tabla 1. Fuentes de datos

| Fuente | Cómo | Para qué |
|----|----|----|
| Ticketmaster | API REST | Conciertos grandes |
| Conciertos.club | Web scraping (BeautifulSoup) | Conciertos en salas pequeñas |
| Last.fm | API REST | Género y popularidad del artista |

# 4. Cómo lo vamos a hacer (fases)

1.  Fase 1 – Obtener los datos: peticiones a las APIs y scraping de Conciertos.club con requests y BeautifulSoup.

2.  Fase 2 – Limpiar los datos: quitar duplicados y conciertos pasados, pasar los precios a número en euros si hiciera faltay unificar fechas, ciudades y géneros.

3.  Fase 3 – Guardar los datos en una base de datos (SQLite).

4.  Fase 4 – Cliente/servidor: un servidor que recibe la búsqueda con filtros y devuelve los conciertos.

5.  Fase 5 – Mostrar los resultados y algunas gráficas

# 5. Uso de IA

Hemos usado Claude (Opus 5.5) para ayudarnos a redactar este documento.

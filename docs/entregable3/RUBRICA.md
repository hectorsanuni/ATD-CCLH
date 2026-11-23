# Rúbrica — Entregable 3 proyecto (texto literal de PoliformaT)

Máximo 10 puntos. Los cuatro primeros criterios solo restan (−10 cada uno); los puntos salen de los tres últimos (5 + 4 + 1).

| Criterio | Qué se pide | Niveles |
|---|---|---|
| **Tipo de fichero** | Debe ser PDF | Inadecuado: −10 · Es un PDF: 0 |
| **Integrantes grupo** | Nombre y apellidos de los integrantes | Inadecuado: −10 · Correcto: 0 |
| **Índices** | Incluye índices tanto de secciones como de otros contenidos | Inadecuado: −10 · Adecuado: 0 |
| **Credenciales IA** | Se debe añadir la sección sobre las participaciones de la IA en el proyecto | Inadecuado (no existe la sección): −10 · Cumple las expectativas (se indica qué ha hecho la IA y con qué modelos concretos): 0 |
| **Descripción del Proyecto** | Incluye la descripción completa del proyecto y explica su funcionamiento | Inadecuado (no hay ninguna explicación del proyecto): 0 · Pobre (solamente se explica el proyecto): 2 · **Suficiente (se explica el proyecto y el flujo de interacción de los datos en el proyecto): 5** |
| **Justificación del Funcionamiento del Proyecto** | Se explica el flujo de interacción entre el usuario y los módulos desarrollados | Inadecuado (no hay evidencias de que el proyecto funciona): 0 · Pobre (aunque funciona, lo hace como módulos separados y no sigue un flujo lógico): 1 · Suficiente (se ejecuta en conjunto pero las partes de webscraping no se interconectan): 2 · Notable (se ejecuta como un único proyecto aunque no todos los módulos están interconectados): 3 · **Excelente (correcto, funcionamiento esperado, manteniendo un flujo lógico de ejecución): 4** |
| **Filtrado de datos** | Se evalúa si se utiliza un método de filtrado de los datos para homogeneizar los datos | No se usa: 0 · **Sí se usa: 1** |

## Qué implica para nosotros (ver también `PLAN.md` en esta carpeta, sección 1)

- **Descripción (5):** explicar el proyecto **y** el flujo de los datos con un diagrama: fuentes → `data/raw` → `data/intermedio` → limpieza → `data/processed/eventos_limpios.csv`.
- **Funcionamiento (4):** un solo `python main.py` que encadena todo. El scraping tiene que estar **conectado** con el resto: los artistas de Conciertos.club se enriquecen con Last.fm/MusicBrainz y se cruzan con Ticketmaster en la deduplicación. Todos los módulos tienen que participar en el flujo. La rúbrica habla de "interacción entre **el usuario** y los módulos", así que hay que explicar también qué hace el usuario: las opciones `--ciudad` y `--sin-descarga`, qué ve por consola en cada fase y qué ficheros obtiene. Con capturas de una ejecución completa como evidencia.
- **Filtrado (1):** filtros y normalización con pandas para homogeneizar, con una tabla de filas antes/después de cada filtro (sale del `informe_calidad.json`).
- **Requisitos que restan −10:** PDF; nombres y apellidos de los 4 integrantes; índice de secciones **y** de tablas/figuras; sección de IA con qué hizo y el modelo concreto.

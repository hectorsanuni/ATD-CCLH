# Lecciones

## Copiar "contexto del proyecto" (ATD)
- **Error:** al copiar el contexto desde `Uni-Programs/2º/ATD` dejé fuera Teoría y Prácticas por considerarlas "material de la asignatura".
- **Por qué estaba mal:** en ATD las prácticas y la teoría son la fuente de las herramientas permitidas/esperadas en el proyecto (la rúbrica valora usar lo visto en clase). Son contexto del proyecto, no material aparte.
- **Regla:** en proyectos de asignatura, el material de clase que define qué herramientas se pueden usar cuenta como contexto. Ante la duda, incluirlo o preguntar; no excluirlo por tamaño.

## Herramientas fuera de lo visto en clase (ATD)
- **Error:** mantuve la comprobación de robots.txt (`urllib.robotparser`) del Entregable 2 sin avisar de que no sale en prácticas ni teoría; el grupo la quitó.
- **Regla:** al reutilizar código antiguo, revisar cada herramienta contra `material_clase/` (grep en los `.txt`). Si algo no se ha visto en clase, señalarlo antes de incluirlo en lugar de arrastrarlo por defecto.

## Interpretar peticiones con el material de clase delante (ATD, 07/12/2026)
- **Error:** "quitar las preguntas y mandarlas como parámetros al servidor" lo entendí como "que nadie pregunte" y metí `sys.argv` (no sale en clase). Lo que se quería era el patrón de la L7/UD5: el cliente pregunta con `input()` y manda las respuestas al servidor.
- **Error 2:** después hice la elección de filtros con una línea de nombres separados por comas; el grupo lo vio "muy complejo". Lo simple era lo que ya conocían: una pregunta s/n por filtro (Enter = s), como el `main.py` de la entrega 3.
- **Regla:** ante una petición ambigua, buscar primero el patrón equivalente en las prácticas y elegir esa lectura. Para la interfaz, reutilizar la forma que el grupo ya usa antes de inventar una nueva.

## 2026-12-07 · Transparencias y documento de la entrega 4
- Dos rediseños de transparencias en PowerPoint no gustaron: para presentaciones, el usuario prefiere HTML con una skill de diseño (frontend-slides) y elegir estilo viendo 3 portadas antes de hacer el deck entero.
- El documento debe ser corto y parecido a la entrega anterior (~8 págs.), sin citar las prácticas (L1–L8), sin justificar lo que no se ha hecho (SQLite/Flask) y con la sección de IA breve y general (modelo concreto, sin detallar tareas).
- Un HTML que se va a enviar (transparencias) tiene que ser autocontenido: imágenes y fuentes incrustadas en base64, sin rutas locales ni enlaces a Google Fonts. Comprobarlo copiando el HTML solo a otra carpeta y abriéndolo.

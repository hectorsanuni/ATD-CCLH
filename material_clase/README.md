# Material de clase (solo en local)

Esta carpeta **no se sube a git** (ver `.gitignore`): son los PDFs de la asignatura, que son material del profesorado, y ocupan unos 78 MB.

Sirve como referencia de **qué herramientas podemos usar en el proyecto**. La tabla de la sección 1b de `docs/entregable3/PLAN.md` dice qué herramienta sale de cada práctica o tema.

Para tenerla en local, descargad de PoliformaT (o copiad de vuestra carpeta de la asignatura):

```
material_clase/
├── practicas/   l_atd_s01.pdf … l_atd_s07.pdf (L1–L7), PracticaN.py, CSV de OpenRefine
└── teoria/      Presentacio_n_ATD2627.pdf, UD1…UD5_semanaN_ATD.pdf
```

Para tener también el texto de cada PDF y poder buscarlo con grep:

```bash
for f in material_clase/*/*.pdf; do pdftotext -layout -enc UTF-8 "$f" "${f%.pdf}.txt"; done
```

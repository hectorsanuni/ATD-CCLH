# ConcertFinder (ATD-CCLH)

Proyecto de **Adquisición y Tratamiento de Datos** (UPV, curso 2026/27).
Reúne los conciertos de una ciudad desde varias fuentes (scraping de Conciertos.club, API de Ticketmaster) y los enriquece con Last.fm y MusicBrainz. Después los limpia y los une en un único dataset sin duplicados.

**Integrantes:** Héctor Sánchez Gómez · Candela Aparisi Franch · Candela Bonastre Godoy · Laura Monroig Morales

## Instalación

```bash
pip install -r requirements.txt
cp .env.example .env      # y rellenar TICKETMASTER_API_KEY y LASTFM_API_KEY
```

## Ejecución

```bash
python main.py                    # fase 1 (adquisición) + fase 2 (limpieza)
python main.py --ciudad Madrid    # otra ciudad
python main.py --sin-descarga     # repite solo la limpieza con la última descarga
```

El resultado queda en `data/processed/eventos_limpios.csv`.

## Estructura

```
main.py            punto de entrada único
config.py          ciudad, rutas, claves (.env) y pausas entre peticiones
adquisicion/       fase 1: Conciertos.club, Ticketmaster, Last.fm + MusicBrainz
limpieza/          fase 2: normalización, géneros, duplicados, pipeline pandas
data/              raw/ e intermedio/ (no se suben), processed/ (resultado)
docs/              entregables, plan interno, plan y rúbrica de cada entrega
prototipos/        primeras pruebas del grupo (fuera del flujo principal)
material_clase/    prácticas y teoría de la asignatura (solo en local)
```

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
python main.py                    # desde la carpeta del proyecto; pregunta la ciudad (Enter = Valencia)
```

La primera vez tarda unos minutos (MusicBrainz solo permite 1 petición por segundo); los datos de los artistas se guardan en una caché y las siguientes ejecuciones tardan alrededor de un minuto.

El resultado queda en `data/processed/eventos_limpios.csv`.

## Estructura

```
main.py            punto de entrada único: lee el .env, pide la ciudad y encadena las fases
adquisicion/       fase 1: Conciertos.club (scraping), Ticketmaster, Last.fm + MusicBrainz
limpieza/          fase 2: limpieza y normalización (en desarrollo)
data/              raw/ (descargas y caché, no se suben), processed/ (resultado)
docs/              entregables, plan interno, plan y rúbrica de cada entrega
prototipos/        primeras pruebas del grupo (fuera del flujo principal)
material_clase/    prácticas y teoría de la asignatura (solo en local)
```

import os
import requests













# 1. URL base de la API de Last.fm
url = "http://ws.audioscrobbler.com/2.0/"

# 2. Parámetros específicos para buscar información de un artista (por ejemplo, género y popularidad)
parametros = {
    "method": "artist.getinfo",
    "artist": "Coldplay",   # Ejemplo de artista a buscar
    "api_key": os.getenv("LASTFM_API_KEY"),   # la clave va en el .env, nunca en el código
    "format": "json"
}

try:
    # 3. Realizar la petición GET (¡exactamente igual que con Ticketmaster!)
    respuesta = requests.get(url, params=parametros)
    
    # 4. Comprobar si ha ido bien
    if respuesta.status_code == 200:
        datos = respuesta.json()
        print("¡Conexión con Last.fm exitosa!")
        
        # Opcional: ver un poco de la información del artista (como los tags/géneros)
        # (Esto dependerá de cómo estructura Last.fm su JSON)
        print(datos)
        
    else:
      print(f"Error: {respuesta.status_code}")

except requests.exceptions.RequestException as e:
    print(f"Error de conexión: {e}")
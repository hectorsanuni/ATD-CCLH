# ATD-CCLH
import requests 

import requests

# 1. Definir la URL del endpoint de la API
url = "https://app.ticketmaster.com/discovery/v2/events.json" # Ejemplo para Ticketmaster

# 2. Configurar los parámetros de la petición (incluyendo vuestra API Key)
parametros = {
    "apikey": "N9DG0z4i5VoV6jVJZ7KY3xMPVB0EbXAy",
    "city": "Valencia",
    "size": 10
}

try:
    # 3. Realizar la petición GET
    respuesta = requests.get(url, params=parametros)
    
    # 4. Comprobar si el código de estado es correcto (200 OK)
    if respuesta.status_code == 200:
        # Convertir la respuesta a un diccionario de Python (JSON)
        datos = respuesta.json()
        
        print("¡Petición exitosa!")
        
        # 5. Navegar por el JSON para extraer los datos de los conciertos
        # (Esto dependerá de la estructura concreta de la API de Ticketmaster o Last.fm)
        # Ejemplo:
        # eventos = datos.get('_embedded', {}).get('events', [])
        # for evento in eventos:
        #     print(evento['name'])
        
    else:
        print(f"Error en la petición. Código de estado: {respuesta.status_code}")

except requests.exceptions.RequestException as e:
    print(f"Ocurrió un error de conexión: {e}")

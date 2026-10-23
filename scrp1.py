import requests
from bs4 import BeautifulSoup

# 1. Dirección web (URL) de la página de conciertos
url = "https://realpython.github.io/fake-jobs/"  # Ejemplo con estructura de eventos/conciertos

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

respuesta = requests.get(url, headers=headers)

if respuesta.status_code == 200:
    soup = BeautifulSoup(respuesta.text, "html.parser")
    
    # 2. Buscamos cada tarjeta de evento
    eventos = soup.find_all("div", class_="card-content")
    
    print("=== PRÓXIMOS CONCIERTOS / EVENTOS ===\n")
    
    for evento in eventos:
        # Extraemos el nombre del artista / concierto
        artista = evento.find("h2", class_="title").text.strip()
        
        # Extraemos el recinto o ciudad
        recinto = evento.find("h3", class_="company").text.strip()
        
        # Extraemos la ubicación o fecha
        ubicacion = evento.find("p", class_="location").text.strip()
        
        print(f"🎵 Artista / Concierto: {artista}")
        print(f"📍 Recinto / Sala: {recinto}")
        print(f"📌 Ubicación: {ubicacion}")
        print("-" * 40)
else:
    print("No se pudo acceder a la página web")
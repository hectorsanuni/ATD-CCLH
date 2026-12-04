import socket
import csv
import json

HOST = '127.0.0.1'
PORT = 5000

def buscar_conciertos(filtros):
    resultados = []
    with open('data/processed/eventos_limpios.csv', encoding='utf-8-sig') as f:
        for fila in csv.DictReader(f):
            # 1. Filtro por ciudad
            if filtros.get("ciudad"):
                if filtros["ciudad"].lower() not in fila.get("ciudad", "").lower():
                    continue
            
            # 2. Filtro por precio máximo
            if filtros.get("precio_max") is not None:
                precio = fila.get("precio_min", "").strip()
                if not precio:
                    continue
                if float(precio.replace(",", ".")) > filtros["precio_max"]:
                    continue

            # 3. Filtro por género (tags de Last.fm)
            if filtros.get("genero"):
                if filtros["genero"].lower() not in fila.get("tags_lastfm", "").lower():
                    continue

            # 4. Filtro por artista
            if filtros.get("artista"):
                if filtros["artista"].lower() not in fila.get("artista", "").lower():
                    continue

            # 5. Filtro por sala
            if filtros.get("sala"):
                if filtros["sala"].lower() not in fila.get("sala", "").lower():
                    continue

            # 6. Filtro por fecha (ej. "2026-11" o "2026-11-26")
            if filtros.get("fecha"):
                if not fila.get("fecha", "").startswith(filtros["fecha"]):
                    continue
                    
            resultados.append(fila)
    return resultados

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind((HOST, PORT))
    s.listen()
    print(f"Servidor TCP escuchando en {HOST}:{PORT}...")

    while True:
        conn, addr = s.accept()
        with conn:
            datos = conn.recv(4096).decode('utf-8')
            if not datos:
                continue
            filtros = json.loads(datos)
            print(f"Petición de {addr} con filtros: {filtros}")
            conciertos = buscar_conciertos(filtros)
            conn.sendall(json.dumps(conciertos, ensure_ascii=False).encode('utf-8'))
            print(f"Enviados {len(conciertos)} conciertos.")
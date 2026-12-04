import socket
import json

HOST = '127.0.0.1'
PORT = 5000

def pedir_filtros_usuario():
    print("\n=== BÚSQUEDA DE CONCIERTOS (pulsa Enter para saltar un filtro) ===")
    filtros = {}
    
    ciudad = input("Ciudad (ej. Valencia): ").strip()
    if ciudad:
        filtros["ciudad"] = ciudad
        
    precio = input("Precio máximo en € (ej. 25): ").strip()
    if precio:
        try:
            filtros["precio_max"] = float(precio.replace(",", "."))
        except ValueError:
            print("Precio no válido, se ignorará este filtro.")
            
    genero = input("Género / tag (ej. rock, indie, jazz): ").strip()
    if genero:
        filtros["genero"] = genero
        
    artista = input("Artista (ej. Melendi, Bunbury): ").strip()
    if artista:
        filtros["artista"] = artista
        
    sala = input("Sala (ej. 16 Toneladas, Loco Club): ").strip()
    if sala:
        filtros["sala"] = sala
        
    fecha = input("Fecha o mes (ej. 2026-11-26 o 2026-12): ").strip()
    if fecha:
        filtros["fecha"] = fecha
        
    return filtros

def pedir_conciertos(filtros):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        s.sendall(json.dumps(filtros).encode('utf-8'))
        
        chunks = []
        while True:
            parte = s.recv(4096)
            if not parte:
                break
            chunks.append(parte)
            
        return json.loads(b"".join(chunks).decode('utf-8'))

if __name__ == "__main__":
    while True:
        mis_filtros = pedir_filtros_usuario()
        resultados = pedir_conciertos(mis_filtros)
        
        print(f"\nSe han encontrado {len(resultados)} conciertos:")
        for c in resultados[:15]:
            precio_txt = f"{c['precio_min']}€" if c.get('precio_min') else "Sin precio"
            tags_txt = f" [{c['tags_lastfm']}]" if c.get('tags_lastfm') else ""
            print(f"- {c['fecha']} {c['hora']} | {c['artista']} en {c['sala']} ({precio_txt}){tags_txt}")
            
        if len(resultados) > 15:
            print(f"... y {len(resultados) - 15} conciertos más.")
            
        otra = input("\n¿Hacer otra búsqueda? (s/n, Enter = s): ").strip().lower()
        if otra == "n":
            break
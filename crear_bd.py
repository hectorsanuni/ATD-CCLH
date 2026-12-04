import pandas as pd
import sqlite3

df = pd.read_csv('data/processed/eventos_limpios.csv')

conn = sqlite3.connect('data/processed/conciertos.db')
df.to_sql('eventos', conn, if_exists='replace', index=False)
conn.close()

print(f"Base de datos creada: {len(df)} conciertos guardados.")
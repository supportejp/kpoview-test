import pymysql
import pandas as pd

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Agus0408$.",
    "database": "kposervicesprod",
    "port": 3306
}

conn = pymysql.connect(**DB_CONFIG)

df = pd.read_sql("""
SELECT 
    ev.puntaje_obtenido,
    sa.porcentaje_evaluacion
FROM evaluacion ev
JOIN subatributo sa
    ON sa.id_subatributo = ev.id_subatributo
LIMIT 20;
""", conn)

print(df.head(20))
print("\nDESCRIBE:")
print(df.describe())

conn.close()

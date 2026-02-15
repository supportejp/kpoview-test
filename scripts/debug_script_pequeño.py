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
    er.dni_ejecutivo,
    ej.dni
FROM evaluacionresumen er
LEFT JOIN ejecutivo ej
    ON ej.dni = er.dni_ejecutivo
LIMIT 20;
""", conn)

print(df)

conn.close()

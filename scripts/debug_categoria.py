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

queries = {
    "evaluacionresumen": "SELECT COUNT(*) as c FROM evaluacionresumen;",
    "evaluacion": "SELECT COUNT(*) as c FROM evaluacion;",
    "subatributo": "SELECT COUNT(*) as c FROM subatributo;",
    "pauta_categoria_null": "SELECT COUNT(*) as c FROM pauta WHERE categoria_id IS NULL;",
    "subatributo_peso_null": "SELECT COUNT(*) as c FROM subatributo WHERE porcentaje_evaluacion IS NULL;"
}

for name, q in queries.items():
    df = pd.read_sql(q, conn)
    print(name, ":", df.iloc[0, 0])

conn.close()

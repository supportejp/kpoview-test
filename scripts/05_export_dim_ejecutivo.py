import pandas as pd
from sqlalchemy import create_engine

DB_USER = "root"
DB_PASS = "Agus0408$."
DB_HOST = "127.0.0.1"
DB_PORT = 3306
DB_NAME = "kposervicesprod"

engine = create_engine(
    f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

query = """
SELECT 
    id_ejecutivo,
    CONCAT(nombre, ' ', apellido_paterno, ' ', apellido_materno) AS nombre_completo,
    estado,
    id_grupo
FROM ejecutivo
"""

df = pd.read_sql(query, engine)

df.to_csv(
    r"exports\dim_ejecutivo.csv",
    index=False,
    encoding="utf-8-sig"
)

print("✅ dim_ejecutivo generada correctamente")
print(df.head())
print("\nTotal ejecutivos:", len(df))


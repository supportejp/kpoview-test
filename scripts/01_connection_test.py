import pandas as pd
from sqlalchemy import create_engine

# CONFIGURACIÓN DE CONEXIÓN
DB_USER = "root"
DB_PASS = "Agus0408$."   # <-- cambia esto
DB_HOST = "127.0.0.1"
DB_PORT = 3306
DB_NAME = "kposervicesprod"        # <-- cambia si tu base tiene otro nombre

# CREAR CONEXIÓN
engine = create_engine(
    f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# EJECUTAR CONSULTA
df = pd.read_sql("SHOW TABLES;", engine)

print("✅ Conexión exitosa")
print("Tablas encontradas:")
print(df)

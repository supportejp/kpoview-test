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

tables_to_check = ["evaluacion", "evaluacionresumen", "respuesta"]

for table in tables_to_check:
    print("\n============================")
    print(f"Tabla: {table}")
    print("============================")
    
    try:
        df = pd.read_sql(f"SELECT * FROM `{table}` LIMIT 5;", engine)
        print(df.head())
        print("\nColumnas:")
        print(df.columns)
    except Exception as e:
        print(f"No se pudo leer {table}: {e}")

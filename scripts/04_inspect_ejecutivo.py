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

df = pd.read_sql("SELECT * FROM ejecutivo LIMIT 5;", engine)

print(df.head())
print("\nColumnas:")
print(df.columns)

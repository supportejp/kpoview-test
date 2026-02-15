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
SELECT DISTINCT
    er.id_evaluacion_resumen,
    er.fecha,
    er.estado,
    er.nota_total,
    er.error_critico,
    er.id_evaluador,
    er.dni_ejecutivo,
    er.id_pauta,
    er.id_gestion,

    cp.id AS id_categoria,
    cp.nombre_categoria

FROM evaluacionresumen er

JOIN evaluacion ev
    ON ev.id_evaluacion_resumen = er.id_evaluacion_resumen

JOIN subatributo sa
    ON sa.id_subatributo = ev.id_subatributo

JOIN atributo at
    ON at.id_atributo = sa.id_atributo

JOIN pauta p
    ON p.id_pauta = at.id_pauta

JOIN categorias_pauta cp
    ON cp.id = p.categoria_id
"""

df = pd.read_sql(query, engine)

df['fecha'] = pd.to_datetime(df['fecha'])

# Export
output_path = r"exports\fact_evaluacion_resumen.csv"
df.to_csv(output_path, index=False, encoding="utf-8-sig")

print("✅ Export generado:", output_path)
print(df.head())
print("\nTotal registros:", len(df))

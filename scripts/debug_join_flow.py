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
    "step1_er_ev": """
        SELECT COUNT(*) as c
        FROM evaluacionresumen er
        JOIN evaluacion ev
            ON ev.id_evaluacion_resumen = er.id_evaluacion_resumen;
    """,

    "step2_subatributo": """
        SELECT COUNT(*) as c
        FROM evaluacionresumen er
        JOIN evaluacion ev
            ON ev.id_evaluacion_resumen = er.id_evaluacion_resumen
        JOIN subatributo sa
            ON sa.id_subatributo = ev.id_subatributo;
    """,

    "step3_atributo": """
        SELECT COUNT(*) as c
        FROM evaluacionresumen er
        JOIN evaluacion ev
            ON ev.id_evaluacion_resumen = er.id_evaluacion_resumen
        JOIN subatributo sa
            ON sa.id_subatributo = ev.id_subatributo
        JOIN atributo at
            ON at.id_atributo = sa.id_atributo;
    """,

    "step4_pauta": """
        SELECT COUNT(*) as c
        FROM evaluacionresumen er
        JOIN evaluacion ev
            ON ev.id_evaluacion_resumen = er.id_evaluacion_resumen
        JOIN subatributo sa
            ON sa.id_subatributo = ev.id_subatributo
        JOIN atributo at
            ON at.id_atributo = sa.id_atributo
        JOIN pauta p
            ON p.id_pauta = at.id_pauta;
    """,

    "step5_categoria": """
        SELECT COUNT(*) as c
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
            ON cp.id = p.categoria_id;
    """
}

for name, q in queries.items():
    df = pd.read_sql(q, conn)
    print(name, ":", df.iloc[0, 0])

conn.close()

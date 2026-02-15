import pandas as pd
import pymysql
from pathlib import Path

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Agus0408$.",
    "database": "kposervicesprod",
    "port": 3306
}

BASE_DIR = Path(__file__).resolve().parent.parent
EXPORTS_DIR = BASE_DIR / "exports"
EXPORTS_DIR.mkdir(exist_ok=True)

OUT_PATH = EXPORTS_DIR / "fact_categoria_ejecutivo.csv"

SQL = """
SELECT
    er.dni_ejecutivo,  -- en realidad es id_ejecutivo
    CONCAT(ej.nombre, ' ', ej.apellido_paterno, ' ', ej.apellido_materno) AS nombre_completo,
    cp.id AS id_categoria,
    cp.nombre_categoria,
    ev.puntaje_obtenido,
    sa.porcentaje_evaluacion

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

JOIN ejecutivo ej
    ON ej.id_ejecutivo = er.dni_ejecutivo;
"""

def main():

    print("Conectando a base de datos...")
    conn = pymysql.connect(**DB_CONFIG)

    try:
        df = pd.read_sql(SQL, conn)
        print(f"Filas extraídas: {df.shape[0]}")

        df["puntaje_obtenido"] = pd.to_numeric(df["puntaje_obtenido"], errors="coerce")
        df["porcentaje_evaluacion"] = pd.to_numeric(df["porcentaje_evaluacion"], errors="coerce")

        df = df.dropna(subset=["puntaje_obtenido", "porcentaje_evaluacion"])
        print(f"Filas después de limpieza: {df.shape[0]}")

        agg = (
            df.groupby(
                ["dni_ejecutivo", "nombre_completo", "id_categoria", "nombre_categoria"],
                as_index=False
            )
            .agg(
                suma_puntaje=("puntaje_obtenido", "sum"),
                suma_maximo=("porcentaje_evaluacion", "sum"),
                total_items=("puntaje_obtenido", "count")
            )
        )

        # Score correcto según modelo (pauta suma 100)
        agg["score_categoria"] = agg["suma_puntaje"] / agg["suma_maximo"]

        out = agg[
            [
                "dni_ejecutivo",
                "nombre_completo",
                "id_categoria",
                "nombre_categoria",
                "score_categoria",
                "total_items"
            ]
        ].copy()

        out.to_csv(OUT_PATH, index=False, encoding="utf-8-sig")

        print(f"OK -> {OUT_PATH}")
        print(f"Filas finales exportadas: {out.shape[0]}")

    finally:
        conn.close()
        print("Conexión cerrada.")

if __name__ == "__main__":
    main()

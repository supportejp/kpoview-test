import pandas as pd
from sqlalchemy import create_engine
from pathlib import Path

# ==================================================
# CONFIGURACIÓN DB
# ==================================================
DB_USER = "root"
DB_PASSWORD = "Agus0408$."
DB_HOST = "localhost"
DB_PORT = 3306
DB_NAME = "kposervicesprod"

# ==================================================
# PATH EXPORT
# ==================================================
BASE_DIR = Path(__file__).resolve().parent.parent
EXPORTS_DIR = BASE_DIR / "exports"
EXPORTS_DIR.mkdir(exist_ok=True)

OUT_PATH = EXPORTS_DIR / "fact_categoria_detalle.csv"

# ==================================================
# SQL
# ==================================================
SQL = """
SELECT
    er.fecha,
    er.dni_ejecutivo,
    CONCAT(ej.nombre, ' ', ej.apellido_paterno, ' ', ej.apellido_materno) AS nombre_completo,

    er.id_evaluador,
    CONCAT(u.nombre, ' ', u.apellidoPaterno, ' ', u.apellidoMaterno) AS nombre_completo_evaluador,

    cp.id AS id_categoria,
    cp.nombre_categoria,

    sa.id_subatributo,
    sa.nombre_subatributo,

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
    ON ej.id_ejecutivo = er.dni_ejecutivo
JOIN usuarios u
    ON u.id_usuario = er.id_evaluador
WHERE er.fecha IS NOT NULL;
"""

# ==================================================
# MAIN
# ==================================================
def main():
    print("Conectando a base de datos...")

    connection_string = (
        f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}"
        f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )

    engine = create_engine(connection_string)

    try:
        df = pd.read_sql(SQL, engine)
        print(f"Filas extraídas: {df.shape[0]}")

        # ==============================
        # LIMPIEZA
        # ==============================
        df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce").dt.normalize()
        df["puntaje_obtenido"] = pd.to_numeric(df["puntaje_obtenido"], errors="coerce")
        df["porcentaje_evaluacion"] = pd.to_numeric(df["porcentaje_evaluacion"], errors="coerce")

        df = df.dropna(subset=[
            "fecha",
            "puntaje_obtenido",
            "porcentaje_evaluacion",
            "id_subatributo",
            "nombre_subatributo"
        ])

        # ==============================
        # EXPORT
        # ==============================
        df.to_csv(OUT_PATH, index=False, encoding="utf-8-sig")

        print(f"OK -> {OUT_PATH}")
        print(f"Filas finales: {df.shape[0]}")

    except Exception as e:
        print("ERROR EN EXPORT:")
        print(e)

    finally:
        engine.dispose()
        print("Conexión cerrada.")


if __name__ == "__main__":
    main()

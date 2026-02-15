import pandas as pd

# Cargar datos
df = pd.read_csv("exports/fact_evaluacion_resumen.csv")

# Convertir fecha
df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")

# Filtrar periodo Nov 2025 - Feb 2026
inicio = "2025-11-01"
fin = "2026-02-28"

df_periodo = df[
    (df["fecha"] >= inicio) &
    (df["fecha"] <= fin)
].copy()

# Limpiar tipos
df_periodo["error_critico"] = pd.to_numeric(df_periodo["error_critico"], errors="coerce").fillna(0)

# Calcular risk por ejecutivo
risk = (
    df_periodo
    .groupby("dni_ejecutivo", as_index=False)
    .agg(
        evaluaciones=("id_evaluacion_resumen", "nunique"),
        errores=("error_critico", lambda x: (x == 1).sum())
    )
)

risk["risk_score"] = (
    (risk["errores"] / risk["evaluaciones"]).fillna(0) * 100
)

# Ordenar
risk = risk.sort_values("risk_score", ascending=False)

print("\n=== RISK SCORE NOV 2025 - FEB 2026 ===\n")
print(risk)

print("\nResumen general:")
print("Total evaluaciones:", len(df_periodo))
print("Total errores críticos:", df_periodo["error_critico"].sum())

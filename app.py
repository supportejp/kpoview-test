
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
import base64

# ==================================================
# CONFIGURACIÓN INICIAL
# ==================================================
st.set_page_config(page_title="KPOView BI", layout="wide")

# ==================================================
# ESTILOS GENERALES
# ==================================================
st.markdown("""
<style>

/* Fondo general */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stHeader"],
.main,
.block-container {
    background-color: #F2F1F9 !important;
}

/* Padding */
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

/* Cards */
.card {
    background-color: white;
    padding: 22px;
    border-radius: 18px;
    box-shadow: 0 8px 24px rgba(25, 72, 141, 0.08);
    margin-bottom: 24px;
    border: 1px solid rgba(25, 72, 141, 0.08);
}

/* Títulos */
h1, h2, h3 {
    color: #19488D;
}

/* Metrics */
[data-testid="stMetricValue"] {
    font-size: 26px;
    font-weight: 700;
    color: #19488D;
}

[data-testid="stMetricLabel"] {
    font-size: 13px;
    color: #6B7280;
}

/* Tablas */
.stDataFrame {
    border-radius: 14px;
    overflow: hidden;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: white;
    border-right: 1px solid rgba(25,72,141,0.08);
}

/* Filtros chips */
.filter-container {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 18px;
}

.filter-chip {
    background-color: #E6E8F9;
    color: #19488D;
    padding: 6px 12px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 500;
}
            
/* ============================= */
/* SIDEBAR COMPACTO */
/* ============================= */

section[data-testid="stSidebar"] > div {
    padding-top: 12px;
    padding-bottom: 12px;
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 0.5rem;
    padding-bottom: 0.5rem;
}

/* Reduce espacio entre elementos */
section[data-testid="stSidebar"] label {
    font-size: 12px;
    margin-bottom: 4px;
}

section[data-testid="stSidebar"] .stMultiSelect,
section[data-testid="stSidebar"] .stDateInput,
section[data-testid="stSidebar"] .stSelectbox {
    margin-bottom: 8px;
}

</style>
""", unsafe_allow_html=True)

# ==================================================
# RUTAS BASE
# ==================================================
BASE_DIR = Path(__file__).resolve().parent
EXPORTS_DIR = BASE_DIR / "exports"
LOGO_PATH = BASE_DIR / "assets" / "EJP1.png"

with open(LOGO_PATH, "rb") as f:
    logo_base64 = base64.b64encode(f.read()).decode()


# ==================================================
# CARGA DATA
# ==================================================
@st.cache_data
def load_data():
    df_fact = pd.read_csv(EXPORTS_DIR / "fact_evaluacion_resumen.csv")
    df_ejecutivo = pd.read_csv(EXPORTS_DIR / "dim_ejecutivo.csv")
    df_usuarios = pd.read_csv(EXPORTS_DIR / "dim_usuarios.csv")
    return df_fact, df_ejecutivo, df_usuarios

df_fact, df_ejecutivo, df_usuarios = load_data()

# ==================================================
# MODELO (MERGES)
# ==================================================
df_model = df_fact.merge(
    df_ejecutivo,
    left_on="dni_ejecutivo",
    right_on="id_ejecutivo",
    how="left"
)

df_model = df_model.merge(
    df_usuarios,
    left_on="id_evaluador",
    right_on="id_usuario",
    how="left",
    suffixes=("", "_evaluador")
)

# ==================================================
# LIMPIEZA
# ==================================================
df_model["fecha"] = pd.to_datetime(df_model["fecha"], errors="coerce").dt.normalize()
df_model["nota_total"] = pd.to_numeric(df_model["nota_total"], errors="coerce")
df_model["error_critico"] = pd.to_numeric(df_model["error_critico"], errors="coerce").fillna(0)
df_model["estado_x"] = df_model["estado_x"].astype(str).str.strip()
df_model["nombre_completo"] = df_model["nombre_completo"].astype(str).str.strip()
df_model["nombre_completo_evaluador"] = df_model["nombre_completo_evaluador"].astype(str).str.strip()

# ==================================================
# SIDEBAR PROFESIONAL
# ==================================================
with st.sidebar:

    st.markdown("#### Navegación")
    pagina = st.selectbox(
        "",
        [
            "Resumen Ejecutivo",
            "Impacto Operativo",
            "Inteligencia Predictiva",
            "Capa Ejecutiva",
            "Gestión Estratégica",
            "Scorecard Ejecutivo",
            "Forecast Estratégico"
        ]
    )

    st.markdown("---")

    st.markdown("#### Filtros Globales")

    # Listas únicas
    lista_ejecutivos = sorted(df_model["nombre_completo"].dropna().unique())
    lista_usuarios = sorted(df_model["nombre_completo_evaluador"].dropna().unique())
    df_det_temp = pd.read_csv(EXPORTS_DIR / "fact_categoria_detalle.csv")
    lista_categorias = sorted(df_det_temp["nombre_categoria"].dropna().unique())

    ejecutivo_seleccionado = st.multiselect(
        "Ejecutivo",
        options=lista_ejecutivos
    )

    usuario_seleccionado = st.multiselect(
        "Usuario",
        options=lista_usuarios
    )

    categoria_seleccionada = st.multiselect(
        "Categoría",
        options=lista_categorias
    )

    if len(categoria_seleccionada) == 0:
        categoria_seleccionada = lista_categorias

    if len(ejecutivo_seleccionado) == 0:
        ejecutivo_seleccionado = lista_ejecutivos

    if len(usuario_seleccionado) == 0:
        usuario_seleccionado = lista_usuarios

    # Fechas
    # ==================================================
# FECHAS (por defecto mes en curso)
# ==================================================

min_date = df_model["fecha"].min().date()
max_date = df_model["fecha"].max().date()

hoy = pd.Timestamp.today()

inicio_mes_actual = hoy.replace(day=1)
fin_mes_actual = inicio_mes_actual + pd.offsets.MonthEnd(0)

# Ajuste por si el dataset no tiene datos hasta hoy
inicio_default = max(inicio_mes_actual.date(), min_date)
fin_default = min(fin_mes_actual.date(), max_date)

rango_fechas = st.sidebar.date_input(
    "Rango de Fecha",
    value=(inicio_default, fin_default),
    min_value=min_date,
    max_value=max_date
)

# Manejo seguro
if isinstance(rango_fechas, tuple):
    fecha_inicio = rango_fechas[0]
    fecha_fin = rango_fechas[1] if len(rango_fechas) > 1 else rango_fechas[0]
else:
    fecha_inicio = rango_fechas
    fecha_fin = rango_fechas

st.sidebar.markdown("---")

st.sidebar.markdown(
f"""
<div style='text-align:center;margin-top:20px;opacity:0.25;'>
    <img src="data:image/png;base64,{logo_base64}" width="110">
    <div style='font-size:10px;color:#9CA3AF;margin-top:4px;'>
        Diseñado por EJPGroup
    </div>
</div>
""",
unsafe_allow_html=True
)



# ==================================================
# DF FILTRADO GLOBAL
# ==================================================
df_filtrado = df_model[
    (df_model["fecha"] >= pd.to_datetime(fecha_inicio)) &
    (df_model["fecha"] <= pd.to_datetime(fecha_fin)) &
    (df_model["nombre_completo"].isin(ejecutivo_seleccionado)) &
    (df_model["nombre_completo_evaluador"].isin(usuario_seleccionado)) &
    (df_model["nombre_categoria"].isin(categoria_seleccionada))
].copy()

# ==================================================
# FILTER CHIPS
# ==================================================
def render_filter_chips():

    chips = []

    if len(ejecutivo_seleccionado) < len(lista_ejecutivos):
        chips.append(f"Ejecutivo: {', '.join(ejecutivo_seleccionado)}")

    if len(usuario_seleccionado) < len(lista_usuarios):
        chips.append(f"Usuario: {', '.join(usuario_seleccionado)}")

    if len(categoria_seleccionada) < len(lista_categorias):
        chips.append(f"Categoría: {', '.join(categoria_seleccionada)}")

    chips.append(
        f"Fecha: {fecha_inicio.strftime('%d-%m-%Y')} → {fecha_fin.strftime('%d-%m-%Y')}"
    )

    if len(chips) > 0:
        st.markdown("<div class='filter-container'>", unsafe_allow_html=True)
        for chip in chips:
            st.markdown(
                f"<div class='filter-chip'>{chip}</div>",
                unsafe_allow_html=True
            )
        st.markdown("</div>", unsafe_allow_html=True)

# ==================================================
# PÁGINAS
# ==================================================

# ================================
# RESUMEN EJECUTIVO
# ================================
if pagina == "Resumen Ejecutivo":

    st.title("Resumen Ejecutivo de Evaluaciones")
    render_filter_chips()

    # ==================================================
    # KPI CALCULOS (SIN CAMBIOS)
    # ==================================================
    total_evaluaciones = len(df_filtrado)

    if total_evaluaciones > 0:
        nota_promedio = df_filtrado["nota_total"].mean()
        pct_error_critico = (df_filtrado["error_critico"] == 1).mean() * 100
        pct_rechazadas = (df_filtrado["estado_x"].str.upper() == "RECHAZADO").mean() * 100
        pct_bajo_90 = (df_filtrado["nota_total"] < 90).mean() * 100
    else:
        nota_promedio = 0
        pct_error_critico = 0
        pct_rechazadas = 0
        pct_bajo_90 = 0

    # ==================================================
    # VARIACIONES VS MES ANTERIOR (SIN CAMBIOS)
    # ==================================================
    fecha_ref = pd.to_datetime(fecha_fin)

    mes_actual_inicio = fecha_ref.replace(day=1)
    mes_actual_fin = mes_actual_inicio + pd.offsets.MonthEnd(0)

    mes_anterior_inicio = mes_actual_inicio - pd.offsets.MonthBegin(1)
    mes_anterior_fin = mes_actual_inicio - pd.offsets.Day(1)

    df_mes_actual = df_model[
        (df_model["fecha"] >= mes_actual_inicio) &
        (df_model["fecha"] <= mes_actual_fin)
    ]

    df_mes_anterior = df_model[
        (df_model["fecha"] >= mes_anterior_inicio) &
        (df_model["fecha"] <= mes_anterior_fin)
    ]

    nota_actual = df_mes_actual["nota_total"].mean()
    nota_anterior = df_mes_anterior["nota_total"].mean()

    variacion_nota = ((nota_actual - nota_anterior) / nota_anterior * 100) if pd.notna(nota_anterior) and nota_anterior != 0 else 0

    error_actual = (df_mes_actual["error_critico"] == 1).mean() * 100
    error_anterior = (df_mes_anterior["error_critico"] == 1).mean() * 100

    variacion_error = ((error_actual - error_anterior) / error_anterior * 100) if pd.notna(error_anterior) and error_anterior != 0 else 0

    # ==================================================
    # BLOQUE 1 – INDICADORES CLAVE
    # ==================================================
    col_title, col_help = st.columns([0.94, 0.06])

    with col_title:
        st.subheader("Indicadores Clave del Período")

    with col_help:
        st.markdown(
            "<span title='Indicadores agregados del desempeño evaluado según filtros seleccionados.' style='cursor: help;'>ⓘ</span>",
            unsafe_allow_html=True
        )

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("Evaluaciones Totales", f"{total_evaluaciones:,}".replace(",", "."))
    col2.metric("Nota Promedio", f"{nota_promedio:.1f}")
    col3.metric("Error Crítico (%)", f"{pct_error_critico:.2f}%")
    col4.metric("Rechazos (%)", f"{pct_rechazadas:.2f}%")
    col5.metric("Notas Bajo 90 (%)", f"{pct_bajo_90:.2f}%")

    col6, col7 = st.columns(2)

    col6.metric("Variación Nota vs Mes Anterior", f"{variacion_nota:.2f}%", delta=f"{variacion_nota:.2f}%")
    col7.metric("Variación Error Crítico vs Mes Anterior", f"{variacion_error:.2f}%", delta=f"{variacion_error:.2f}%")

    st.divider()

    # ==================================================
    # BLOQUE 2 – EVOLUCIÓN TEMPORAL
    # ==================================================
    col_title2, col_help2 = st.columns([0.94, 0.06])

    with col_title2:
        st.subheader("Evolución de Evaluaciones y Calidad")

    with col_help2:
        st.markdown(
            "<span title='Comportamiento diario del volumen evaluado y la calidad promedio en el período seleccionado.' style='cursor: help;'>ⓘ</span>",
            unsafe_allow_html=True
        )

    df_eval_por_dia = (
        df_filtrado.groupby("fecha").size().reset_index(name="evaluaciones")
    )

    df_calendar_plot = pd.DataFrame({
        "fecha": pd.date_range(start=pd.to_datetime(fecha_inicio), end=pd.to_datetime(fecha_fin))
    })

    df_linea = df_calendar_plot.merge(df_eval_por_dia, on="fecha", how="left")
    df_linea["evaluaciones"] = df_linea["evaluaciones"].fillna(0)

    fig_linea = px.line(df_linea, x="fecha", y="evaluaciones", markers=True)
    fig_linea.update_layout(
        height=380,
        xaxis_title="Fecha",
        yaxis_title="Cantidad de Evaluaciones"
    )

    df_nota_por_dia = (
        df_filtrado.groupby("fecha")["nota_total"].mean().reset_index(name="nota_promedio")
    )

    df_linea_nota = df_calendar_plot.merge(df_nota_por_dia, on="fecha", how="left")

    fig_linea_nota = px.line(df_linea_nota, x="fecha", y="nota_promedio", markers=True)
    fig_linea_nota.update_layout(
        height=380,
        xaxis_title="Fecha",
        yaxis_title="Nota Promedio"
    )

    col_g1, col_g2 = st.columns(2)
    with col_g1:
        st.plotly_chart(fig_linea, use_container_width=True)
    with col_g2:
        st.plotly_chart(fig_linea_nota, use_container_width=True)

    st.divider()

    # ==================================================
    # BLOQUE 3 – ANÁLISIS POR EJECUTIVO
    # ==================================================
    col_title3, col_help3 = st.columns([0.94, 0.06])

    with col_title3:
        st.subheader("Análisis Comparativo por Ejecutivo")

    with col_help3:
        st.markdown(
            "<span title='Comparación de volumen evaluado y desempeño promedio entre ejecutivos.' style='cursor: help;'>ⓘ</span>",
            unsafe_allow_html=True
        )

    df_ejecutivo_total = (
        df_filtrado.groupby("nombre_completo")
        .size()
        .reset_index(name="evaluaciones")
        .sort_values("evaluaciones", ascending=False)
    )

    fig_bar_ejecutivo = px.bar(
        df_ejecutivo_total,
        x="evaluaciones",
        y="nombre_completo",
        orientation="h"
    )

    fig_bar_ejecutivo.update_layout(
        height=380,
        xaxis_title="Cantidad de Evaluaciones",
        yaxis_title="Ejecutivo",
        yaxis=dict(autorange="reversed")
    )

    df_ejecutivo_nota = (
        df_filtrado.groupby("nombre_completo")["nota_total"]
        .mean()
        .reset_index(name="nota_promedio")
        .sort_values("nota_promedio", ascending=False)
    )

    fig_bar_nota = px.bar(
        df_ejecutivo_nota,
        x="nota_promedio",
        y="nombre_completo",
        orientation="h"
    )

    fig_bar_nota.update_layout(
        height=380,
        xaxis_title="Nota Promedio",
        yaxis_title="Ejecutivo",
        yaxis=dict(autorange="reversed")
    )

    col_g3, col_g4 = st.columns(2)
    with col_g3:
        st.plotly_chart(fig_bar_ejecutivo, use_container_width=True)
    with col_g4:
        st.plotly_chart(fig_bar_nota, use_container_width=True)

    st.divider()

    # ==================================================
    # BLOQUE 4 – DETALLE EJECUTIVO
    # ==================================================
    col_title4, col_help4 = st.columns([0.94, 0.06])

    with col_title4:
        st.subheader("Detalle Ejecutivo Consolidado")

    with col_help4:
        st.markdown(
            "<span title='Resumen consolidado por ejecutivo incluyendo volumen, calidad y métricas críticas.' style='cursor: help;'>ⓘ</span>",
            unsafe_allow_html=True
        )

    df_tabla = (
        df_filtrado.groupby("nombre_completo")
        .agg(
            evaluaciones=("nota_total", "size"),
            nota_promedio=("nota_total", "mean"),
            rechazadas=("estado_x", lambda x: (x.str.upper() == "RECHAZADO").sum()),
            errores_criticos=("error_critico", lambda x: (x == 1).sum())
        )
        .reset_index()
    )

    df_tabla["rechazos (%)"] = (df_tabla["rechazadas"] / df_tabla["evaluaciones"] * 100)
    df_tabla["error_crítico (%)"] = (df_tabla["errores_criticos"] / df_tabla["evaluaciones"] * 100)

    df_tabla = df_tabla.sort_values("evaluaciones", ascending=False)

    df_tabla = df_tabla.rename(columns={
        "nombre_completo": "Ejecutivo",
        "evaluaciones": "Evaluaciones",
        "nota_promedio": "Nota Promedio"
    })

    # ------------------------------
    # FORMATO CONDICIONAL RESTAURADO
    # ------------------------------

    def color_nota(val):
        if val < 85:
            return "background-color: rgba(255, 0, 0, 0.25)"
        elif 85 <= val < 90:
            return "background-color: rgba(255, 204, 0, 0.35)"
        else:
            return "background-color: rgba(0, 200, 0, 0.20)"

    def color_error(val):
        if val > 10:
            return "background-color: rgba(255, 0, 0, 0.20)"
        return ""

    styled = (
        df_tabla.style
        .format({
            "Nota Promedio": "{:.1f}",
            "rechazos (%)": "{:.2f}%",
            "error_crítico (%)": "{:.2f}%"
        })
        .applymap(color_nota, subset=["Nota Promedio"])
        .applymap(color_error, subset=["rechazos (%)", "error_crítico (%)"])
    )

    st.dataframe(styled, use_container_width=True)

# ================================
# IMPACTO OPERATIVO
# ================================

elif pagina == "Impacto Operativo":

    st.title("Impacto Operativo")
    render_filter_chips()

    # ==================================================
    # CARGA DATA
    # ==================================================
    df_det = pd.read_csv(EXPORTS_DIR / "fact_categoria_detalle.csv")
    df_det["fecha"] = pd.to_datetime(df_det["fecha"], errors="coerce").dt.normalize()

    df_det_filtrado = df_det[
        (df_det["fecha"] >= pd.to_datetime(fecha_inicio)) &
        (df_det["fecha"] <= pd.to_datetime(fecha_fin)) &
        (df_det["nombre_completo"].isin(ejecutivo_seleccionado)) &
        (df_det["nombre_completo_evaluador"].isin(usuario_seleccionado)) &
        (df_det["nombre_categoria"].isin(categoria_seleccionada))
    ].copy()

    # ==================================================
    # CATEGORÍA
    # ==================================================
    agg_cat = (
        df_det_filtrado
        .groupby(["nombre_completo", "nombre_categoria"], as_index=False)
        .agg(
            suma_puntaje=("puntaje_obtenido", "sum"),
            suma_maximo=("porcentaje_evaluacion", "sum")
        )
    )

    agg_cat = agg_cat[agg_cat["suma_maximo"] > 0]
    agg_cat["score_categoria"] = (agg_cat["suma_puntaje"] / agg_cat["suma_maximo"]) * 100

    matriz = agg_cat.pivot(
        index="nombre_completo",
        columns="nombre_categoria",
        values="score_categoria"
    )

    fig_heatmap = px.imshow(
        matriz,
        aspect="auto",
        color_continuous_scale=[
            [0, "#DC2626"],
            [0.5, "#F59E0B"],
            [1, "#16A34A"]
        ],
        labels=dict(color="Score (%)")
    )

    fig_heatmap.update_layout(
        height=420,
        xaxis_title="Categoría",
        yaxis_title="Ejecutivo"
    )

    impacto_cat = (
        agg_cat
        .groupby("nombre_categoria")["score_categoria"]
        .mean()
        .reset_index()
    )

    impacto_cat["impacto"] = 100 - impacto_cat["score_categoria"]
    impacto_cat = impacto_cat.sort_values("impacto", ascending=False)

    fig_impacto_cat = px.bar(
        impacto_cat,
        x="impacto",
        y="nombre_categoria",
        orientation="h"
    )

    fig_impacto_cat.update_layout(
        height=420,
        xaxis_title="Brecha Promedio (%)",
        yaxis_title="Categoría",
        yaxis=dict(autorange="reversed")
    )

    fig_impacto_cat.update_traces(marker_color="#19488D")

    # ==================================================
    # SUBATRIBUTOS
    # ==================================================
    df_top = (
        df_det_filtrado
        .groupby("nombre_subatributo")
        .agg(
            suma_puntaje=("puntaje_obtenido", "sum"),
            suma_maximo=("porcentaje_evaluacion", "sum"),
            volumen=("nombre_subatributo", "count")
        )
        .reset_index()
    )

    df_top = df_top[df_top["suma_maximo"] > 0]
    df_top["score"] = (df_top["suma_puntaje"] / df_top["suma_maximo"]) * 100
    df_top["impacto_pct"] = 100 - df_top["score"]
    df_top["impacto_real"] = df_top["impacto_pct"] * df_top["volumen"]
    df_top["percentil"] = df_top["impacto_real"].rank(pct=True)

    def clasificar_prioridad(p):
        if p >= 0.7:
            return "🔴 Alta"
        elif p >= 0.3:
            return "🟡 Media"
        else:
            return "🟢 Baja"

    df_top["prioridad"] = df_top["percentil"].apply(clasificar_prioridad)

    # ==================================================
    # ESTADO OPERATIVO GENERAL
    # ==================================================
    col_title, col_help = st.columns([0.94, 0.06])
    with col_title:
        st.subheader("Estado Operativo General")
    with col_help:
        st.markdown(
            "<span title='Resumen del nivel de riesgo operativo considerando distribución de subatributos críticos.' style='cursor: help;'>ⓘ</span>",
            unsafe_allow_html=True
        )

    col1, col2, col3, col4 = st.columns(4)

    total_subs = len(df_top)
    subs_altos = len(df_top[df_top["prioridad"] == "🔴 Alta"])
    score_promedio = df_top["score"].mean()

    ratio_alto = subs_altos / total_subs if total_subs > 0 else 0

    if ratio_alto >= 0.4:
        riesgo = "🔴 Alto"
    elif ratio_alto >= 0.2:
        riesgo = "🟡 Medio"
    else:
        riesgo = "🟢 Bajo"

    col1.metric("Riesgo Operativo", riesgo)
    col2.metric("Total Subatributos", total_subs)
    col3.metric("Alta Prioridad", subs_altos)
    col4.metric("Score Promedio (%)", f"{score_promedio:.2f}")

    st.divider()

    # ==================================================
    # DIAGNÓSTICO MACRO
    # ==================================================
    col_title2, col_help2 = st.columns([0.94, 0.06])
    with col_title2:
        st.subheader("Diagnóstico Macro")
    with col_help2:
        st.markdown(
            "<span title='Heatmap por ejecutivo y brecha promedio por categoría.' style='cursor: help;'>ⓘ</span>",
            unsafe_allow_html=True
        )

    col5, col6 = st.columns(2)
    with col5:
        st.plotly_chart(fig_heatmap, use_container_width=True)
    with col6:
        st.plotly_chart(fig_impacto_cat, use_container_width=True)

    st.divider()

    # ==================================================
    # SUBATRIBUTOS CRÍTICOS
    # ==================================================
    col_title3, col_help3 = st.columns([0.94, 0.06])
    with col_title3:
        st.subheader("Subatributos Críticos")
    with col_help3:
        st.markdown(
            "<span title='Ranking por impacto real y análisis de volumen vs brecha.' style='cursor: help;'>ⓘ</span>",
            unsafe_allow_html=True
        )

    df_top10 = df_top.sort_values("impacto_real", ascending=False).head(10)

    col7, col8 = st.columns(2)

    with col7:
        fig_top10 = px.bar(
            df_top10,
            x="impacto_real",
            y="nombre_subatributo",
            orientation="h"
        )
        fig_top10.update_layout(
            height=420,
            xaxis_title="Impacto Real",
            yaxis_title="Subatributo",
            yaxis=dict(autorange="reversed")
        )
        st.plotly_chart(fig_top10, use_container_width=True)

    with col8:
        fig_scatter = px.scatter(
            df_top,
            x="volumen",
            y="impacto_pct",
            size="impacto_real",
            hover_name="nombre_subatributo",
            size_max=50
        )
        fig_scatter.update_layout(
            height=420,
            xaxis_title="Volumen Evaluaciones",
            yaxis_title="Brecha (%)"
        )
        fig_scatter.update_traces(marker_color="#19488D")
        st.plotly_chart(fig_scatter, use_container_width=True)

    st.divider()

    # ==================================================
    # DETALLE EJECUTIVO COMPLETO
    # ==================================================
    col_title5, col_help5 = st.columns([0.94, 0.06])
    with col_title5:
        st.subheader("Detalle Ejecutivo Completo")
    with col_help5:
        st.markdown(
            "<span title='Detalle completo de impacto, brecha y prioridad por subatributo.' style='cursor: help;'>ⓘ</span>",
            unsafe_allow_html=True
        )

    df_tabla_final = df_top.sort_values("impacto_real", ascending=False).copy()

    df_tabla_final = df_tabla_final[[
        "nombre_subatributo",
        "volumen",
        "score",
        "impacto_pct",
        "impacto_real",
        "prioridad"
    ]]

    df_tabla_final = df_tabla_final.rename(columns={
        "nombre_subatributo": "Subatributo",
        "volumen": "Volumen",
        "score": "Score (%)",
        "impacto_pct": "Brecha (%)",
        "impacto_real": "Impacto Real",
        "prioridad": "Prioridad"
    })

    def color_prioridad(val):
        if "Alta" in val:
            return "color: #DC2626; font-weight: 600;"
        elif "Media" in val:
            return "color: #F59E0B; font-weight: 600;"
        else:
            return "color: #16A34A; font-weight: 600;"

    styled_df = (
        df_tabla_final.style
        .format({
            "Score (%)": "{:.1f}",
            "Brecha (%)": "{:.1f}",
            "Impacto Real": "{:.2f}"
        })
        .applymap(color_prioridad, subset=["Prioridad"])
    )

    st.dataframe(styled_df, use_container_width=True, height=420)

# ================================
# INTELIGENCIA PREDICTIVA
# ================================
elif pagina == "Inteligencia Predictiva":

    st.title("Inteligencia Predictiva")
    render_filter_chips()

    # =============================
    # Ventana de Análisis (Segmented Control SaaS — FUNCIONAL)
    # =============================

    ventana_opciones = {
        "30 días": 30,
        "60 días": 60,
        "90 días": 90,
        "Rango filtrado": None
    }

    st.markdown("### Ventana de análisis")

    # Estado persistente
    if "ventana_label" not in st.session_state:
        st.session_state.ventana_label = "30 días"

    def _set_ventana(label: str):
        st.session_state.ventana_label = label

    cols = st.columns(len(ventana_opciones), gap="small")

    for i, label in enumerate(ventana_opciones.keys()):
        is_active = (st.session_state.ventana_label == label)

        cols[i].button(
            label,
            key=f"btn_ventana_{i}",
            use_container_width=True,
            type="primary" if is_active else "secondary",
            on_click=_set_ventana,
            args=(label,)
        )

    # Debug visual (para verificar que sí cambia)
    st.caption(f"Ventana seleccionada: **{st.session_state.ventana_label}**")

    ventana_dias = ventana_opciones[st.session_state.ventana_label]

    # ==================================================
    # BASE DE DATOS
    # ==================================================
    df_pred = df_model[
        (df_model["nombre_completo"].isin(ejecutivo_seleccionado)) &
        (df_model["nombre_completo_evaluador"].isin(usuario_seleccionado))
    ].copy()

    df_det = pd.read_csv(EXPORTS_DIR / "fact_categoria_detalle.csv")
    df_det["fecha"] = pd.to_datetime(df_det["fecha"], errors="coerce").dt.normalize()

    df_det_filtrado = df_det[
        (df_det["fecha"] >= pd.to_datetime(fecha_inicio)) &
        (df_det["fecha"] <= pd.to_datetime(fecha_fin)) &
        (df_det["nombre_completo"].isin(ejecutivo_seleccionado)) &
        (df_det["nombre_completo_evaluador"].isin(usuario_seleccionado)) &
        (df_det["nombre_categoria"].isin(categoria_seleccionada))
    ].copy()

    if df_pred.empty:
        st.info("No hay datos con los filtros actuales.")
    else:

        df_pred["fecha"] = pd.to_datetime(df_pred["fecha"], errors="coerce").dt.normalize()
        df_pred["error_critico"] = pd.to_numeric(df_pred["error_critico"], errors="coerce").fillna(0)

        fecha_ref = pd.to_datetime(fecha_fin)

        if ventana_dias is None:
            # Usa el rango global filtrado (fecha_inicio / fecha_fin)
            df_w0 = df_pred[
            (df_pred["fecha"] >= pd.to_datetime(fecha_inicio)) &
            (df_pred["fecha"] <= pd.to_datetime(fecha_fin))
            ].copy()
            df_w1 = pd.DataFrame()
        else:
            w0_ini = fecha_ref - pd.Timedelta(days=ventana_dias - 1)
            w1_ini = fecha_ref - pd.Timedelta(days=(ventana_dias * 2) - 1)
            w1_fin = fecha_ref - pd.Timedelta(days=ventana_dias)

            df_w0 = df_pred[(df_pred["fecha"] >= w0_ini) & (df_pred["fecha"] <= fecha_ref)].copy()
            df_w1 = df_pred[(df_pred["fecha"] >= w1_ini) & (df_pred["fecha"] <= w1_fin)].copy()

        if df_w0.empty:
            df_w0 = df_pred.copy()

        # ==================================================
        # MODELO DE RIESGO (ORIGINAL, SIN CAMBIOS)
        # ==================================================
        g0 = (
            df_w0.groupby("nombre_completo", as_index=False)
            .agg(
                evaluaciones=("id_evaluacion_resumen", "nunique"),
                errores=("error_critico", lambda x: (x == 1).sum()),
            )
        )

        g0["prob_error_actual"] = (g0["errores"] / g0["evaluaciones"]).fillna(0)

        if df_w1.empty:
            g1 = pd.DataFrame(columns=["nombre_completo", "prob_error_prev"])
        else:
            g1 = (
                df_w1.groupby("nombre_completo", as_index=False)
                .agg(
                    evaluaciones_prev=("id_evaluacion_resumen", "nunique"),
                    errores_prev=("error_critico", lambda x: (x == 1).sum()),
                )
            )
            g1["prob_error_prev"] = (g1["errores_prev"] / g1["evaluaciones_prev"]).fillna(0)

        risk = g0.merge(
            g1[["nombre_completo", "prob_error_prev"]],
            on="nombre_completo",
            how="left"
        )

        risk["prob_error_prev"] = risk["prob_error_prev"].fillna(0)
        risk["variacion"] = risk["prob_error_actual"] - risk["prob_error_prev"]
        risk["confianza"] = (risk["evaluaciones"] / (risk["evaluaciones"] + 20)).fillna(0)

        risk["indice_riesgo"] = (
            (risk["prob_error_actual"] * 100 * 0.70) +
            (risk["variacion"].clip(lower=0) * 100 * 0.20)
        )

        risk["indice_riesgo"] = (
            risk["indice_riesgo"] * (0.6 + 0.4 * risk["confianza"])
        ).clip(0, 100)

        def semaforo(x):
            if x >= 70:
                return "🔴 Alto"
            elif x >= 40:
                return "🟡 Medio"
            else:
                return "🟢 Bajo"

        risk["nivel"] = risk["indice_riesgo"].apply(semaforo)
        risk = risk.sort_values("indice_riesgo", ascending=False)

        # ==================================================
        # KPIs
        # ==================================================
        col_title, col_help = st.columns([0.94, 0.06])
        with col_title:
            st.subheader("Estado General de Riesgo")
        with col_help:
            st.markdown(
                "<span title='Indicadores agregados del modelo predictivo de error crítico.' style='cursor: help;'>ⓘ</span>",
                unsafe_allow_html=True
            )

        c1, c2, c3, c4 = st.columns(4)

        p_global = (df_w0["error_critico"] == 1).mean() * 100 if len(df_w0) else 0
        top_exec = risk.iloc[0]["nombre_completo"] if not risk.empty else "-"
        top_score = risk.iloc[0]["indice_riesgo"] if not risk.empty else 0
        altos = (risk["nivel"] == "🔴 Alto").sum()

        c1.metric("Probabilidad Global (%)", f"{p_global:.1f}")
        c2.metric("Ejecutivo Mayor Riesgo", top_exec)
        c3.metric("Índice Riesgo Máximo", f"{top_score:.0f}/100")
        c4.metric("Ejecutivos Riesgo Alto", f"{altos}")

        st.divider()

        # ==================================================
        # SLIDER ARRIBA DEL BLOQUE
        # ==================================================
        topN = st.slider("Top ejecutivos a mostrar", 5, 30, 10)

        # ==================================================
        # RANKING + MATRIZ ALINEADOS
        # ==================================================
        col_title2, col_help2 = st.columns([0.94, 0.06])
        with col_title2:
            st.subheader("Comparación de Ejecutivos")
        with col_help2:
            st.markdown(
                "<span title='Ranking por índice de riesgo y matriz de volumen vs riesgo.' style='cursor: help;'>ⓘ</span>",
                unsafe_allow_html=True
            )

        col_left, col_right = st.columns(2)

        with col_left:
            risk_top = risk.head(topN)

            fig_rank = px.bar(
                risk_top,
                x="indice_riesgo",
                y="nombre_completo",
                orientation="h",
                text="nivel"
            )

            fig_rank.update_traces(marker_color="#6560F0")
            fig_rank.update_layout(
                height=380,
                xaxis_title="Índice de Riesgo (0–100)",
                yaxis_title="Ejecutivo",
                yaxis=dict(autorange="reversed")
            )

            st.plotly_chart(fig_rank, use_container_width=True)

        with col_right:
            fig_matrix = px.scatter(
                risk,
                x="evaluaciones",
                y="indice_riesgo",
                size="confianza",
                hover_name="nombre_completo",
                labels={
                    "evaluaciones": "Evaluaciones",
                    "indice_riesgo": "Índice de Riesgo"
                }
            )

            fig_matrix.update_traces(marker_color="#19488D")
            fig_matrix.update_layout(height=380)

            st.plotly_chart(fig_matrix, use_container_width=True)

        st.divider()

        # ==================================================
        # DETALLE EJECUTIVO
        # ==================================================
        col_title3, col_help3 = st.columns([0.94, 0.06])
        with col_title3:
            st.subheader("Detalle Ejecutivo")
        with col_help3:
            st.markdown(
                "<span title='Detalle técnico del modelo predictivo por ejecutivo.' style='cursor: help;'>ⓘ</span>",
                unsafe_allow_html=True
            )

        tabla = risk.copy()
        tabla["Error Actual (%)"] = tabla["prob_error_actual"] * 100
        tabla["Error Anterior (%)"] = tabla["prob_error_prev"] * 100
        tabla["Variación (%)"] = tabla["variacion"] * 100

        tabla = tabla[[
            "nombre_completo",
            "nivel",
            "indice_riesgo",
            "evaluaciones",
            "Error Actual (%)",
            "Error Anterior (%)",
            "Variación (%)"
        ]].rename(columns={
            "nombre_completo": "Ejecutivo",
            "nivel": "Nivel",
            "indice_riesgo": "Índice de Riesgo",
            "evaluaciones": "Evaluaciones"
        })

        styled = tabla.style.format({
            "Índice de Riesgo": "{:.0f}",
            "Error Actual (%)": "{:.1f}",
            "Error Anterior (%)": "{:.1f}",
            "Variación (%)": "{:.1f}"
        })

        st.dataframe(styled, use_container_width=True, height=360)

        st.divider()

        # ==================================================
        # PRIORITY INDEX
        # ==================================================
        df_top = (
            df_det_filtrado
            .groupby("nombre_subatributo", as_index=False)
            .agg(
                volumen=("puntaje_obtenido", "count"),
                score=("puntaje_obtenido", "mean")
            )
        )

        df_top["impacto_real"] = (100 - df_top["score"]) * df_top["volumen"]

        impacto_base = df_top.copy()

        if impacto_base["impacto_real"].max() > 0:
            impacto_base["impacto_norm"] = (
                impacto_base["impacto_real"] /
                impacto_base["impacto_real"].max()
            ) * 100
        else:
            impacto_base["impacto_norm"] = 0

        if impacto_base["volumen"].max() > 0:
            impacto_base["volumen_norm"] = (
                impacto_base["volumen"] /
                impacto_base["volumen"].max()
            ) * 100
        else:
            impacto_base["volumen_norm"] = 0

        risk_promedio = risk["indice_riesgo"].mean() if not risk.empty else 0

        impacto_base["priority_index"] = (
            impacto_base["impacto_norm"] * 0.5 +
            risk_promedio * 0.3 +
            impacto_base["volumen_norm"] * 0.2
        )

        impacto_base = impacto_base.sort_values("priority_index", ascending=False)
        top_reco = impacto_base.head(10)

        col_title4, col_help4 = st.columns([0.94, 0.06])
        with col_title4:
            st.subheader("Recomendaciones Automáticas")
        with col_help4:
            st.markdown(
                "<span title='Priorización automática basada en impacto operativo y riesgo promedio.' style='cursor: help;'>ⓘ</span>",
                unsafe_allow_html=True
            )

        fig_pi = px.bar(
            top_reco,
            x="priority_index",
            y="nombre_subatributo",
            orientation="h",
            text="priority_index"
        )

        fig_pi.update_traces(
            marker_color="#19488D",
            texttemplate="%{text:.1f}",
            textposition="outside"
        )

        fig_pi.update_layout(
            height=380,
            xaxis_title="Priority Index",
            yaxis=dict(autorange="reversed")
        )

        st.plotly_chart(fig_pi, use_container_width=True)

        tabla_pi = top_reco[[
            "nombre_subatributo",
            "priority_index",
            "impacto_real",
            "volumen"
        ]].rename(columns={
            "nombre_subatributo": "Subatributo",
            "priority_index": "Priority Index",
            "impacto_real": "Impacto Real",
            "volumen": "Volumen"
        })

        styled_pi = tabla_pi.style.format({
            "Priority Index": "{:.1f}",
            "Impacto Real": "{:.1f}"
        })

        st.dataframe(styled_pi, use_container_width=True, height=340)

# ================================
# CAPA EJECUTIVA
# ================================
elif pagina == "Capa Ejecutiva":

    st.title("Resumen Ejecutivo de Desempeño")
    render_filter_chips()

    # =============================
    # BASE EJECUTIVOS
    # =============================
    df_exec = df_filtrado.copy()

    df_exec["nota_total"] = pd.to_numeric(df_exec["nota_total"], errors="coerce")
    df_exec["error_critico"] = pd.to_numeric(df_exec["error_critico"], errors="coerce").fillna(0)

    base = (
        df_exec.groupby(["dni_ejecutivo", "nombre_completo"], as_index=False)
        .agg(
            nota_promedio=("nota_total", "mean"),
            evaluaciones=("id_evaluacion_resumen", "nunique"),
            errores=("error_critico", lambda x: (x == 1).sum())
        )
    )

    base["error_pct"] = (base["errores"] / base["evaluaciones"]).fillna(0) * 100

    # =============================
    # TENDENCIA
    # =============================
    fecha_ref = pd.to_datetime(fecha_fin)

    w0_ini = fecha_ref - pd.Timedelta(days=29)
    w1_ini = fecha_ref - pd.Timedelta(days=59)
    w1_fin = fecha_ref - pd.Timedelta(days=30)

    df_w0 = df_exec[df_exec["fecha"] >= w0_ini]
    df_w1 = df_exec[(df_exec["fecha"] >= w1_ini) & (df_exec["fecha"] <= w1_fin)]

    trend_now = df_w0.groupby("nombre_completo")["nota_total"].mean()
    trend_prev = df_w1.groupby("nombre_completo")["nota_total"].mean()

    base["trend_nota"] = (
        trend_now - trend_prev
    ).reindex(base["nombre_completo"]).fillna(0).values

    # =============================
    # RISK
    # =============================
    risk_local = (
        df_exec.groupby(["dni_ejecutivo", "nombre_completo"], as_index=False)
        .agg(
            evaluaciones=("id_evaluacion_resumen", "nunique"),
            errores=("error_critico", lambda x: (x == 1).sum())
        )
    )

    risk_local["risk_score"] = (
        (risk_local["errores"] / risk_local["evaluaciones"])
        .fillna(0) * 100
    )

    base = base.merge(
        risk_local[["dni_ejecutivo", "risk_score"]],
        on="dni_ejecutivo",
        how="left"
    )

    base["risk_score"] = base["risk_score"].fillna(0)

    # =============================
    # IMPACTO OPERATIVO
    # =============================
    df_det = pd.read_csv(EXPORTS_DIR / "fact_categoria_detalle.csv")
    df_det["fecha"] = pd.to_datetime(df_det["fecha"], errors="coerce")

    df_det_exec = df_det[
        (df_det["fecha"] >= pd.to_datetime(fecha_inicio)) &
        (df_det["fecha"] <= pd.to_datetime(fecha_fin))
    ]

    impacto_exec = (
        df_det_exec.groupby("nombre_completo")
        .agg(
            score=("puntaje_obtenido", "mean"),
            volumen=("puntaje_obtenido", "count")
        )
    )

    impacto_exec["impacto_real"] = (100 - impacto_exec["score"]) * impacto_exec["volumen"]

    base["impacto_real"] = (
        base["nombre_completo"]
        .map(impacto_exec["impacto_real"])
        .fillna(0)
    )

    # =============================
    # NORMALIZACIÓN
    # =============================
    def normalize(series):
        if series.max() == 0:
            return series
        return (series / series.max()) * 100

    base["impacto_norm"] = normalize(base["impacto_real"])
    base["risk_inv"] = 100 - base["risk_score"]

    # =============================
    # EPI
    # =============================
    base["EPI"] = (
        base["nota_promedio"] * 0.4 +
        base["trend_nota"].clip(lower=0) * 0.2 +
        base["risk_inv"] * 0.2 +
        (100 - base["impacto_norm"]) * 0.2
    ).clip(0, 100)

    def clasificacion(x):
        if x >= 85:
            return "Excelente"
        elif x >= 75:
            return "Sólido"
        elif x >= 60:
            return "Riesgo"
        else:
            return "Crítico"

    base["nivel"] = base["EPI"].apply(clasificacion)

    # ==================================================
    # ALERTAS ESTRATÉGICAS
    # ==================================================
    col_title, col_help = st.columns([0.94, 0.06])

    with col_title:
        st.subheader("Alertas Estratégicas")

    with col_help:
        st.markdown(
            "<span title='Identifica ejecutivos con riesgo elevado, caída significativa o concentración de impacto operativo.' style='cursor: help;'>ⓘ</span>",
            unsafe_allow_html=True
        )

    alertas = []

    riesgo_alto = risk_local[risk_local["risk_score"] >= 70]

    if not riesgo_alto.empty:
        for _, row in riesgo_alto.iterrows():
            alertas.append(
                f"{row['nombre_completo']} presenta riesgo elevado ({row['risk_score']:.1f}%)."
            )

    caida = base[base["trend_nota"] <= -3]

    if not caida.empty:
        for _, row in caida.iterrows():
            alertas.append(
                f"{row['nombre_completo']} muestra deterioro relevante en tendencia ({row['trend_nota']:.1f} pts)."
            )

    if base["impacto_real"].sum() > 0:
        top_impacto = base.sort_values("impacto_real", ascending=False).head(1)
        if not top_impacto.empty:
            alertas.append(
                f"{top_impacto.iloc[0]['nombre_completo']} concentra mayor impacto operativo actual."
            )

    if alertas:
        for alerta in alertas:
            st.markdown(f"- {alerta}")
    else:
        st.success("No se detectan alertas críticas en el período actual.")

    st.divider()

    # ==================================================
    # EPI
    # ==================================================
    col_title2, col_help2 = st.columns([0.94, 0.06])

    with col_title2:
        st.subheader("Índice de Desempeño Ejecutivo")

    with col_help2:
        st.markdown(
            "<span title='Indicador compuesto (0–100) que integra nota promedio, tendencia, riesgo e impacto operativo.' style='cursor: help;'>ⓘ</span>",
            unsafe_allow_html=True
        )

    base = base.sort_values("EPI", ascending=False)

    fig_epi = px.bar(
        base,
        x="EPI",
        y="nombre_completo",
        orientation="h",
        text="nivel"
    )

    fig_epi.update_traces(marker_color="#19488D")
    fig_epi.update_layout(
        height=380,
        xaxis_title="Índice de Desempeño (0–100)",
        yaxis_title="Ejecutivo",
        yaxis=dict(autorange="reversed")
    )

    st.plotly_chart(fig_epi, use_container_width=True)

# ================================
# GESTIÓN ESTRATEGICA (FASE 3 - B)
# ================================
elif pagina == "Gestión Estratégica":

    st.title("Gestión Estratégica")
    render_filter_chips()

    # ==================================================
    # Helper: init session_state (Metas + Pesos)
    # ==================================================
    def init_okrs_session_state():
        defaults = {
            # Metas (puedes ajustar defaults)
            "okr_meta_nota": 90.0,          # meta nota promedio
            "okr_meta_error": 10.0,         # % máximo error crítico
            "okr_meta_impacto": 0.0,        # impacto máximo permitido (0 = se auto-define)
            "okr_meta_epi": 75.0,           # meta EPI mínimo
            # Pesos (deben sumar 100)
            "okr_peso_nota": 35,
            "okr_peso_error": 25,
            "okr_peso_impacto": 20,
            "okr_peso_epi": 20,
        }
        for k, v in defaults.items():
            if k not in st.session_state:
                st.session_state[k] = v

    init_okrs_session_state()

    # ==================================================
    # Base
    # ==================================================
    df_exec = df_filtrado.copy()

    if df_exec.empty:
        st.info("No hay datos con los filtros actuales para construir el scorecard.")
        st.stop()

    df_exec["fecha"] = pd.to_datetime(df_exec["fecha"], errors="coerce").dt.normalize()
    df_exec["nota_total"] = pd.to_numeric(df_exec["nota_total"], errors="coerce")
    df_exec["error_critico"] = pd.to_numeric(df_exec["error_critico"], errors="coerce").fillna(0)

    # ==================================================
    # CONFIGURACIÓN OKR (Metas + Pesos)
    # ==================================================
    col_title_cfg, col_help_cfg = st.columns([0.94, 0.06])
    with col_title_cfg:
        st.subheader("Configuración de Metas")
    with col_help_cfg:
        st.markdown(
            "<span title='Define metas y ponderaciones del scorecard. Se guardan durante la sesión.' style='cursor: help;'>ⓘ</span>",
            unsafe_allow_html=True
        )

    cA, cB, cC, cD = st.columns(4)
    with cA:
        st.session_state["okr_meta_nota"] = st.number_input(
            "Meta Nota Promedio (≥)",
            min_value=0.0, max_value=100.0, value=float(st.session_state["okr_meta_nota"]),
            step=0.5
        )
    with cB:
        st.session_state["okr_meta_error"] = st.number_input(
            "Meta % Error Crítico (≤)",
            min_value=0.0, max_value=100.0, value=float(st.session_state["okr_meta_error"]),
            step=0.5
        )
    with cC:
        st.session_state["okr_meta_epi"] = st.number_input(
            "Meta EPI (≥)",
            min_value=0.0, max_value=100.0, value=float(st.session_state["okr_meta_epi"]),
            step=0.5
        )
    with cD:
        st.session_state["okr_meta_impacto"] = st.number_input(
            "Meta Impacto Operativo (≤)",
            min_value=0.0, value=float(st.session_state["okr_meta_impacto"]),
            step=10.0,
            help="Si lo dejas en 0, el sistema usará una meta automática basada en percentil del período."
        )

    st.divider()

    col_title_w, col_help_w = st.columns([0.94, 0.06])
    with col_title_w:
        st.subheader("Ponderaciones del Scorecard")
    with col_help_w:
        st.markdown(
            "<span title='Los pesos deben sumar 100. El cumplimiento ponderado define el % final.' style='cursor: help;'>ⓘ</span>",
            unsafe_allow_html=True
        )

    w1, w2, w3, w4 = st.columns(4)
    with w1:
        st.session_state["okr_peso_nota"] = st.number_input("Peso Nota", 0, 100, int(st.session_state["okr_peso_nota"]))
    with w2:
        st.session_state["okr_peso_error"] = st.number_input("Peso Error", 0, 100, int(st.session_state["okr_peso_error"]))
    with w3:
        st.session_state["okr_peso_impacto"] = st.number_input("Peso Impacto", 0, 100, int(st.session_state["okr_peso_impacto"]))
    with w4:
        st.session_state["okr_peso_epi"] = st.number_input("Peso EPI", 0, 100, int(st.session_state["okr_peso_epi"]))

    pesos_total = (
        st.session_state["okr_peso_nota"] +
        st.session_state["okr_peso_error"] +
        st.session_state["okr_peso_impacto"] +
        st.session_state["okr_peso_epi"]
    )

    if pesos_total != 100:
        st.warning(f"Los pesos deben sumar 100 (actual: {pesos_total}). Ajusta para calcular el scorecard correctamente.")

    st.divider()

    # ==================================================
    # 1) MÉTRICAS BASE POR EJECUTIVO
    # ==================================================
    base = (
        df_exec.groupby(["dni_ejecutivo", "nombre_completo"], as_index=False)
        .agg(
            nota_promedio=("nota_total", "mean"),
            evaluaciones=("id_evaluacion_resumen", "nunique"),
            errores=("error_critico", lambda x: (x == 1).sum())
        )
    )
    base["error_pct"] = (base["errores"] / base["evaluaciones"]).fillna(0) * 100

    # ==================================================
    # 2) TENDENCIA (misma lógica de Capa Ejecutiva)
    # ==================================================
    fecha_ref = pd.to_datetime(fecha_fin)

    w0_ini = fecha_ref - pd.Timedelta(days=29)
    w1_ini = fecha_ref - pd.Timedelta(days=59)
    w1_fin = fecha_ref - pd.Timedelta(days=30)

    df_w0 = df_exec[df_exec["fecha"] >= w0_ini]
    df_w1 = df_exec[(df_exec["fecha"] >= w1_ini) & (df_exec["fecha"] <= w1_fin)]

    trend_now = df_w0.groupby("nombre_completo")["nota_total"].mean()
    trend_prev = df_w1.groupby("nombre_completo")["nota_total"].mean()

    base["trend_nota"] = (
        trend_now - trend_prev
    ).reindex(base["nombre_completo"]).fillna(0).values

    # ==================================================
    # 3) RISK (simple, misma lógica que ocupaste)
    # ==================================================
    risk_local = (
        df_exec.groupby(["dni_ejecutivo", "nombre_completo"], as_index=False)
        .agg(
            evaluaciones=("id_evaluacion_resumen", "nunique"),
            errores=("error_critico", lambda x: (x == 1).sum())
        )
    )
    risk_local["risk_score"] = ((risk_local["errores"] / risk_local["evaluaciones"]).fillna(0) * 100)

    base = base.merge(
        risk_local[["dni_ejecutivo", "risk_score"]],
        on="dni_ejecutivo",
        how="left"
    )
    base["risk_score"] = base["risk_score"].fillna(0)
    base["risk_inv"] = 100 - base["risk_score"]

    # ==================================================
    # 4) IMPACTO OPERATIVO (desde fact_categoria_detalle.csv)
    # ==================================================
    df_det = pd.read_csv(EXPORTS_DIR / "fact_categoria_detalle.csv")
    df_det["fecha"] = pd.to_datetime(df_det["fecha"], errors="coerce").dt.normalize()

    df_det_filtrado = df_det[
        (df_det["fecha"] >= pd.to_datetime(fecha_inicio)) &
        (df_det["fecha"] <= pd.to_datetime(fecha_fin)) &
        (df_det["nombre_completo"].isin(ejecutivo_seleccionado)) &
        (df_det["nombre_completo_evaluador"].isin(usuario_seleccionado)) &
        (df_det["nombre_categoria"].isin(categoria_seleccionada))
    ].copy()

    impacto_exec = (
        df_det_filtrado.groupby("nombre_completo")
        .agg(
            score=("puntaje_obtenido", "mean"),
            volumen=("puntaje_obtenido", "count")
        )
    )

    impacto_exec["impacto_real"] = (100 - impacto_exec["score"]) * impacto_exec["volumen"]

    base["impacto_real"] = (
        base["nombre_completo"]
        .map(impacto_exec["impacto_real"])
        .fillna(0)
    )

    def normalize(series):
        if series.max() == 0:
            return series
        return (series / series.max()) * 100

    base["impacto_norm"] = normalize(base["impacto_real"])

    # ==================================================
    # 5) EPI (misma fórmula que estás usando)
    # ==================================================
    base["EPI"] = (
        base["nota_promedio"] * 0.4 +
        base["trend_nota"].clip(lower=0) * 0.2 +
        base["risk_inv"] * 0.2 +
        (100 - base["impacto_norm"]) * 0.2
    ).clip(0, 100)

    # ==================================================
    # 6) METAS (incluye meta impacto automática si meta=0)
    # ==================================================
    meta_nota = float(st.session_state["okr_meta_nota"])
    meta_error = float(st.session_state["okr_meta_error"])
    meta_epi = float(st.session_state["okr_meta_epi"])

    meta_impacto_input = float(st.session_state["okr_meta_impacto"])

    # Meta impacto automática: percentil 60 del impacto_real del período (razonable y estable)
    if meta_impacto_input <= 0:
        meta_impacto = float(base["impacto_real"].quantile(0.60)) if len(base) else 0.0
    else:
        meta_impacto = meta_impacto_input

    peso_nota = int(st.session_state["okr_peso_nota"])
    peso_error = int(st.session_state["okr_peso_error"])
    peso_impacto = int(st.session_state["okr_peso_impacto"])
    peso_epi = int(st.session_state["okr_peso_epi"])

    # ==================================================
    # 7) CUMPLIMIENTO OKR (ponderado)
    # ==================================================
    base["cumple_nota"] = (base["nota_promedio"] >= meta_nota).astype(int)
    base["cumple_error"] = (base["error_pct"] <= meta_error).astype(int)
    base["cumple_impacto"] = (base["impacto_real"] <= meta_impacto).astype(int)
    base["cumple_epi"] = (base["EPI"] >= meta_epi).astype(int)

    if pesos_total == 100:
        base["cumplimiento_pct"] = (
            base["cumple_nota"] * peso_nota +
            base["cumple_error"] * peso_error +
            base["cumple_impacto"] * peso_impacto +
            base["cumple_epi"] * peso_epi
        ).astype(float)
    else:
        # si pesos mal, no calculamos mal: dejamos NaN para evitar confusión
        base["cumplimiento_pct"] = float("nan")

    def semaforo_cumplimiento(x):
        if pd.isna(x):
            return "⚠️ Pesos"
        if x >= 85:
            return "🟢 OK"
        if x >= 70:
            return "🟡 Atención"
        return "🔴 Crítico"

    base["estado"] = base["cumplimiento_pct"].apply(semaforo_cumplimiento)

    # ==================================================
    # 8) KPIs GLOBALES
    # ==================================================
    col_title_kpi, col_help_kpi = st.columns([0.94, 0.06])
    with col_title_kpi:
        st.subheader("Resultado Global")
    with col_help_kpi:
        st.markdown(
            "<span title='Cumplimiento global y distribución por estado según metas + pesos.' style='cursor: help;'>ⓘ</span>",
            unsafe_allow_html=True
        )

    c1, c2, c3, c4 = st.columns(4)

    cumplimiento_global = base["cumplimiento_pct"].mean() if base["cumplimiento_pct"].notna().any() else 0
    ok_cnt = (base["estado"] == "🟢 OK").sum()
    at_cnt = (base["estado"] == "🟡 Atención").sum()
    cr_cnt = (base["estado"] == "🔴 Crítico").sum()

    c1.metric("Cumplimiento Global (%)", f"{cumplimiento_global:.1f}" if pesos_total == 100 else "-")
    c2.metric("Ejecutivos OK", f"{ok_cnt}")
    c3.metric("Ejecutivos Atención", f"{at_cnt}")
    c4.metric("Ejecutivos Crítico", f"{cr_cnt}")

    st.divider()

    # ==================================================
    # 9) SCORECARD GLOBAL + DETALLE INDIVIDUAL
    # ==================================================
    tab1, tab2 = st.tabs(["Scorecard Global", "Detalle Ejecutivo"])

    with tab1:
        col_title_sc, col_help_sc = st.columns([0.94, 0.06])
        with col_title_sc:
            st.subheader("Scorecard Ejecutivo")
        with col_help_sc:
            st.markdown(
                "<span title='Ranking por cumplimiento ponderado. Incluye brechas contra metas.' style='cursor: help;'>ⓘ</span>",
                unsafe_allow_html=True
            )

        sc = base.copy()

        # Brechas (positivo = falta para cumplir)
        sc["brecha_nota"] = (meta_nota - sc["nota_promedio"]).clip(lower=0)
        sc["brecha_error"] = (sc["error_pct"] - meta_error).clip(lower=0)
        sc["brecha_impacto"] = (sc["impacto_real"] - meta_impacto).clip(lower=0)
        sc["brecha_epi"] = (meta_epi - sc["EPI"]).clip(lower=0)

        sc = sc[[
            "nombre_completo",
            "cumplimiento_pct",
            "estado",
            "nota_promedio",
            "error_pct",
            "impacto_real",
            "EPI",
            "brecha_nota",
            "brecha_error",
            "brecha_impacto",
            "brecha_epi"
        ]].rename(columns={
            "nombre_completo": "Ejecutivo",
            "cumplimiento_pct": "Cumplimiento (%)",
            "estado": "Estado",
            "nota_promedio": "Nota Promedio",
            "error_pct": "Error Crítico (%)",
            "impacto_real": "Impacto Operativo",
            "EPI": "EPI",
            "brecha_nota": "Brecha Nota",
            "brecha_error": "Brecha Error",
            "brecha_impacto": "Brecha Impacto",
            "brecha_epi": "Brecha EPI"
        })

        sc = sc.sort_values("Cumplimiento (%)", ascending=False)

        def color_estado(val):
            if "🟢" in val:
                return "color: #16A34A; font-weight: 700;"
            if "🟡" in val:
                return "color: #F59E0B; font-weight: 700;"
            if "🔴" in val:
                return "color: #DC2626; font-weight: 700;"
            return "color: #6B7280; font-weight: 700;"

        styled_sc = (
            sc.style
            .format({
                "Cumplimiento (%)": "{:.0f}",
                "Nota Promedio": "{:.1f}",
                "Error Crítico (%)": "{:.1f}",
                "Impacto Operativo": "{:.2f}",
                "EPI": "{:.1f}",
                "Brecha Nota": "{:.1f}",
                "Brecha Error": "{:.1f}",
                "Brecha Impacto": "{:.2f}",
                "Brecha EPI": "{:.1f}",
            })
            .applymap(color_estado, subset=["Estado"])
        )

        st.dataframe(styled_sc, use_container_width=True, height=520)

        st.caption(
            f"Metas activas — Nota ≥ {meta_nota:.1f} | Error ≤ {meta_error:.1f}% | "
            f"Impacto ≤ {meta_impacto:.2f} | EPI ≥ {meta_epi:.1f}"
        )

    with tab2:
        col_title_det, col_help_det = st.columns([0.94, 0.06])
        with col_title_det:
            st.subheader("Detalle por Ejecutivo")
        with col_help_det:
            st.markdown(
                "<span title='Muestra cumplimiento vs meta y brechas para un ejecutivo específico.' style='cursor: help;'>ⓘ</span>",
                unsafe_allow_html=True
            )

        opciones_exec = base["nombre_completo"].dropna().unique().tolist()
        opciones_exec = sorted(opciones_exec)

        sel = st.selectbox("Selecciona ejecutivo", opciones_exec, index=0 if opciones_exec else None)

        row = base[base["nombre_completo"] == sel].head(1)
        if row.empty:
            st.info("No hay datos para el ejecutivo seleccionado con los filtros actuales.")
        else:
            r = row.iloc[0]

            # Bloque resumen
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Cumplimiento (%)", f"{r['cumplimiento_pct']:.0f}" if pesos_total == 100 else "-")
            c2.metric("Estado", r["estado"])
            c3.metric("EPI", f"{r['EPI']:.1f}")
            c4.metric("Impacto", f"{r['impacto_real']:.2f}")

            st.divider()

            # Tabla meta vs real
            df_det_ok = pd.DataFrame([
                {"Dimensión": "Nota Promedio", "Valor": float(r["nota_promedio"]), "Meta": meta_nota, "Cumple": "✅" if r["nota_promedio"] >= meta_nota else "❌"},
                {"Dimensión": "Error Crítico (%)", "Valor": float(r["error_pct"]), "Meta": meta_error, "Cumple": "✅" if r["error_pct"] <= meta_error else "❌"},
                {"Dimensión": "Impacto Operativo", "Valor": float(r["impacto_real"]), "Meta": meta_impacto, "Cumple": "✅" if r["impacto_real"] <= meta_impacto else "❌"},
                {"Dimensión": "EPI", "Valor": float(r["EPI"]), "Meta": meta_epi, "Cumple": "✅" if r["EPI"] >= meta_epi else "❌"},
            ])

            st.dataframe(
                df_det_ok.style.format({"Valor": "{:.2f}", "Meta": "{:.2f}"}),
                use_container_width=True,
                height=220
            )

            st.caption(
                "El cumplimiento ponderado se calcula como suma de pesos de dimensiones cumplidas (solo si los pesos suman 100)."
            )# ==================================================
# SCORECARD EJECUTIVO
# ==================================================
elif pagina == "Scorecard Ejecutivo":

    st.title("Scorecard Ejecutivo")
    render_filter_chips()

    # ==================================================
    # META CONFIGURABLE
    # ==================================================
    col_meta, col_help = st.columns([0.94, 0.06])

    with col_meta:
        st.subheader("Meta Estratégica de Desempeño")

    with col_help:
        st.markdown(
            "<span title='Define el EPI mínimo esperado para evaluar cumplimiento ejecutivo.' style='cursor: help;'>ⓘ</span>",
            unsafe_allow_html=True
        )

    meta_epi = st.slider(
        "Meta EPI esperada",
        min_value=60,
        max_value=90,
        value=75
    )

    st.divider()

    # ==================================================
    # BASE EJECUTIVA
    # ==================================================
    df_exec = df_filtrado.copy()

    df_exec["nota_total"] = pd.to_numeric(df_exec["nota_total"], errors="coerce")
    df_exec["error_critico"] = pd.to_numeric(df_exec["error_critico"], errors="coerce").fillna(0)

    base = (
        df_exec.groupby("nombre_completo", as_index=False)
        .agg(
            nota_promedio=("nota_total", "mean"),
            evaluaciones=("id_evaluacion_resumen", "nunique"),
            errores=("error_critico", lambda x: (x == 1).sum())
        )
    )

    base["error_pct"] = (base["errores"] / base["evaluaciones"]).fillna(0) * 100

    # ==================================================
    # TENDENCIA
    # ==================================================
    fecha_ref = pd.to_datetime(fecha_fin)

    w0_ini = fecha_ref - pd.Timedelta(days=29)
    w1_ini = fecha_ref - pd.Timedelta(days=59)
    w1_fin = fecha_ref - pd.Timedelta(days=30)

    df_w0 = df_exec[df_exec["fecha"] >= w0_ini]
    df_w1 = df_exec[(df_exec["fecha"] >= w1_ini) & (df_exec["fecha"] <= w1_fin)]

    trend_now = df_w0.groupby("nombre_completo")["nota_total"].mean()
    trend_prev = df_w1.groupby("nombre_completo")["nota_total"].mean()

    base["tendencia"] = (
        trend_now - trend_prev
    ).reindex(base["nombre_completo"]).fillna(0).values

    # ==================================================
    # IMPACTO OPERATIVO
    # ==================================================
    df_det = pd.read_csv(EXPORTS_DIR / "fact_categoria_detalle.csv")
    df_det["fecha"] = pd.to_datetime(df_det["fecha"], errors="coerce")

    df_det_filtrado = df_det[
        (df_det["fecha"] >= pd.to_datetime(fecha_inicio)) &
        (df_det["fecha"] <= pd.to_datetime(fecha_fin))
    ]

    impacto_exec = (
        df_det_filtrado.groupby("nombre_completo")
        .agg(
            score=("puntaje_obtenido", "mean"),
            volumen=("puntaje_obtenido", "count")
        )
    )

    impacto_exec["impacto_real"] = (100 - impacto_exec["score"]) * impacto_exec["volumen"]

    base["impacto_real"] = (
        base["nombre_completo"]
        .map(impacto_exec["impacto_real"])
        .fillna(0)
    )

    if base["impacto_real"].max() > 0:
        base["impacto_norm"] = (base["impacto_real"] / base["impacto_real"].max()) * 100
    else:
        base["impacto_norm"] = 0

    # ==================================================
    # CONSISTENCIA
    # ==================================================
    df_exec["mes"] = df_exec["fecha"].dt.to_period("M").dt.to_timestamp()

    consistencia = (
        df_exec.groupby(["nombre_completo", "mes"])["nota_total"]
        .mean()
        .groupby("nombre_completo")
        .std()
    )

    base["consistencia"] = (
        base["nombre_completo"]
        .map(consistencia)
        .fillna(0)
    )

    if base["consistencia"].max() > 0:
        base["consistencia_score"] = 100 - (
            (base["consistencia"] / base["consistencia"].max()) * 100
        )
    else:
        base["consistencia_score"] = 100

    # ==================================================
    # EPI FINAL
    # ==================================================
    base["risk_inv"] = 100 - base["error_pct"]

    base["EPI"] = (
        base["nota_promedio"] * 0.30 +
        base["risk_inv"] * 0.20 +
        base["tendencia"].clip(lower=0) * 0.15 +
        (100 - base["impacto_norm"]) * 0.20 +
        base["consistencia_score"] * 0.15
    ).clip(0, 100)

    # ==================================================
    # CUMPLIMIENTO META
    # ==================================================
    base["cumplimiento_pct"] = (base["EPI"] / meta_epi) * 100
    base["brecha_meta"] = base["EPI"] - meta_epi

    def semaforo_cumplimiento(x):
        if x >= 100:
            return "🟢 Cumple"
        elif x >= 90:
            return "🟡 En Riesgo"
        else:
            return "🔴 Bajo Meta"

    base["estado_meta"] = base["cumplimiento_pct"].apply(semaforo_cumplimiento)

    # ==================================================
    # VISUAL
    # ==================================================
    col_title2, col_help2 = st.columns([0.94, 0.06])

    with col_title2:
        st.subheader("Scorecard Ejecutivo Consolidado")

    with col_help2:
        st.markdown(
            "<span title='Evaluación integral por ejecutivo considerando calidad, riesgo, impacto, tendencia y consistencia.' style='cursor: help;'>ⓘ</span>",
            unsafe_allow_html=True
        )

    base = base.sort_values("EPI", ascending=False)

    fig_epi = px.bar(
        base,
        x="EPI",
        y="nombre_completo",
        orientation="h",
        text="estado_meta"
    )

    fig_epi.update_traces(marker_color="#19488D")
    fig_epi.update_layout(
        height=420,
        xaxis_title="Índice de Desempeño Ejecutivo (0–100)",
        yaxis_title="Ejecutivo",
        yaxis=dict(autorange="reversed")
    )

    st.plotly_chart(fig_epi, use_container_width=True)

    st.divider()

    tabla = base[[
        "nombre_completo",
        "EPI",
        "cumplimiento_pct",
        "brecha_meta",
        "estado_meta"
    ]].rename(columns={
        "nombre_completo": "Ejecutivo",
        "EPI": "EPI",
        "cumplimiento_pct": "Cumplimiento (%)",
        "brecha_meta": "Brecha vs Meta",
        "estado_meta": "Estado"
    })

    styled = tabla.style.format({
        "EPI": "{:.1f}",
        "Cumplimiento (%)": "{:.1f}",
        "Brecha vs Meta": "{:.1f}"
    })

    st.dataframe(styled, use_container_width=True, height=420)


# ==================================================
# FORECAST ESTRATÉGICO
# ==================================================
elif pagina == "Forecast Estratégico":


    st.title("Forecast Estratégico")
    render_filter_chips()

    df_exec = df_filtrado.copy()

    if df_exec.empty:
        st.info("No hay datos con los filtros actuales.")
    else:

        df_exec["fecha"] = pd.to_datetime(df_exec["fecha"], errors="coerce").dt.normalize()
        df_exec["nota_total"] = pd.to_numeric(df_exec["nota_total"], errors="coerce")
        df_exec["error_critico"] = pd.to_numeric(df_exec["error_critico"], errors="coerce").fillna(0)

        fecha_ref = pd.to_datetime(fecha_fin)

        # =============================
        # VENTANAS 30 VS 30
        # =============================
        w0_ini = fecha_ref - pd.Timedelta(days=29)
        w1_ini = fecha_ref - pd.Timedelta(days=59)
        w1_fin = fecha_ref - pd.Timedelta(days=30)

        df_w0 = df_exec[df_exec["fecha"] >= w0_ini]
        df_w1 = df_exec[(df_exec["fecha"] >= w1_ini) & (df_exec["fecha"] <= w1_fin)]

        # =============================
        # RIESGO GLOBAL
        # =============================
        error_actual = (df_w0["error_critico"] == 1).mean() * 100
        error_prev = (df_w1["error_critico"] == 1).mean() * 100

        tendencia_riesgo = error_actual - error_prev

        riesgo_30 = error_actual + tendencia_riesgo
        riesgo_60 = error_actual + (tendencia_riesgo * 2)
        riesgo_90 = error_actual + (tendencia_riesgo * 3)

        riesgo_30 = min(max(riesgo_30, 0), 100)
        riesgo_60 = min(max(riesgo_60, 0), 100)
        riesgo_90 = min(max(riesgo_90, 0), 100)

        # =============================
        # EPI GLOBAL
        # =============================
        nota_actual = df_w0["nota_total"].mean()
        nota_prev = df_w1["nota_total"].mean()

        tendencia_nota = nota_actual - nota_prev

        epi_actual = nota_actual
        epi_30 = nota_actual + tendencia_nota
        epi_60 = nota_actual + (tendencia_nota * 2)
        epi_90 = nota_actual + (tendencia_nota * 3)

        epi_30 = min(max(epi_30, 0), 100)
        epi_60 = min(max(epi_60, 0), 100)
        epi_90 = min(max(epi_90, 0), 100)

        # ==================================================
        # BLOQUE 1 – RESUMEN GLOBAL
        # ==================================================
        col_title, col_help = st.columns([0.94, 0.06])

        with col_title:
            st.subheader("Proyección Global")

        with col_help:
            st.markdown(
                "<span title='Proyección lineal a 30, 60 y 90 días basada en tendencia reciente.' style='cursor: help;'>ⓘ</span>",
                unsafe_allow_html=True
            )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Riesgo Actual (%)", f"{error_actual:.1f}")
        col2.metric("Riesgo 90d (%)", f"{riesgo_90:.1f}")
        col3.metric("EPI Actual", f"{epi_actual:.1f}")
        col4.metric("EPI 90d", f"{epi_90:.1f}")

        st.divider()

        # ==================================================
        # GRÁFICOS PROYECCIÓN
        # ==================================================
        df_forecast_riesgo = pd.DataFrame({
            "Horizonte": ["Actual", "30 días", "60 días", "90 días"],
            "Riesgo": [error_actual, riesgo_30, riesgo_60, riesgo_90]
        })

        df_forecast_epi = pd.DataFrame({
            "Horizonte": ["Actual", "30 días", "60 días", "90 días"],
            "EPI": [epi_actual, epi_30, epi_60, epi_90]
        })

        col_g1, col_g2 = st.columns(2)

        with col_g1:
            fig_r = px.line(
                df_forecast_riesgo,
                x="Horizonte",
                y="Riesgo",
                markers=True
            )
            fig_r.update_layout(height=350, yaxis_title="Índice de Riesgo (0–100)")
            st.plotly_chart(fig_r, use_container_width=True)

        with col_g2:
            fig_e = px.line(
                df_forecast_epi,
                x="Horizonte",
                y="EPI",
                markers=True
            )
            fig_e.update_layout(height=350, yaxis_title="Índice EPI (0–100)")
            st.plotly_chart(fig_e, use_container_width=True)

        st.divider()

        # ==================================================
        # FORECAST POR EJECUTIVO
        # ==================================================
        df_exec_group = (
            df_exec.groupby("nombre_completo")
            .agg(
                nota_actual=("nota_total", "mean"),
                error_actual=("error_critico", lambda x: (x == 1).mean() * 100)
            )
            .reset_index()
        )

        df_exec_group["riesgo_90d"] = df_exec_group["error_actual"] + (tendencia_riesgo * 3)
        df_exec_group["epi_90d"] = df_exec_group["nota_actual"] + (tendencia_nota * 3)

        df_exec_group["riesgo_90d"] = df_exec_group["riesgo_90d"].clip(0, 100)
        df_exec_group["epi_90d"] = df_exec_group["epi_90d"].clip(0, 100)

        df_exec_group = df_exec_group.sort_values("riesgo_90d", ascending=False)

        col_title2, col_help2 = st.columns([0.94, 0.06])

        with col_title2:
            st.subheader("Proyección por Ejecutivo")

        with col_help2:
            st.markdown(
                "<span title='Estimación individual considerando tendencia global actual.' style='cursor: help;'>ⓘ</span>",
                unsafe_allow_html=True
            )

        st.dataframe(
            df_exec_group.rename(columns={
                "nombre_completo": "Ejecutivo",
                "nota_actual": "EPI Actual",
                "error_actual": "Riesgo Actual (%)",
                "riesgo_90d": "Riesgo 90d (%)",
                "epi_90d": "EPI 90d"
            }).round(1),
            use_container_width=True,
            height=400
        )

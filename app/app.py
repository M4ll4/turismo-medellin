"""
Dashboard minimalista en Streamlit: Viviendas turísticas en Medellín.
Lee únicamente `app/resumen.csv` (totales agregados por ciudad y categoría)
y reutiliza el estilo visual centralizado en `src/estilo.py`.
"""

import sys
from pathlib import Path
import pandas as pd
import streamlit as st

# Aseguramos acceso al módulo src/ desde app/
RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.estilo import (
    ACENTO_OSCURO,
    FONDO,
    FUENTE_TEXTO,
    NEUTRO_CLARO,
    TEXTO,
    TEXTO_FUENTE,
    crear_barras_agrupadas,
    fmt_pct,
    ordenar_ciudades,
)


st.set_page_config(
    page_title="Viviendas turísticas en Medellín",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Estilo minimalista sin barra lateral y tipografía limpia
st.markdown(
    f"""
    <style>
        [data-testid="stSidebar"],
        [data-testid="collapsedControl"] {{
            display: none;
        }}
        .stApp {{
            background-color: {FONDO};
            color: {TEXTO};
        }}
        .block-container {{
            padding-top: 2.2rem;
            padding-bottom: 2.5rem;
            max-width: 880px;
        }}
        h1 {{
            color: {TEXTO};
            font-size: 2rem;
            font-weight: 700;
            margin-bottom: 0.25rem;
        }}
        .subtitulo-contexto {{
            color: {TEXTO_FUENTE};
            font-size: 1rem;
            margin-bottom: 1.6rem;
        }}
        .kpi-card {{
            background-color: #EFE9DC;
            border: 1px solid {NEUTRO_CLARO};
            border-radius: 10px;
            padding: 1rem 1.15rem;
        }}
        .kpi-label {{
            color: {TEXTO_FUENTE};
            font-size: 0.85rem;
            margin-bottom: 0.25rem;
        }}
        .kpi-value {{
            color: {ACENTO_OSCURO};
            font-size: 1.85rem;
            font-weight: 700;
            line-height: 1.15;
        }}
        .kpi-sub {{
            color: {TEXTO_FUENTE};
            font-size: 0.78rem;
            margin-top: 0.25rem;
        }}
        .nota-metodologica {{
            border-top: 1px solid {NEUTRO_CLARO};
            margin-top: 1.5rem;
            padding-top: 1rem;
            color: {TEXTO_FUENTE};
            font-size: 0.88rem;
            line-height: 1.55;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)


def fmt_entero(valor: int) -> str:
    """Formatea un entero con punto como separador de miles (ej. 9.796)."""
    return f"{int(valor):,}".replace(",", ".")


@st.cache_data
def cargar_metricas() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Lee app/resumen.csv y calcula los porcentajes de viviendas turísticas por ciudad."""
    ruta = Path(__file__).resolve().parent / "resumen.csv"
    df = pd.read_csv(ruta, encoding="utf-8")

    viv = df[df["categoria"] == "VIVIENDAS TURÍSTICAS"].set_index("ciudad")
    tot = df.groupby("ciudad", as_index=True).sum(numeric_only=True)

    metricas = pd.DataFrame(
        {
            "ciudad": tot.index,
            "total_alojamientos": tot["registros"].values,
            "viv_registros": viv.loc[tot.index, "registros"].values,
            "est_registros": (tot["registros"] - viv.loc[tot.index, "registros"]).values,
            "viv_sin_capacidad": viv.loc[tot.index, "registros_sin_capacidad"].values,
            "tot_sin_capacidad": tot["registros_sin_capacidad"].values,
            "tot_inconsistentes": tot["registros_inconsistentes"].values,
            "pct_viv_registros": 100.0 * viv.loc[tot.index, "registros"].values / tot["registros"].values,
            "pct_viv_camas": 100.0 * viv.loc[tot.index, "camas_todos"].values / tot["camas_todos"].values,
            "pct_viv_hab_con": 100.0 * viv.loc[tot.index, "habitaciones_todos"].values / tot["habitaciones_todos"].values,
            "pct_viv_hab_sin": (
                100.0
                * viv.loc[tot.index, "habitaciones_sin_inconsistentes"].values
                / tot["habitaciones_sin_inconsistentes"].values
            ),
            "pct_cobertura_viv": (
                100.0
                * viv.loc[tot.index, "registros_con_capacidad"].values
                / viv.loc[tot.index, "registros"].values
            ),
        }
    )
    return df, ordenar_ciudades(metricas)


df_resumen, df_metricas = cargar_metricas()
med = df_metricas[df_metricas["ciudad"] == "Medellín"].iloc[0]

# 1. Título y una línea de contexto
st.title("Viviendas turísticas en Medellín")
st.markdown(
    '<p class="subtitulo-contexto">'
    "Peso de las viviendas turísticas en el alojamiento registrado de Medellín frente a Bogotá, Cartagena y Santa Marta."
    "</p>",
    unsafe_allow_html=True,
)

# 2. Tres tarjetas de Medellín
col1, col2, col3 = st.columns(3, gap="medium")
with col1:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Alojamientos en Medellín</div>
            <div class="kpi-value">{fmt_entero(med["total_alojamientos"])}</div>
            <div class="kpi-sub">{fmt_entero(med["viv_registros"])} viviendas · {fmt_entero(med["est_registros"])} establecimientos</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col2:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Viviendas en registros</div>
            <div class="kpi-value">{fmt_pct(med["pct_viv_registros"])}</div>
            <div class="kpi-sub">Sobre el total de alojamientos</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col3:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Viviendas en camas</div>
            <div class="kpi-value">{fmt_pct(med["pct_viv_camas"])}</div>
            <div class="kpi-sub">Sobre el total de camas reportadas</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<div style='height: 1.4rem;'></div>", unsafe_allow_html=True)

# 3. Las 2 gráficas actuales reutilizando src/estilo.py
fig1 = crear_barras_agrupadas(
    df=df_metricas,
    col_s1="pct_viv_registros",
    col_s2="pct_viv_camas",
    nombre_s1="% en registros",
    nombre_s2="% en camas",
    titulo="Medellín: viviendas turísticas, 91 % de registros y 52 % de camas",
    y_max=108,
    resaltar="Medellín",
)
st.plotly_chart(fig1, use_container_width=True, config={"displayModeBar": False})

fig2 = crear_barras_agrupadas(
    df=df_metricas,
    col_s1="pct_viv_hab_con",
    col_s2="pct_viv_hab_sin",
    nombre_s1="Todos los registros",
    nombre_s2="Sin inconsistentes",
    titulo="Habitaciones en Bogotá: de 63 % a 37 % al depurar",
    y_max=76,
    resaltar=None,
)
st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})

# 4. Nota sobre datos faltantes, inconsistentes (habitaciones > camas) y fuente
total_sin_cap = int(df_metricas["tot_sin_capacidad"].sum())
total_incons = int(df_metricas["tot_inconsistentes"].sum())
cobertura_txt = " · ".join(
    f"<b>{fila['ciudad']}</b>: {fmt_pct(fila['pct_cobertura_viv'])} ({fmt_entero(fila['viv_sin_capacidad'])} sin dato)"
    for _, fila in df_metricas.iterrows()
)

st.markdown(
    f"""
    <div class="nota-metodologica">
        <b>Nota sobre calidad de datos:</b> En las 4 ciudades se detectaron
        <b>{fmt_entero(total_sin_cap)}</b> registros de alojamiento sin capacidad reportada (nulos en habitaciones y camas) y
        <b>{fmt_entero(total_incons)}</b> registros inconsistentes donde las habitaciones superan a las camas
        (<code>habitaciones &gt; camas</code>).<br>
        <b>Cobertura de capacidad en viviendas turísticas:</b> {cobertura_txt}.<br>
        <b>{FUENTE_TEXTO}</b>
    </div>
    """,
    unsafe_allow_html=True,
)

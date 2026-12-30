"""
Dashboard tipo Power BI en Streamlit: Oferta de viviendas turísticas en Colombia.
Lee únicamente tablas agregadas generadas por `src/resumen.py`:
- `app/resumen.csv`
- `app/resumen_subcategorias.csv`

Reutiliza colores y gráficas centralizadas en `src/estilo.py`.
"""

import sys
from pathlib import Path
import pandas as pd
import streamlit as st

# Acceso al módulo src/ desde app/
RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.estilo import (
    ACENTO_CLARO,
    ACENTO_OSCURO,
    BARRA_VERDE,
    BORDE_TARJETA,
    FONDO,
    FONDO_TARJETA,
    FUENTE_TEXTO,
    ORDEN_CIUDADES,
    TEXTO,
    TEXTO_FUENTE,
    crear_barras_agrupadas,
    crear_barras_camas_promedio,
    crear_barras_subcategorias,
    crear_dona_camas,
    fmt_cobertura,
    fmt_entero,
    fmt_num,
    fmt_pct,
    ordenar_ciudades,
)


st.set_page_config(
    page_title="Viviendas turísticas · RNT Colombia",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="expanded",
)


# Estilo visual tipo Power BI minimalista (fondo hueso, barra lateral verde oscuro, tarjetas con sombra suave)
st.markdown(
    f"""
    <style>
        .stApp {{
            background-color: {FONDO};
            color: {TEXTO};
        }}
        .block-container {{
            padding-top: 1.5rem;
            padding-bottom: 2.2rem;
            padding-left: 2rem;
            padding-right: 2rem;
            max-width: 1380px;
        }}
        /* Barra lateral verde oscuro */
        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, {BARRA_VERDE} 0%, #0A4630 100%);
            border-right: 1px solid rgba(255, 255, 255, 0.08);
        }}
        [data-testid="stSidebar"] * {{
            color: {FONDO};
        }}
        [data-testid="stSidebar"] .stRadio > label {{
            font-size: 0.78rem;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            color: {ACENTO_CLARO};
            font-weight: 600;
            margin-bottom: 0.35rem;
        }}
        [data-testid="stSidebar"] div[role="radiogroup"] {{
            gap: 0.35rem;
        }}
        [data-testid="stSidebar"] div[role="radiogroup"] label {{
            background-color: rgba(255, 255, 255, 0.06);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 10px;
            padding: 0.55rem 0.85rem;
            transition: background-color 0.15s ease;
        }}
        [data-testid="stSidebar"] div[role="radiogroup"] label:hover {{
            background-color: rgba(143, 208, 174, 0.18);
        }}
        [data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {{
            background-color: rgba(143, 208, 174, 0.25);
            border-left: 4px solid {ACENTO_CLARO};
            font-weight: 700;
        }}
        [data-testid="stSidebar"] .stSelectbox > label {{
            font-size: 0.78rem;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            color: {ACENTO_CLARO};
            font-weight: 600;
        }}
        [data-testid="stSidebar"] [data-baseweb="select"] > div {{
            background-color: rgba(255, 255, 255, 0.12);
            border: 1px solid rgba(143, 208, 174, 0.45);
            border-radius: 10px;
            color: {FONDO};
        }}
        [data-testid="stSidebar"] [data-baseweb="select"] svg {{
            fill: {FONDO};
        }}
        /* Marca en la barra lateral */
        .marca-box {{
            padding: 0.35rem 0 1rem 0;
            border-bottom: 1px solid rgba(255, 255, 255, 0.14);
            margin-bottom: 1.2rem;
        }}
        .marca-badge {{
            display: inline-block;
            background-color: {ACENTO_CLARO};
            color: {BARRA_VERDE} !important;
            font-weight: 800;
            font-size: 0.72rem;
            letter-spacing: 0.07em;
            padding: 0.18rem 0.55rem;
            border-radius: 999px;
            margin-bottom: 0.5rem;
        }}
        .marca-titulo {{
            font-size: 1.25rem;
            font-weight: 700;
            line-height: 1.2;
            color: {FONDO};
            margin: 0;
        }}
        .marca-sub {{
            font-size: 0.82rem;
            color: rgba(246, 241, 231, 0.78);
            margin-top: 0.25rem;
        }}
        .sidebar-footer {{
            margin-top: 2rem;
            padding-top: 0.9rem;
            border-top: 1px solid rgba(255, 255, 255, 0.14);
            font-size: 0.76rem;
            color: rgba(246, 241, 231, 0.75);
            line-height: 1.45;
        }}
        /* Encabezado principal */
        .header-row {{
            display: flex;
            justify-content: space-between;
            align-items: flex-end;
            gap: 1rem;
            margin-bottom: 1.15rem;
            flex-wrap: wrap;
        }}
        .page-title {{
            color: {TEXTO};
            font-size: 1.95rem;
            font-weight: 700;
            line-height: 1.15;
            margin: 0;
        }}
        .page-sub {{
            color: {TEXTO_FUENTE};
            font-size: 0.95rem;
            margin-top: 0.28rem;
            margin-bottom: 0;
        }}
        .city-pill {{
            background-color: rgba(18, 122, 85, 0.11);
            color: {ACENTO_OSCURO};
            border: 1px solid rgba(18, 122, 85, 0.28);
            border-radius: 999px;
            padding: 0.32rem 0.85rem;
            font-size: 0.82rem;
            font-weight: 600;
            white-space: nowrap;
        }}
        /* Tarjetas KPI */
        .kpi-card {{
            background-color: {FONDO_TARJETA};
            border: 1px solid {BORDE_TARJETA};
            border-top: 3px solid {ACENTO_OSCURO};
            border-radius: 14px;
            padding: 1rem 1.15rem 0.95rem 1.15rem;
            box-shadow: 0 3px 12px rgba(43, 43, 40, 0.05);
            height: 100%;
        }}
        .kpi-label {{
            color: {TEXTO_FUENTE};
            font-size: 0.82rem;
            font-weight: 600;
            margin-bottom: 0.3rem;
        }}
        .kpi-value {{
            color: {TEXTO};
            font-size: 1.85rem;
            font-weight: 700;
            line-height: 1.15;
        }}
        .kpi-delta {{
            color: {ACENTO_OSCURO};
            font-size: 0.8rem;
            font-weight: 600;
            margin-top: 0.38rem;
        }}
        .kpi-delta.neutro {{
            color: {TEXTO_FUENTE};
            font-weight: 500;
        }}
        /* Contenedores con borde de Streamlit convertidos en tarjetas Power BI */
        [data-testid="stVerticalBlockBorderWrapper"] {{
            background-color: {FONDO_TARJETA};
            border: 1px solid {BORDE_TARJETA} !important;
            border-radius: 14px !important;
            box-shadow: 0 3px 12px rgba(43, 43, 40, 0.05);
            padding: 0.65rem 0.85rem 0.5rem 0.85rem;
        }}
        .nota-pie {{
            color: {TEXTO_FUENTE};
            font-size: 0.84rem;
            line-height: 1.5;
            margin-top: 0.6rem;
        }}
        /* Ocultar el encabezado superior por defecto de Streamlit sin romper el botón de sidebar */
        header[data-testid="stHeader"] {{
            background-color: {FONDO};
        }}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def cargar_datos() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Lee únicamente los CSV agregados en app/ y calcula los indicadores por ciudad."""
    carpeta = Path(__file__).resolve().parent
    df_res = pd.read_csv(carpeta / "resumen.csv", encoding="utf-8")
    df_sub = pd.read_csv(carpeta / "resumen_subcategorias.csv", encoding="utf-8")

    viv = df_res[df_res["categoria"] == "VIVIENDAS TURÍSTICAS"].set_index("ciudad")
    est = df_res[df_res["categoria"] == "ESTABLECIMIENTOS DE ALOJAMIENTO TURÍSTICO"].set_index("ciudad")
    tot = df_res.groupby("ciudad", as_index=True).sum(numeric_only=True)

    metricas = pd.DataFrame(
        {
            "ciudad": tot.index,
            "total_alojamientos": tot["registros"].values,
            "total_con_capacidad": tot["registros_con_capacidad"].values,
            "total_sin_capacidad": tot["registros_sin_capacidad"].values,
            "total_inconsistentes": tot["registros_inconsistentes"].values,
            "viv_registros": viv.loc[tot.index, "registros"].values,
            "est_registros": est.loc[tot.index, "registros"].values,
            "viv_con_capacidad": viv.loc[tot.index, "registros_con_capacidad"].values,
            "est_con_capacidad": est.loc[tot.index, "registros_con_capacidad"].values,
            "viv_sin_capacidad": viv.loc[tot.index, "registros_sin_capacidad"].values,
            "est_sin_capacidad": est.loc[tot.index, "registros_sin_capacidad"].values,
            "viv_inconsistentes": viv.loc[tot.index, "registros_inconsistentes"].values,
            "est_inconsistentes": est.loc[tot.index, "registros_inconsistentes"].values,
            "viv_camas": viv.loc[tot.index, "camas_todos"].values,
            "est_camas": est.loc[tot.index, "camas_todos"].values,
            "tot_camas": tot["camas_todos"].values,
            "pct_viv_registros": 100.0 * viv.loc[tot.index, "registros"].values / tot["registros"].values,
            "pct_viv_camas": 100.0 * viv.loc[tot.index, "camas_todos"].values / tot["camas_todos"].values,
            "pct_viv_hab_con": 100.0 * viv.loc[tot.index, "habitaciones_todos"].values / tot["habitaciones_todos"].values,
            "pct_viv_hab_sin": (
                100.0
                * viv.loc[tot.index, "habitaciones_sin_inconsistentes"].values
                / tot["habitaciones_sin_inconsistentes"].values
            ),
            "prom_camas_total": tot["camas_todos"].values / tot["registros_con_capacidad"].values,
            "prom_camas_viv": viv.loc[tot.index, "camas_todos"].values / viv.loc[tot.index, "registros_con_capacidad"].values,
            "prom_camas_est": est.loc[tot.index, "camas_todos"].values / est.loc[tot.index, "registros_con_capacidad"].values,
            "pct_cobertura_viv": 100.0 * viv.loc[tot.index, "registros_con_capacidad"].values / viv.loc[tot.index, "registros"].values,
            "pct_cobertura_est": 100.0 * est.loc[tot.index, "registros_con_capacidad"].values / est.loc[tot.index, "registros"].values,
        }
    )
    return df_res, df_sub, ordenar_ciudades(metricas)


def fmt_delta(valor: float, unidad: str, decimales: int = 1) -> str:
    """Formatea una diferencia con signo (+ / -) y coma decimal."""
    signo = "+" if valor > 0 else ("-" if valor < 0 else "")
    if decimales == 0:
        cuerpo = fmt_entero(abs(valor))
    else:
        cuerpo = fmt_num(abs(valor), decimales)
    return f"{signo}{cuerpo}{unidad}"


def render_kpi(label: str, valor: str, detalle: str, neutro: bool = False) -> None:
    """Renderiza una tarjeta KPI estilizada."""
    clase_delta = "kpi-delta neutro" if neutro else "kpi-delta"
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{valor}</div>
            <div class="{clase_delta}">{detalle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def titulo_principal_ciudad(fila: pd.Series) -> str:
    """Construye el título dinámico de la gráfica principal según la ciudad elegida."""
    pct_reg_ent = int(round(float(fila["pct_viv_registros"])))
    pct_cam_ent = int(round(float(fila["pct_viv_camas"])))
    return f"{fila['ciudad']}: viviendas turísticas, {pct_reg_ent} % de registros y {pct_cam_ent} % de camas"


df_resumen, df_sub, df_metricas = cargar_datos()

# --- BARRA LATERAL VERDE OSCURO ---
with st.sidebar:
    st.markdown(
        """
        <div class="marca-box">
            <span class="marca-badge">RNT · COLOMBIA</span>
            <p class="marca-titulo">Alojamiento Turístico</p>
            <div class="marca-sub">Viviendas vs. establecimientos</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    seccion = st.radio(
        "Navegación",
        options=["Resumen", "Comparar ciudades", "Calidad de datos"],
        index=0,
    )

    st.markdown("<div style='height: 0.7rem;'></div>", unsafe_allow_html=True)

    ciudad_sel = st.selectbox(
        "Ciudad destacada",
        options=ORDEN_CIUDADES,
        index=0,  # Medellín por defecto
    )

    st.markdown(
        """
        <div class="sidebar-footer">
            <b>Corte de datos:</b> diciembre de 2026<br>
            <b>Base:</b> 40.556 alojamientos activos en 4 ciudades<br>
            <b>Privacidad:</b> solo totales agregados
        </div>
        """,
        unsafe_allow_html=True,
    )


fila_ciudad = df_metricas[df_metricas["ciudad"] == ciudad_sel].iloc[0]
otras = df_metricas[df_metricas["ciudad"] != ciudad_sel]


# --- VISTA 1: RESUMEN ---
if seccion == "Resumen":
    st.markdown(
        f"""
        <div class="header-row">
            <div>
                <h1 class="page-title">Viviendas turísticas en {ciudad_sel}</h1>
                <p class="page-sub">
                    Participación en registros, camas y estructura de alojamiento frente a las otras 3 ciudades principales.
                </p>
            </div>
            <div class="city-pill">Foco: {ciudad_sel} · RNT dic. 2026</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Fila de 4 tarjetas KPI comparadas con el promedio de las otras 3 ciudades
    dif_aloj = float(fila_ciudad["total_alojamientos"]) - float(otras["total_alojamientos"].mean())
    dif_pct_reg = float(fila_ciudad["pct_viv_registros"]) - float(otras["pct_viv_registros"].mean())
    dif_pct_camas = float(fila_ciudad["pct_viv_camas"]) - float(otras["pct_viv_camas"].mean())
    dif_prom = float(fila_ciudad["prom_camas_total"]) - float(otras["prom_camas_total"].mean())

    k1, k2, k3, k4 = st.columns(4, gap="medium")
    with k1:
        render_kpi(
            f"Alojamientos en {ciudad_sel}",
            fmt_entero(fila_ciudad["total_alojamientos"]),
            f"{fmt_delta(dif_aloj, '', 0)} vs. promedio otras 3 ({fmt_entero(otras['total_alojamientos'].mean())})",
        )
    with k2:
        render_kpi(
            "% viviendas en registros",
            fmt_pct(fila_ciudad["pct_viv_registros"]),
            f"{fmt_delta(dif_pct_reg, ' pp')} vs. otras 3 ({fmt_pct(otras['pct_viv_registros'].mean())})",
        )
    with k3:
        render_kpi(
            "% viviendas en camas",
            fmt_pct(fila_ciudad["pct_viv_camas"]),
            f"{fmt_delta(dif_pct_camas, ' pp')} vs. otras 3 ({fmt_pct(otras['pct_viv_camas'].mean())})",
        )
    with k4:
        render_kpi(
            "Camas promedio / registro",
            fmt_num(fila_ciudad["prom_camas_total"], 1),
            f"{fmt_delta(dif_prom, ' camas')} vs. otras 3 ({fmt_num(otras['prom_camas_total'].mean(), 1)})",
        )

    st.markdown("<div style='height: 0.9rem;'></div>", unsafe_allow_html=True)

    # Cuadrícula fila 1: Gráfica principal grande + Dona en camas
    c_izq, c_der = st.columns([1.65, 1.0], gap="medium")
    with c_izq:
        with st.container(border=True):
            fig_principal = crear_barras_agrupadas(
                df=df_metricas,
                col_s1="pct_viv_registros",
                col_s2="pct_viv_camas",
                nombre_s1="% en registros",
                nombre_s2="% en camas",
                titulo=titulo_principal_ciudad(fila_ciudad),
                y_max=108,
                resaltar=ciudad_sel,
                fondo=FONDO_TARJETA,
                height=395,
                mostrar_fuente=True,
            )
            st.plotly_chart(fig_principal, width="stretch", config={"displayModeBar": False})

    with c_der:
        with st.container(border=True):
            fig_dona = crear_dona_camas(
                camas_viv=int(fila_ciudad["viv_camas"]),
                camas_est=int(fila_ciudad["est_camas"]),
                ciudad=ciudad_sel,
                fondo=FONDO_TARJETA,
                height=395,
            )
            st.plotly_chart(fig_dona, width="stretch", config={"displayModeBar": False})

    st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)

    # Cuadrícula fila 2: Barras por subcategoría + Camas promedio por tipo
    b_izq, b_der = st.columns([1.35, 1.0], gap="medium")
    with b_izq:
        with st.container(border=True):
            fig_sub = crear_barras_subcategorias(
                df_sub=df_sub,
                ciudad=ciudad_sel,
                top_n=6,
                fondo=FONDO_TARJETA,
                height=360,
            )
            st.plotly_chart(fig_sub, width="stretch", config={"displayModeBar": False})

    with b_der:
        with st.container(border=True):
            fig_prom = crear_barras_camas_promedio(
                prom_viv=float(fila_ciudad["prom_camas_viv"]),
                prom_est=float(fila_ciudad["prom_camas_est"]),
                ciudad=ciudad_sel,
                fondo=FONDO_TARJETA,
                height=360,
            )
            st.plotly_chart(fig_prom, width="stretch", config={"displayModeBar": False})

    cob_ciudad = fmt_cobertura(
        float(fila_ciudad["pct_cobertura_viv"]),
        int(fila_ciudad["viv_sin_capacidad"]),
    )
    st.markdown(
        f"""
        <div class="nota-pie">
            <b>Nota:</b> Camas promedio calculadas sobre registros con capacidad reportada.
            En <b>{ciudad_sel}</b>, la cobertura de capacidad en viviendas turísticas es de <b>{cob_ciudad}</b>
            ({fmt_entero(fila_ciudad["viv_sin_capacidad"])} sin dato). · {FUENTE_TEXTO}
        </div>
        """,
        unsafe_allow_html=True,
    )


# --- VISTA 2: COMPARAR CIUDADES ---
elif seccion == "Comparar ciudades":
    st.markdown(
        f"""
        <div class="header-row">
            <div>
                <h1 class="page-title">Comparar las 4 ciudades · Foco en {ciudad_sel}</h1>
                <p class="page-sub">
                    Contraste directo de registros, participación en camas y escala promedio por tipo de alojamiento.
                </p>
            </div>
            <div class="city-pill">Resaltada: {ciudad_sel}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_a, col_b = st.columns(2, gap="medium")
    with col_a:
        with st.container(border=True):
            fig_comp1 = crear_barras_agrupadas(
                df=df_metricas,
                col_s1="pct_viv_registros",
                col_s2="pct_viv_camas",
                nombre_s1="% en registros",
                nombre_s2="% en camas",
                titulo=titulo_principal_ciudad(fila_ciudad),
                y_max=108,
                resaltar=ciudad_sel,
                fondo=FONDO_TARJETA,
                height=420,
                mostrar_fuente=True,
            )
            st.plotly_chart(fig_comp1, width="stretch", config={"displayModeBar": False})

    with col_b:
        with st.container(border=True):
            max_prom = float(df_metricas["prom_camas_est"].max()) * 1.22
            fig_comp2 = crear_barras_agrupadas(
                df=df_metricas,
                col_s1="prom_camas_viv",
                col_s2="prom_camas_est",
                nombre_s1="Viviendas (camas/reg.)",
                nombre_s2="Establecimientos (camas/reg.)",
                titulo=f"{ciudad_sel}: {fmt_num(fila_ciudad['prom_camas_viv'], 1)} camas por vivienda vs. {fmt_num(fila_ciudad['prom_camas_est'], 1)} por establecimiento",
                y_max=max_prom,
                resaltar=ciudad_sel,
                es_porcentaje=False,
                fondo=FONDO_TARJETA,
                height=420,
                mostrar_fuente=True,
            )
            st.plotly_chart(fig_comp2, width="stretch", config={"displayModeBar": False})

    st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown("**Resumen comparativo de las 4 ciudades (totales agregados)**")
        tabla_comp = pd.DataFrame(
            {
                "Ciudad": df_metricas["ciudad"],
                "Alojamientos": df_metricas["total_alojamientos"].map(fmt_entero),
                "Viviendas": df_metricas["viv_registros"].map(fmt_entero),
                "Establecimientos": df_metricas["est_registros"].map(fmt_entero),
                "% viv. registros": df_metricas["pct_viv_registros"].map(fmt_pct),
                "% viv. camas": df_metricas["pct_viv_camas"].map(fmt_pct),
                "Camas prom. total": df_metricas["prom_camas_total"].map(lambda v: fmt_num(v, 1)),
                "Camas prom. viv.": df_metricas["prom_camas_viv"].map(lambda v: fmt_num(v, 1)),
                "Camas prom. est.": df_metricas["prom_camas_est"].map(lambda v: fmt_num(v, 1)),
            }
        )
        st.dataframe(tabla_comp, width="stretch", hide_index=True)
        st.markdown(f"<div class='nota-pie'>{FUENTE_TEXTO}</div>", unsafe_allow_html=True)


# --- VISTA 3: CALIDAD DE DATOS ---
else:
    st.markdown(
        f"""
        <div class="header-row">
            <div>
                <h1 class="page-title">Calidad de datos · {ciudad_sel} y las 4 ciudades</h1>
                <p class="page-sub">
                    Cobertura de capacidad reportada e impacto de los registros inconsistentes (habitaciones &gt; camas).
                </p>
            </div>
            <div class="city-pill">Transparencia metodológica</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    total_sin_cap_4 = int(df_metricas["total_sin_capacidad"].sum())
    total_incons_4 = int(df_metricas["total_inconsistentes"].sum())
    cob_viv_ciudad = fmt_cobertura(
        float(fila_ciudad["pct_cobertura_viv"]),
        int(fila_ciudad["viv_sin_capacidad"]),
    )
    cambio_hab_ciudad = float(fila_ciudad["pct_viv_hab_sin"]) - float(fila_ciudad["pct_viv_hab_con"])

    q1, q2, q3, q4 = st.columns(4, gap="medium")
    with q1:
        render_kpi(
            f"Cobertura viviendas ({ciudad_sel})",
            cob_viv_ciudad,
            f"{fmt_entero(fila_ciudad['viv_sin_capacidad'])} sin dato de {fmt_entero(fila_ciudad['viv_registros'])}",
            neutro=True,
        )
    with q2:
        render_kpi(
            f"Sin capacidad ({ciudad_sel})",
            fmt_entero(fila_ciudad["total_sin_capacidad"]),
            f"De {fmt_entero(total_sin_cap_4)} en las 4 ciudades",
            neutro=True,
        )
    with q3:
        render_kpi(
            f"Inconsistentes ({ciudad_sel})",
            fmt_entero(fila_ciudad["total_inconsistentes"]),
            f"De {fmt_entero(total_incons_4)} con hab. > camas",
            neutro=True,
        )
    with q4:
        render_kpi(
            f"Cambio % hab. ({ciudad_sel})",
            fmt_delta(cambio_hab_ciudad, " pp"),
            f"De {fmt_pct(fila_ciudad['pct_viv_hab_con'])} a {fmt_pct(fila_ciudad['pct_viv_hab_sin'])} al depurar",
        )

    st.markdown("<div style='height: 0.9rem;'></div>", unsafe_allow_html=True)

    d_izq, d_der = st.columns([1.35, 1.0], gap="medium")
    with d_izq:
        with st.container(border=True):
            fig_depurar = crear_barras_agrupadas(
                df=df_metricas,
                col_s1="pct_viv_hab_con",
                col_s2="pct_viv_hab_sin",
                nombre_s1="Todos los registros",
                nombre_s2="Sin inconsistentes",
                titulo="Habitaciones en Bogotá: de 63 % a 37 % al depurar",
                y_max=76,
                resaltar=None,
                fondo=FONDO_TARJETA,
                height=420,
                mostrar_fuente=True,
            )
            st.plotly_chart(fig_depurar, width="stretch", config={"displayModeBar": False})

    with d_der:
        with st.container(border=True):
            st.markdown("**Cobertura e inconsistencias por ciudad y categoría**")
            filas_calidad = []
            for _, row in df_resumen.iterrows():
                pct_cob = 100.0 * row["registros_con_capacidad"] / row["registros"]
                cat_corta = "Viviendas" if row["categoria"] == "VIVIENDAS TURÍSTICAS" else "Establecimientos"
                filas_calidad.append(
                    {
                        "Ciudad": row["ciudad"],
                        "Tipo": cat_corta,
                        "Registros": fmt_entero(row["registros"]),
                        "Sin dato": fmt_entero(row["registros_sin_capacidad"]),
                        "Cobertura": fmt_cobertura(pct_cob, int(row["registros_sin_capacidad"])),
                        "Hab. > camas": fmt_entero(row["registros_inconsistentes"]),
                    }
                )
            st.dataframe(pd.DataFrame(filas_calidad), width="stretch", hide_index=True, height=325)
            st.markdown(
                f"""
                <div class="nota-pie">
                    Cuando existen registros sin dato, la cobertura nunca se redondea a 100,0 %
                    (por ejemplo, Bogotá en viviendas es <b>99,98 %</b> con 2 faltantes). · {FUENTE_TEXTO}
                </div>
                """,
                unsafe_allow_html=True,
            )

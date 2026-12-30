"""
Dashboard tipo Power BI en Streamlit: Oferta de viviendas turísticas en Colombia.
Lee únicamente tablas agregadas generadas por `src/resumen.py`:
- `app/resumen.csv`
- `app/resumen_subcategorias.csv`

Reutiliza colores, tipografía y gráficas centralizadas en `src/estilo.py`.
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
    CREMA_TITULO,
    FONDO,
    FONDO_TARJETA,
    FONDO_TRANSPARENTE,
    FUENTE_FAMILIA,
    FUENTE_TEXTO,
    ORDEN_CIUDADES,
    TEXTO,
    TEXTO_SECUNDARIO,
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


OPCION_TODAS = "Todas las ciudades"
OPCIONES_CIUDAD = ORDEN_CIUDADES + [OPCION_TODAS]


st.set_page_config(
    page_title="Viviendas turísticas en Colombia (RNT)",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="expanded",
)


# Estilo visual minimalista tipo Power BI (escala compacta y legible al 100 % de zoom)
st.markdown(
    f"""
    <style>
        html, body, .stApp, .js-plotly-plot .plotly, .js-plotly-plot .plotly text {{
            font-family: {FUENTE_FAMILIA} !important;
        }}
        .stApp {{
            background-color: {FONDO};
            color: {TEXTO};
        }}
        .block-container {{
            padding-top: 0.7rem;
            padding-bottom: 1.05rem;
            padding-left: 1.25rem;
            padding-right: 1.25rem;
            max-width: 1480px;
        }}
        header[data-testid="stHeader"] {{
            background-color: {FONDO};
            height: 2.1rem;
        }}
        /* Barra lateral verde oscuro */
        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, {BARRA_VERDE} 0%, #0A4630 100%);
            border-right: 1px solid rgba(255, 255, 255, 0.08);
        }}
        [data-testid="stSidebarContent"] {{
            padding-top: 0.75rem;
        }}
        [data-testid="stSidebar"] .stRadio > label,
        [data-testid="stSidebar"] .stSelectbox > label,
        [data-testid="stSidebar"] .stRadio > label p,
        [data-testid="stSidebar"] .stSelectbox > label p {{
            font-size: 0.71rem;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            color: {ACENTO_CLARO} !important;
            font-weight: 700;
            margin-bottom: 0.2rem;
        }}
        [data-testid="stSidebar"] div[role="radiogroup"] {{
            gap: 0.24rem;
        }}
        [data-testid="stSidebar"] div[role="radiogroup"] label {{
            background-color: rgba(255, 255, 255, 0.07);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 8px;
            padding: 0.36rem 0.65rem;
            transition: background-color 0.15s ease;
        }}
        [data-testid="stSidebar"] div[role="radiogroup"] label p {{
            color: {FONDO} !important;
            font-size: 0.8rem;
        }}
        [data-testid="stSidebar"] div[role="radiogroup"] label:hover {{
            background-color: rgba(143, 208, 174, 0.20);
        }}
        [data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {{
            background-color: rgba(143, 208, 174, 0.26);
            border-left: 3.5px solid {ACENTO_CLARO};
        }}
        [data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p {{
            font-weight: 700;
        }}
        /* Selector de ciudad: texto oscuro (#2B2B28) sobre fondo claro (#FFFFFF) */
        [data-testid="stSidebar"] [data-baseweb="select"] > div {{
            background-color: {FONDO_TARJETA} !important;
            border: 1px solid {BORDE_TARJETA} !important;
            border-radius: 8px !important;
            min-height: 2.05rem;
        }}
        [data-testid="stSidebar"] [data-baseweb="select"] > div * {{
            color: {TEXTO} !important;
            fill: {TEXTO} !important;
            font-size: 0.8rem;
            font-weight: 600;
        }}
        [data-baseweb="popover"] ul[role="listbox"] {{
            background-color: {FONDO_TARJETA} !important;
        }}
        [data-baseweb="popover"] ul[role="listbox"] li {{
            color: {TEXTO} !important;
            font-size: 0.8rem;
        }}
        [data-baseweb="popover"] ul[role="listbox"] li:hover,
        [data-baseweb="popover"] ul[role="listbox"] li[aria-selected="true"] {{
            background-color: {CREMA_TITULO} !important;
            color: {TEXTO} !important;
            font-weight: 600;
        }}
        /* Marca en la barra lateral */
        .marca-box {{
            padding: 0.15rem 0 0.65rem 0;
            border-bottom: 1px solid rgba(255, 255, 255, 0.14);
            margin-bottom: 0.75rem;
        }}
        .marca-badge {{
            display: inline-block;
            background-color: {ACENTO_CLARO};
            color: {BARRA_VERDE} !important;
            font-weight: 800;
            font-size: 0.68rem;
            letter-spacing: 0.05em;
            padding: 0.12rem 0.48rem;
            border-radius: 999px;
            margin-bottom: 0.35rem;
        }}
        .marca-titulo {{
            font-size: 0.98rem;
            font-weight: 700;
            line-height: 1.2;
            color: {FONDO} !important;
            margin: 0;
        }}
        .marca-sub {{
            font-size: 0.73rem;
            color: rgba(250, 248, 243, 0.84) !important;
            margin-top: 0.15rem;
        }}
        .sidebar-footer {{
            margin-top: 1.15rem;
            padding-top: 0.6rem;
            border-top: 1px solid rgba(255, 255, 255, 0.14);
            font-size: 0.72rem;
            color: rgba(250, 248, 243, 0.84) !important;
            line-height: 1.45;
        }}
        .sidebar-footer b {{
            color: {FONDO} !important;
        }}
        /* Encabezado principal compacto */
        .header-row {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 0.7rem;
            margin-bottom: 0.65rem;
            flex-wrap: wrap;
        }}
        .page-title {{
            color: {TEXTO};
            font-size: 1.36rem;
            font-weight: 700;
            line-height: 1.15;
            margin: 0;
        }}
        .page-sub {{
            color: {TEXTO_SECUNDARIO};
            font-size: 0.78rem;
            margin-top: 0.16rem;
            margin-bottom: 0;
        }}
        .city-pill {{
            background-color: {CREMA_TITULO};
            color: {TEXTO};
            border: 1px solid {BORDE_TARJETA};
            border-radius: 999px;
            padding: 0.2rem 0.68rem;
            font-size: 0.73rem;
            font-weight: 600;
            white-space: nowrap;
        }}
        /* Tarjetas KPI compactas y legibles */
        .kpi-card {{
            background-color: {FONDO_TARJETA};
            border: 1px solid {BORDE_TARJETA};
            border-top: 3px solid {ACENTO_OSCURO};
            border-radius: 10px;
            padding: 0.58rem 0.78rem 0.55rem 0.78rem;
            box-shadow: 0 2px 8px rgba(43, 43, 40, 0.045);
            height: 100%;
        }}
        .kpi-label {{
            color: {TEXTO_SECUNDARIO};
            font-size: 0.72rem;
            font-weight: 600;
            margin-bottom: 0.15rem;
        }}
        .kpi-value {{
            color: {TEXTO};
            font-size: 1.32rem;
            font-weight: 700;
            line-height: 1.15;
        }}
        .kpi-delta {{
            color: {ACENTO_OSCURO};
            font-size: 0.71rem;
            font-weight: 600;
            margin-top: 0.22rem;
        }}
        .kpi-delta.neutro {{
            color: {TEXTO_SECUNDARIO};
            font-weight: 500;
        }}
        /* Tarjetas de gráficas: fondo blanco redondeado, franja #E9DFC9 y Plotly transparente */
        [data-testid="stVerticalBlockBorderWrapper"] {{
            background-color: {FONDO_TARJETA};
            border: 1px solid {BORDE_TARJETA} !important;
            border-radius: 12px !important;
            box-shadow: 0 2px 8px rgba(43, 43, 40, 0.045);
            padding: 0.45rem 0.65rem 0.42rem 0.65rem;
            overflow: hidden;
        }}
        .stPlotlyChart, .stPlotlyChart > div {{
            background-color: transparent !important;
        }}
        .card-header {{
            background-color: {CREMA_TITULO};
            color: {TEXTO};
            font-size: 0.8rem;
            font-weight: 700;
            line-height: 1.28;
            padding: 0.36rem 0.64rem;
            border-radius: 7px;
            margin-bottom: 0.25rem;
        }}
        .card-footer {{
            color: {TEXTO_SECUNDARIO};
            font-size: 0.71rem;
            line-height: 1.38;
            padding-top: 0.24rem;
            margin-top: 0.1rem;
            border-top: 1px solid #EFE8D9;
        }}
        .nota-pie {{
            color: {TEXTO_SECUNDARIO};
            font-size: 0.73rem;
            line-height: 1.42;
            margin-top: 0.38rem;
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
            "viv_hab_con": viv.loc[tot.index, "habitaciones_todos"].values,
            "tot_hab_con": tot["habitaciones_todos"].values,
            "viv_hab_sin": viv.loc[tot.index, "habitaciones_sin_inconsistentes"].values,
            "tot_hab_sin": tot["habitaciones_sin_inconsistentes"].values,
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


def construir_totales_4_ciudades(df_metricas: pd.DataFrame) -> pd.Series:
    """Suma las 4 ciudades y calcula porcentajes y promedios desde los totales."""
    total_aloj = int(df_metricas["total_alojamientos"].sum())
    total_con = int(df_metricas["total_con_capacidad"].sum())
    total_sin = int(df_metricas["total_sin_capacidad"].sum())
    total_inc = int(df_metricas["total_inconsistentes"].sum())

    viv_reg = int(df_metricas["viv_registros"].sum())
    est_reg = int(df_metricas["est_registros"].sum())
    viv_con = int(df_metricas["viv_con_capacidad"].sum())
    est_con = int(df_metricas["est_con_capacidad"].sum())
    viv_sin = int(df_metricas["viv_sin_capacidad"].sum())
    est_sin = int(df_metricas["est_sin_capacidad"].sum())

    viv_camas = int(df_metricas["viv_camas"].sum())
    est_camas = int(df_metricas["est_camas"].sum())
    tot_camas = int(df_metricas["tot_camas"].sum())

    viv_hab_con = int(df_metricas["viv_hab_con"].sum())
    tot_hab_con = int(df_metricas["tot_hab_con"].sum())
    viv_hab_sin = int(df_metricas["viv_hab_sin"].sum())
    tot_hab_sin = int(df_metricas["tot_hab_sin"].sum())

    return pd.Series(
        {
            "ciudad": OPCION_TODAS,
            "total_alojamientos": total_aloj,
            "total_con_capacidad": total_con,
            "total_sin_capacidad": total_sin,
            "total_inconsistentes": total_inc,
            "viv_registros": viv_reg,
            "est_registros": est_reg,
            "viv_con_capacidad": viv_con,
            "est_con_capacidad": est_con,
            "viv_sin_capacidad": viv_sin,
            "est_sin_capacidad": est_sin,
            "viv_camas": viv_camas,
            "est_camas": est_camas,
            "tot_camas": tot_camas,
            "pct_viv_registros": 100.0 * viv_reg / total_aloj,
            "pct_viv_camas": 100.0 * viv_camas / tot_camas,
            "pct_viv_hab_con": 100.0 * viv_hab_con / tot_hab_con,
            "pct_viv_hab_sin": 100.0 * viv_hab_sin / tot_hab_sin,
            "prom_camas_total": tot_camas / total_con,
            "prom_camas_viv": viv_camas / viv_con,
            "prom_camas_est": est_camas / est_con,
            "pct_cobertura_viv": 100.0 * viv_con / viv_reg,
            "pct_cobertura_est": 100.0 * est_con / est_reg,
        }
    )


def texto_comparacion(valor: float, referencia: float, unidad: str, ref_texto: str, decimales: int = 1) -> tuple[str, bool]:
    """Compara `valor` frente a `referencia`. Si la diferencia redondeada es 0, devuelve 'Igual al resto'."""
    dif = valor - referencia
    if round(dif, decimales) == 0:
        return "Igual al resto", True
    signo = "+" if dif > 0 else "-"
    cuerpo = fmt_entero(abs(dif)) if decimales == 0 else fmt_num(abs(dif), decimales)
    return f"{signo}{cuerpo}{unidad} frente a las otras 3 ({ref_texto})", False


def fmt_cambio_pp(valor_final: float, valor_inicial: float) -> str:
    """Formatea un cambio en puntos porcentuales sin mostrar -0,0."""
    dif = valor_final - valor_inicial
    if round(dif, 1) == 0:
        return "0,0 pp"
    signo = "+" if dif > 0 else "-"
    return f"{signo}{fmt_num(abs(dif), 1)} pp"


def render_kpi(label: str, valor: str, detalle: str, neutro: bool = False) -> None:
    """Renderiza una tarjeta KPI compacta."""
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


def render_card_header(titulo: str) -> None:
    """Franja sutil crema denso (#E9DFC9) detrás del título de cada tarjeta."""
    st.markdown(f'<div class="card-header">{titulo}</div>', unsafe_allow_html=True)


def render_card_footer(texto: str) -> None:
    """Pie de tarjeta fuera de Plotly para evitar cualquier solapamiento."""
    st.markdown(f'<div class="card-footer">{texto}</div>', unsafe_allow_html=True)


def mostrar_grafica(fig) -> None:
    """Renderiza Plotly respetando fondo transparente y fuente Source Sans (theme=None)."""
    st.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False})


def titulo_principal(fila: pd.Series, es_todas: bool) -> str:
    """Título dinámico de la gráfica principal según la selección."""
    pct_reg_ent = int(round(float(fila["pct_viv_registros"])))
    pct_cam_ent = int(round(float(fila["pct_viv_camas"])))
    prefijo = "Las 4 ciudades" if es_todas else str(fila["ciudad"])
    return f"{prefijo}: viviendas turísticas, {pct_reg_ent} % de registros y {pct_cam_ent} % de camas"


df_resumen, df_sub, df_metricas = cargar_datos()
totales_4 = construir_totales_4_ciudades(df_metricas)


# --- BARRA LATERAL VERDE OSCURO ---
with st.sidebar:
    st.markdown(
        """
        <div class="marca-box">
            <span class="marca-badge">RNT Colombia</span>
            <p class="marca-titulo">Alojamiento Turístico</p>
            <div class="marca-sub">Viviendas frente a establecimientos</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    opciones_vista = ["Resumen", "Comparar ciudades", "Calidad de datos"]
    vista_param = st.query_params.get("vista", "")
    idx_vista = opciones_vista.index(vista_param) if vista_param in opciones_vista else 0

    seccion = st.radio(
        "Navegación",
        options=opciones_vista,
        index=idx_vista,
    )

    st.markdown("<div style='height: 0.35rem;'></div>", unsafe_allow_html=True)

    ciudad_param = st.query_params.get("ciudad", "")
    idx_ciudad = OPCIONES_CIUDAD.index(ciudad_param) if ciudad_param in OPCIONES_CIUDAD else 0

    ciudad_sel = st.selectbox(
        "Ciudad",
        options=OPCIONES_CIUDAD,
        index=idx_ciudad,  # Medellín por defecto
    )

    st.markdown(
        """
        <div class="sidebar-footer">
            <b>Corte:</b> diciembre de 2026<br>
            <b>Base:</b> 40.556 alojamientos activos<br>
            <b>Privacidad:</b> solo totales agregados
        </div>
        """,
        unsafe_allow_html=True,
    )


es_todas = ciudad_sel == OPCION_TODAS
resaltar_ciudad = None if es_todas else ciudad_sel
fila_activa = totales_4 if es_todas else df_metricas[df_metricas["ciudad"] == ciudad_sel].iloc[0]
etiqueta_ambito = "las 4 ciudades" if es_todas else ciudad_sel


# --- VISTA 1: RESUMEN ---
if seccion == "Resumen":
    titulo_pagina = "Viviendas turísticas en las 4 ciudades" if es_todas else f"Viviendas turísticas en {ciudad_sel}"
    sub_pagina = (
        "Totales consolidados de Medellín, Bogotá, Cartagena y Santa Marta."
        if es_todas
        else "Participación en registros, camas y estructura de alojamiento frente a las otras 3 ciudades."
    )
    pill_texto = (
        "Consolidado de las 4 ciudades, diciembre de 2026"
        if es_todas
        else f"Foco en {ciudad_sel}, diciembre de 2026"
    )

    st.markdown(
        f"""
        <div class="header-row">
            <div>
                <h1 class="page-title">{titulo_pagina}</h1>
                <p class="page-sub">{sub_pagina}</p>
            </div>
            <div class="city-pill">{pill_texto}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Fila de 4 tarjetas KPI
    k1, k2, k3, k4 = st.columns(4, gap="small")

    if es_todas:
        with k1:
            render_kpi(
                "Alojamientos en las 4 ciudades",
                fmt_entero(fila_activa["total_alojamientos"]),
                f"{fmt_entero(fila_activa['viv_registros'])} viviendas y {fmt_entero(fila_activa['est_registros'])} establecimientos",
                neutro=True,
            )
        with k2:
            render_kpi(
                "% viviendas en registros",
                fmt_pct(fila_activa["pct_viv_registros"]),
                "Calculado sobre el total de registros",
                neutro=True,
            )
        with k3:
            render_kpi(
                "% viviendas en camas",
                fmt_pct(fila_activa["pct_viv_camas"]),
                f"Sobre {fmt_entero(fila_activa['tot_camas'])} camas reportadas",
                neutro=True,
            )
        with k4:
            render_kpi(
                "Camas promedio por registro",
                fmt_num(fila_activa["prom_camas_total"], 1),
                f"{fmt_num(fila_activa['prom_camas_viv'], 1)} en viviendas y {fmt_num(fila_activa['prom_camas_est'], 1)} en establecimientos",
                neutro=True,
            )
    else:
        otras = df_metricas[df_metricas["ciudad"] != ciudad_sel]
        otras_aloj_prom = float(otras["total_alojamientos"].mean())
        otras_pct_reg = 100.0 * float(otras["viv_registros"].sum()) / float(otras["total_alojamientos"].sum())
        otras_pct_camas = 100.0 * float(otras["viv_camas"].sum()) / float(otras["tot_camas"].sum())
        otras_prom_camas = float(otras["tot_camas"].sum()) / float(otras["total_con_capacidad"].sum())

        d1, n1 = texto_comparacion(
            float(fila_activa["total_alojamientos"]), otras_aloj_prom, "", fmt_entero(otras_aloj_prom), decimales=0
        )
        d2, n2 = texto_comparacion(
            float(fila_activa["pct_viv_registros"]), otras_pct_reg, " pp", fmt_pct(otras_pct_reg), decimales=1
        )
        d3, n3 = texto_comparacion(
            float(fila_activa["pct_viv_camas"]), otras_pct_camas, " pp", fmt_pct(otras_pct_camas), decimales=1
        )
        d4, n4 = texto_comparacion(
            float(fila_activa["prom_camas_total"]), otras_prom_camas, " camas", fmt_num(otras_prom_camas, 1), decimales=1
        )

        with k1:
            render_kpi(f"Alojamientos en {ciudad_sel}", fmt_entero(fila_activa["total_alojamientos"]), d1, neutro=n1)
        with k2:
            render_kpi("% viviendas en registros", fmt_pct(fila_activa["pct_viv_registros"]), d2, neutro=n2)
        with k3:
            render_kpi("% viviendas en camas", fmt_pct(fila_activa["pct_viv_camas"]), d3, neutro=n3)
        with k4:
            render_kpi("Camas promedio por registro", fmt_num(fila_activa["prom_camas_total"], 1), d4, neutro=n4)

    st.markdown("<div style='height: 0.4rem;'></div>", unsafe_allow_html=True)

    # Fila 1 de tarjetas: Gráfica principal grande + Dona en camas
    c_izq, c_der = st.columns([1.65, 1.0], gap="small")
    with c_izq:
        with st.container(border=True):
            render_card_header(titulo_principal(fila_activa, es_todas))
            fig_principal = crear_barras_agrupadas(
                df=df_metricas,
                col_s1="pct_viv_registros",
                col_s2="pct_viv_camas",
                nombre_s1="% en registros",
                nombre_s2="% en camas",
                y_max=108,
                resaltar=resaltar_ciudad,
                fondo=FONDO_TRANSPARENTE,
                height=248,
                mostrar_titulo=False,
                mostrar_fuente=False,
            )
            mostrar_grafica(fig_principal)
            render_card_footer(FUENTE_TEXTO)

    with c_der:
        with st.container(border=True):
            render_card_header(f"Distribución de camas en {etiqueta_ambito}")
            fig_dona = crear_dona_camas(
                camas_viv=int(fila_activa["viv_camas"]),
                camas_est=int(fila_activa["est_camas"]),
                fondo=FONDO_TRANSPARENTE,
                borde_dona=FONDO_TARJETA,
                height=248,
                mostrar_titulo=False,
            )
            mostrar_grafica(fig_dona)
            render_card_footer(
                f"{fmt_entero(fila_activa['viv_camas'])} camas en viviendas y "
                f"{fmt_entero(fila_activa['est_camas'])} en establecimientos. {FUENTE_TEXTO}"
            )

    st.markdown("<div style='height: 0.35rem;'></div>", unsafe_allow_html=True)

    # Fila 2 de tarjetas: Barras por subcategoría + Camas promedio por tipo
    b_izq, b_der = st.columns([1.35, 1.0], gap="small")
    with b_izq:
        with st.container(border=True):
            render_card_header(f"Registros por subcategoría en {etiqueta_ambito}")
            fig_sub = crear_barras_subcategorias(
                df_sub=df_sub,
                ciudad=resaltar_ciudad,
                top_n=6,
                fondo=FONDO_TRANSPARENTE,
                height=226,
                mostrar_titulo=False,
            )
            mostrar_grafica(fig_sub)
            render_card_footer(f"Principales tipos de alojamiento registrados. {FUENTE_TEXTO}")

    with b_der:
        with st.container(border=True):
            render_card_header(f"Camas promedio por tipo en {etiqueta_ambito}")
            fig_prom = crear_barras_camas_promedio(
                prom_viv=float(fila_activa["prom_camas_viv"]),
                prom_est=float(fila_activa["prom_camas_est"]),
                fondo=FONDO_TRANSPARENTE,
                height=226,
                mostrar_titulo=False,
                mostrar_nota_interna=False,
            )
            mostrar_grafica(fig_prom)
            razon = float(fila_activa["prom_camas_est"]) / float(fila_activa["prom_camas_viv"])
            render_card_footer(
                f"1 establecimiento equivale a {fmt_num(razon, 1)} viviendas en camas. {FUENTE_TEXTO}"
            )

    cob_viv = fmt_cobertura(
        float(fila_activa["pct_cobertura_viv"]),
        int(fila_activa["viv_sin_capacidad"]),
    )
    st.markdown(
        f"""
        <div class="nota-pie">
            <b>Nota:</b> Las camas promedio se calculan sobre los registros con capacidad reportada.
            La cobertura en viviendas turísticas de {etiqueta_ambito} es de <b>{cob_viv}</b>
            ({fmt_entero(fila_activa["viv_sin_capacidad"])} sin dato).
        </div>
        """,
        unsafe_allow_html=True,
    )


# --- VISTA 2: COMPARAR CIUDADES ---
elif seccion == "Comparar ciudades":
    titulo_comp = (
        "Comparación de las 4 ciudades"
        if es_todas
        else f"Comparación de las 4 ciudades con foco en {ciudad_sel}"
    )
    pill_comp = "Todas las ciudades en verde" if es_todas else f"Ciudad resaltada: {ciudad_sel}"

    st.markdown(
        f"""
        <div class="header-row">
            <div>
                <h1 class="page-title">{titulo_comp}</h1>
                <p class="page-sub">
                    Contraste de registros, participación en camas y tamaño promedio por tipo de alojamiento.
                </p>
            </div>
            <div class="city-pill">{pill_comp}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_a, col_b = st.columns(2, gap="small")
    with col_a:
        with st.container(border=True):
            render_card_header(titulo_principal(fila_activa, es_todas))
            fig_comp1 = crear_barras_agrupadas(
                df=df_metricas,
                col_s1="pct_viv_registros",
                col_s2="pct_viv_camas",
                nombre_s1="% en registros",
                nombre_s2="% en camas",
                y_max=108,
                resaltar=resaltar_ciudad,
                fondo=FONDO_TRANSPARENTE,
                height=272,
                mostrar_titulo=False,
                mostrar_fuente=False,
            )
            mostrar_grafica(fig_comp1)
            render_card_footer(FUENTE_TEXTO)

    with col_b:
        with st.container(border=True):
            pref_b = "Las 4 ciudades" if es_todas else ciudad_sel
            render_card_header(
                f"{pref_b}: {fmt_num(fila_activa['prom_camas_viv'], 1)} camas por vivienda frente a "
                f"{fmt_num(fila_activa['prom_camas_est'], 1)} por establecimiento"
            )
            max_prom = float(df_metricas["prom_camas_est"].max()) * 1.24
            fig_comp2 = crear_barras_agrupadas(
                df=df_metricas,
                col_s1="prom_camas_viv",
                col_s2="prom_camas_est",
                nombre_s1="Viviendas (camas por registro)",
                nombre_s2="Establecimientos (camas por registro)",
                y_max=max_prom,
                resaltar=resaltar_ciudad,
                es_porcentaje=False,
                fondo=FONDO_TRANSPARENTE,
                height=272,
                mostrar_titulo=False,
                mostrar_fuente=False,
            )
            mostrar_grafica(fig_comp2)
            render_card_footer(f"Promedios sobre registros con capacidad reportada. {FUENTE_TEXTO}")

    st.markdown("<div style='height: 0.35rem;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        render_card_header("Resumen comparativo de las 4 ciudades y total consolidado")
        df_tabla = pd.concat([df_metricas, pd.DataFrame([totales_4])], ignore_index=True)
        tabla_comp = pd.DataFrame(
            {
                "Ciudad": df_tabla["ciudad"].replace({OPCION_TODAS: "Total 4 ciudades"}),
                "Alojamientos": df_tabla["total_alojamientos"].map(fmt_entero),
                "Viviendas": df_tabla["viv_registros"].map(fmt_entero),
                "Establecimientos": df_tabla["est_registros"].map(fmt_entero),
                "% viviendas registros": df_tabla["pct_viv_registros"].map(fmt_pct),
                "% viviendas camas": df_tabla["pct_viv_camas"].map(fmt_pct),
                "Camas prom. total": df_tabla["prom_camas_total"].map(lambda v: fmt_num(v, 1)),
                "Camas prom. viviendas": df_tabla["prom_camas_viv"].map(lambda v: fmt_num(v, 1)),
                "Camas prom. establecimientos": df_tabla["prom_camas_est"].map(lambda v: fmt_num(v, 1)),
            }
        )
        st.dataframe(tabla_comp, width="stretch", hide_index=True)
        render_card_footer(f"Los porcentajes y promedios del total se calculan desde las sumas. {FUENTE_TEXTO}")


# --- VISTA 3: CALIDAD DE DATOS ---
else:
    titulo_cal = (
        "Calidad de datos en las 4 ciudades"
        if es_todas
        else f"Calidad de datos en {ciudad_sel} y las 4 ciudades"
    )
    st.markdown(
        f"""
        <div class="header-row">
            <div>
                <h1 class="page-title">{titulo_cal}</h1>
                <p class="page-sub">
                    Cobertura de capacidad reportada e impacto de los registros inconsistentes con más habitaciones que camas.
                </p>
            </div>
            <div class="city-pill">Transparencia metodológica</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    total_sin_cap_4 = int(totales_4["total_sin_capacidad"])
    total_incons_4 = int(totales_4["total_inconsistentes"])
    cob_viv_activa = fmt_cobertura(
        float(fila_activa["pct_cobertura_viv"]),
        int(fila_activa["viv_sin_capacidad"]),
    )

    q1, q2, q3, q4 = st.columns(4, gap="small")
    etq_corto = "las 4 ciudades" if es_todas else ciudad_sel
    with q1:
        render_kpi(
            f"Cobertura en viviendas ({etq_corto})",
            cob_viv_activa,
            f"{fmt_entero(fila_activa['viv_sin_capacidad'])} sin dato de {fmt_entero(fila_activa['viv_registros'])}",
            neutro=True,
        )
    with q2:
        sub_q2 = (
            f"Sobre {fmt_entero(totales_4['total_alojamientos'])} alojamientos"
            if es_todas
            else f"De {fmt_entero(total_sin_cap_4)} en las 4 ciudades"
        )
        render_kpi(f"Sin capacidad en {etq_corto}", fmt_entero(fila_activa["total_sin_capacidad"]), sub_q2, neutro=True)
    with q3:
        sub_q3 = (
            "Registros con más habitaciones que camas"
            if es_todas
            else f"De {fmt_entero(total_incons_4)} con más habitaciones que camas"
        )
        render_kpi(
            f"Inconsistentes en {etq_corto}",
            fmt_entero(fila_activa["total_inconsistentes"]),
            sub_q3,
            neutro=True,
        )
    with q4:
        render_kpi(
            f"Cambio en habitaciones ({etq_corto})",
            fmt_cambio_pp(float(fila_activa["pct_viv_hab_sin"]), float(fila_activa["pct_viv_hab_con"])),
            f"De {fmt_pct(fila_activa['pct_viv_hab_con'])} a {fmt_pct(fila_activa['pct_viv_hab_sin'])} al depurar",
        )

    st.markdown("<div style='height: 0.4rem;'></div>", unsafe_allow_html=True)

    d_izq, d_der = st.columns([1.12, 1.18], gap="small")
    with d_izq:
        with st.container(border=True):
            render_card_header("Habitaciones en Bogotá: de 63 % a 37 % al depurar")
            fig_depurar = crear_barras_agrupadas(
                df=df_metricas,
                col_s1="pct_viv_hab_con",
                col_s2="pct_viv_hab_sin",
                nombre_s1="Todos los registros",
                nombre_s2="Sin inconsistentes",
                y_max=76,
                resaltar=None,
                fondo=FONDO_TRANSPARENTE,
                height=310,
                mostrar_titulo=False,
                mostrar_fuente=False,
            )
            mostrar_grafica(fig_depurar)
            render_card_footer(f"Comparación excluyendo registros con más habitaciones que camas. {FUENTE_TEXTO}")

    with d_der:
        with st.container(border=True):
            render_card_header("Cobertura e inconsistencias por ciudad y tipo")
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
                        "Inconsistentes": fmt_entero(row["registros_inconsistentes"]),
                    }
                )
            st.dataframe(pd.DataFrame(filas_calidad), width="stretch", hide_index=True, height=318)
            render_card_footer(
                f"Inconsistentes: registros con más habitaciones que camas. Si existen faltantes, nunca se redondea a 100,0 % (Bogotá en viviendas: 99,98 %). {FUENTE_TEXTO}"
            )

"""
Estilo visual minimalista reutilizable para gráficas de Plotly
(notebooks y dashboard en Streamlit).

Regla de color (`resaltar`):
- Si `resaltar` tiene una ciudad: esa ciudad va en verdes (#8FD0AE y #127A55)
  y el resto en grises (#D3CEC4 y #77736B), con leyenda en grises.
- Si `resaltar` es None: todas las ciudades van en verdes (#8FD0AE y #127A55),
  con leyenda en verdes.
"""

import math
import pandas as pd
import plotly.graph_objects as go


# Paleta oficial del proyecto
FONDO = "#FAF8F3"
FONDO_TARJETA = "#FFFFFF"
FONDO_TRANSPARENTE = "rgba(0,0,0,0)"
CREMA_TITULO = "#E9DFC9"
BORDE_TARJETA = "#E5DFD0"
BARRA_VERDE = "#0E5A3E"
TEXTO = "#2B2B28"
TEXTO_SECUNDARIO = "#4A4943"
TEXTO_FUENTE = TEXTO_SECUNDARIO

# Tipografía compartida con Streamlit (fuente Source Sans incluida en el entorno)
FUENTE_FAMILIA = "Source Sans, sans-serif"

# Tonos neutros (grises) y de acento (verdes)
NEUTRO_CLARO = "#D3CEC4"
NEUTRO_OSCURO = "#77736B"
ACENTO_CLARO = "#8FD0AE"
ACENTO_OSCURO = "#127A55"

ORDEN_CIUDADES = ["Medellín", "Bogotá", "Cartagena", "Santa Marta"]
FUENTE_TEXTO = "Fuente: Registro Nacional de Turismo (RNT), diciembre de 2026."

ETIQUETAS_SUBCATEGORIA = {
    "APARTAMENTO TURÍSTICO": "Apartamento turístico",
    "OTRO TIPO DE VIVIENDA TURÍSTICA": "Otra vivienda turística",
    "HOTEL": "Hotel",
    "CASA TURÍSTICA": "Casa turística",
    "HOSTAL": "Hostal",
    "FINCA TURISTICA (ALOJAMIENTO RURAL)": "Finca turística",
    "APARTAHOTEL": "Apartahotel",
    "ALBERGUE": "Albergue",
    "OTROS TIPOS DE HOSPEDAJE TURÍSTICOS NO PERMANENTES": "Otro hospedaje no perm.",
    "CAMPAMENTO": "Campamento",
    "CENTRO VACACIONAL": "Centro vacacional",
    "GLAMPING": "Glamping",
    "REFUGIO": "Refugio",
}


def fmt_pct(valor: float, negrita: bool = False, decimales: int = 1) -> str:
    """Formatea un porcentaje con coma decimal (ej. 90,7 %)."""
    texto = f"{valor:.{decimales}f} %".replace(".", ",")
    return f"<b>{texto}</b>" if negrita else texto


def fmt_num(valor: float, decimales: int = 1, negrita: bool = False) -> str:
    """Formatea un número decimal con punto de miles y coma decimal (ej. 4,9)."""
    texto = f"{valor:,.{decimales}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"<b>{texto}</b>" if negrita else texto


def fmt_entero(valor: int | float) -> str:
    """Formatea un entero con punto como separador de miles (ej. 9.796)."""
    return f"{int(round(valor)):,}".replace(",", ".")


def fmt_cobertura(porcentaje: float, sin_dato: int) -> str:
    """Formatea la cobertura sin redondear a 100,0 % cuando existen registros sin dato."""
    if sin_dato == 0:
        return "100,0 %"
    if round(porcentaje, 1) >= 100.0:
        truncado = math.floor(porcentaje * 100) / 100
        if truncado >= 100.0:
            truncado = 99.99
        return fmt_pct(truncado, decimales=2)
    return fmt_pct(porcentaje, decimales=1)


def etiquetar_ciudades(ciudades, resaltar: str | None = None) -> list[str]:
    """Devuelve los nombres de ciudades poniendo en negrita la ciudad resaltada (si aplica)."""
    return [f"<b>{c}</b>" if resaltar and c == resaltar else str(c) for c in ciudades]


def colores_serie(ciudades, resaltar: str | None = None, oscuro: bool = False) -> list[str]:
    """Asigna colores según la regla `resaltar`:
    - `resaltar` con ciudad: esa ciudad en verde y el resto en gris.
    - `resaltar=None`: todas las ciudades en verde.
    """
    verde = ACENTO_OSCURO if oscuro else ACENTO_CLARO
    gris = NEUTRO_OSCURO if oscuro else NEUTRO_CLARO

    if resaltar is None:
        return [verde] * len(ciudades)
    return [verde if c == resaltar else gris for c in ciudades]


def ordenar_ciudades(df: pd.DataFrame, col_ciudad: str = "ciudad") -> pd.DataFrame:
    """Ordena el DataFrame en el orden fijo: Medellín, Bogotá, Cartagena, Santa Marta."""
    out = df.copy()
    out[col_ciudad] = pd.Categorical(out[col_ciudad], categories=ORDEN_CIUDADES, ordered=True)
    return out.sort_values(col_ciudad).reset_index(drop=True)


def aplicar_estilo_minimalista(
    fig: go.Figure,
    titulo: str = "",
    y_max: float = 108,
    fondo: str = FONDO,
    height: int = 460,
    mostrar_titulo: bool = True,
    mostrar_fuente: bool = True,
) -> go.Figure:
    """Aplica estilo minimalista con fuente Source Sans, sin cuadrícula ni eje Y visible."""
    annotations = []
    if mostrar_fuente:
        annotations.append(
            dict(
                text=FUENTE_TEXTO,
                xref="paper",
                yref="paper",
                x=0.0,
                y=-0.16,
                showarrow=False,
                font=dict(family=FUENTE_FAMILIA, size=10.5, color=TEXTO_SECUNDARIO),
            )
        )

    title_cfg = (
        dict(
            text=f"<b>{titulo}</b>",
            xref="paper",
            x=0.0,
            xanchor="left",
            y=0.95,
            yref="container",
            yanchor="top",
            font=dict(family=FUENTE_FAMILIA, size=17, color=TEXTO),
        )
        if (mostrar_titulo and titulo)
        else None
    )

    margen_sup = 94 if (mostrar_titulo and titulo) else 32
    margen_inf = 60 if mostrar_fuente else 24
    margen_izq = 36 if (mostrar_titulo and titulo) else 10
    margen_der = 24 if (mostrar_titulo and titulo) else 10

    fig.update_layout(
        paper_bgcolor=fondo,
        plot_bgcolor=fondo,
        separators=",.",
        title=title_cfg,
        font=dict(family=FUENTE_FAMILIA, size=11.5, color=TEXTO),
        yaxis=dict(
            visible=False,
            showgrid=False,
            zeroline=False,
            range=[0, y_max],
            rangemode="tozero",
        ),
        xaxis=dict(
            title="",
            showgrid=False,
            showline=True,
            linecolor=NEUTRO_CLARO,
            linewidth=1,
            tickfont=dict(family=FUENTE_FAMILIA, size=11.5, color=TEXTO),
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.03,
            yref="paper",
            xanchor="left",
            x=0.0,
            title=None,
            bgcolor=FONDO_TRANSPARENTE,
            font=dict(family=FUENTE_FAMILIA, size=11, color=TEXTO_SECUNDARIO),
            itemclick=False,
            itemdoubleclick=False,
        ),
        barmode="group",
        bargap=0.28,
        bargroupgap=0.10,
        margin=dict(t=margen_sup, b=margen_inf, l=margen_izq, r=margen_der),
        height=height,
        annotations=annotations,
    )
    return fig


def crear_barras_agrupadas(
    df: pd.DataFrame,
    col_s1: str,
    col_s2: str,
    nombre_s1: str,
    nombre_s2: str,
    titulo: str = "",
    y_max: float = 108,
    resaltar: str | None = None,
    es_porcentaje: bool = True,
    fondo: str = FONDO,
    height: int = 460,
    mostrar_titulo: bool = True,
    mostrar_fuente: bool = True,
) -> go.Figure:
    """Crea una gráfica de barras agrupadas con estilo minimalista y parámetro `resaltar`."""
    datos = ordenar_ciudades(df)
    ciudades = list(datos["ciudad"])
    etiquetas_x = etiquetar_ciudades(ciudades, resaltar=resaltar)

    colores_1 = colores_serie(ciudades, resaltar=resaltar, oscuro=False)
    colores_2 = colores_serie(ciudades, resaltar=resaltar, oscuro=True)

    if resaltar is None:
        leyenda_c1, leyenda_c2 = ACENTO_CLARO, ACENTO_OSCURO
    else:
        leyenda_c1, leyenda_c2 = NEUTRO_CLARO, NEUTRO_OSCURO

    formatear = fmt_pct if es_porcentaje else lambda v, negrita=False: fmt_num(v, 1, negrita=negrita)

    txt_s1 = [formatear(v, negrita=(resaltar is not None and c == resaltar)) for c, v in zip(ciudades, datos[col_s1])]
    txt_s2 = [formatear(v, negrita=(resaltar is not None and c == resaltar)) for c, v in zip(ciudades, datos[col_s2])]
    hover_s1 = [formatear(v) for v in datos[col_s1]]
    hover_s2 = [formatear(v) for v in datos[col_s2]]

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            name=nombre_s1,
            x=etiquetas_x,
            y=datos[col_s1],
            marker=dict(color=colores_1, line=dict(width=0)),
            text=txt_s1,
            textposition="outside",
            textfont=dict(family=FUENTE_FAMILIA, size=11, color=TEXTO),
            customdata=hover_s1,
            hovertemplate=f"%{{x}}<br>{nombre_s1}: %{{customdata}}<extra></extra>",
            showlegend=False,
            cliponaxis=False,
        )
    )

    fig.add_trace(
        go.Bar(
            name=nombre_s2,
            x=etiquetas_x,
            y=datos[col_s2],
            marker=dict(color=colores_2, line=dict(width=0)),
            text=txt_s2,
            textposition="outside",
            textfont=dict(family=FUENTE_FAMILIA, size=11, color=TEXTO),
            customdata=hover_s2,
            hovertemplate=f"%{{x}}<br>{nombre_s2}: %{{customdata}}<extra></extra>",
            showlegend=False,
            cliponaxis=False,
        )
    )

    fig.add_trace(
        go.Scatter(
            x=[None],
            y=[None],
            mode="markers",
            marker=dict(symbol="square", size=9.5, color=leyenda_c1),
            name=nombre_s1,
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[None],
            y=[None],
            mode="markers",
            marker=dict(symbol="square", size=9.5, color=leyenda_c2),
            name=nombre_s2,
            hoverinfo="skip",
        )
    )

    return aplicar_estilo_minimalista(
        fig,
        titulo=titulo,
        y_max=y_max,
        fondo=fondo,
        height=height,
        mostrar_titulo=mostrar_titulo,
        mostrar_fuente=mostrar_fuente,
    )


def crear_dona_camas(
    camas_viv: int,
    camas_est: int,
    ciudad: str = "",
    fondo: str = FONDO_TRANSPARENTE,
    borde_dona: str = FONDO_TARJETA,
    height: int = 248,
    mostrar_titulo: bool = False,
) -> go.Figure:
    """Crea una gráfica de dona transparente con la distribución de camas por tipo."""
    total = camas_viv + camas_est
    pct_viv = 100.0 * camas_viv / total if total else 0.0
    pct_est = 100.0 - pct_viv

    etiquetas = ["Viviendas turísticas", "Establecimientos"]
    valores = [camas_viv, camas_est]
    hover_txt = [
        f"{fmt_entero(camas_viv)} camas ({fmt_pct(pct_viv)})",
        f"{fmt_entero(camas_est)} camas ({fmt_pct(pct_est)})",
    ]

    fig = go.Figure(
        go.Pie(
            labels=etiquetas,
            values=valores,
            hole=0.64,
            sort=False,
            direction="clockwise",
            marker=dict(colors=[ACENTO_OSCURO, NEUTRO_CLARO], line=dict(color=borde_dona, width=2.5)),
            textinfo="none",
            customdata=hover_txt,
            hovertemplate="<b>%{label}</b><br>%{customdata}<extra></extra>",
        )
    )

    title_cfg = (
        dict(
            text=f"<b>Camas en {ciudad} por tipo</b>",
            xref="paper",
            x=0.0,
            xanchor="left",
            y=0.95,
            yref="container",
            yanchor="top",
            font=dict(family=FUENTE_FAMILIA, size=14.5, color=TEXTO),
        )
        if (mostrar_titulo and ciudad)
        else None
    )

    fig.update_layout(
        paper_bgcolor=fondo,
        plot_bgcolor=fondo,
        separators=",.",
        title=title_cfg,
        font=dict(family=FUENTE_FAMILIA, size=11.5, color=TEXTO),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.05,
            xanchor="center",
            x=0.5,
            bgcolor=FONDO_TRANSPARENTE,
            font=dict(family=FUENTE_FAMILIA, size=11, color=TEXTO_SECUNDARIO),
            itemclick=False,
            itemdoubleclick=False,
        ),
        margin=dict(t=40 if mostrar_titulo else 10, b=36, l=10, r=10),
        height=height,
        annotations=[
            dict(
                text=f"<b>{fmt_pct(pct_viv)}</b><br><span style='font-size:11px;color:{TEXTO_SECUNDARIO}'>en viviendas</span>",
                x=0.5,
                y=0.5,
                xref="paper",
                yref="paper",
                showarrow=False,
                font=dict(family=FUENTE_FAMILIA, size=18, color=ACENTO_OSCURO),
            )
        ],
    )
    return fig


def crear_barras_subcategorias(
    df_sub: pd.DataFrame,
    ciudad: str | None = None,
    top_n: int = 6,
    fondo: str = FONDO_TRANSPARENTE,
    height: int = 226,
    mostrar_titulo: bool = False,
) -> go.Figure:
    """Crea barras horizontales transparentes con las principales subcategorías."""
    if ciudad is None:
        sub = (
            df_sub.groupby(["categoria", "sub_categoria"], as_index=False)["registros"]
            .sum()
            .sort_values("registros", ascending=False)
        )
    else:
        sub = df_sub[df_sub["ciudad"] == ciudad].copy().sort_values("registros", ascending=False)

    total = int(sub["registros"].sum())

    if len(sub) > top_n:
        principales = sub.head(top_n).copy()
        resto = sub.iloc[top_n:]
        fila_otros = pd.DataFrame(
            [
                {
                    "categoria": "OTROS",
                    "sub_categoria": "Otras subcategorías",
                    "registros": int(resto["registros"].sum()),
                }
            ]
        )
        sub_plot = pd.concat([principales[["categoria", "sub_categoria", "registros"]], fila_otros], ignore_index=True)
    else:
        sub_plot = sub[["categoria", "sub_categoria", "registros"]].copy()

    sub_plot["etiqueta"] = sub_plot["sub_categoria"].map(
        lambda s: ETIQUETAS_SUBCATEGORIA.get(s, s.capitalize())
    )
    sub_plot = sub_plot.iloc[::-1].reset_index(drop=True)

    colores = [
        ACENTO_OSCURO
        if cat == "VIVIENDAS TURÍSTICAS"
        else (NEUTRO_OSCURO if cat == "ESTABLECIMIENTOS DE ALOJAMIENTO TURÍSTICO" else NEUTRO_CLARO)
        for cat in sub_plot["categoria"]
    ]

    pcts = [100.0 * r / total if total else 0.0 for r in sub_plot["registros"]]
    textos = [f" {fmt_entero(r)} ({fmt_pct(p)})" for r, p in zip(sub_plot["registros"], pcts)]
    max_x = float(sub_plot["registros"].max()) * 1.50 if len(sub_plot) else 10

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=sub_plot["etiqueta"],
            x=sub_plot["registros"],
            orientation="h",
            marker=dict(color=colores, line=dict(width=0)),
            text=textos,
            textposition="outside",
            textfont=dict(family=FUENTE_FAMILIA, size=10.8, color=TEXTO),
            customdata=[f"{fmt_entero(r)} registros ({fmt_pct(p)})" for r, p in zip(sub_plot["registros"], pcts)],
            hovertemplate="<b>%{y}</b><br>%{customdata}<extra></extra>",
            showlegend=False,
            cliponaxis=False,
        )
    )

    fig.add_trace(
        go.Scatter(
            x=[None],
            y=[None],
            mode="markers",
            marker=dict(symbol="square", size=9, color=ACENTO_OSCURO),
            name="Viviendas",
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[None],
            y=[None],
            mode="markers",
            marker=dict(symbol="square", size=9, color=NEUTRO_OSCURO),
            name="Establecimientos",
            hoverinfo="skip",
        )
    )

    title_cfg = (
        dict(
            text=f"<b>Registros por subcategoría en {ciudad or 'las 4 ciudades'}</b>",
            xref="paper",
            x=0.0,
            xanchor="left",
            y=0.95,
            yref="container",
            yanchor="top",
            font=dict(family=FUENTE_FAMILIA, size=14.5, color=TEXTO),
        )
        if mostrar_titulo
        else None
    )

    fig.update_layout(
        paper_bgcolor=fondo,
        plot_bgcolor=fondo,
        separators=",.",
        title=title_cfg,
        font=dict(family=FUENTE_FAMILIA, size=11, color=TEXTO),
        xaxis=dict(visible=False, showgrid=False, zeroline=False, range=[0, max_x]),
        yaxis=dict(showgrid=False, showline=False, tickfont=dict(family=FUENTE_FAMILIA, size=11, color=TEXTO)),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            yref="paper",
            xanchor="left",
            x=0.0,
            bgcolor=FONDO_TRANSPARENTE,
            font=dict(family=FUENTE_FAMILIA, size=10.8, color=TEXTO_SECUNDARIO),
            itemclick=False,
            itemdoubleclick=False,
        ),
        margin=dict(t=68 if mostrar_titulo else 28, b=8, l=142, r=30),
        height=height,
    )
    return fig


def crear_barras_camas_promedio(
    prom_viv: float,
    prom_est: float,
    ciudad: str = "",
    fondo: str = FONDO_TRANSPARENTE,
    height: int = 226,
    mostrar_titulo: bool = False,
    mostrar_nota_interna: bool = False,
) -> go.Figure:
    """Compara camas promedio por registro entre viviendas y establecimientos."""
    tipos = ["Viviendas<br>turísticas", "Establecimientos<br>de alojamiento"]
    valores = [prom_viv, prom_est]
    colores = [ACENTO_OSCURO, NEUTRO_OSCURO]
    max_y = max(valores) * 1.25 if max(valores) > 0 else 10

    fig = go.Figure(
        go.Bar(
            x=tipos,
            y=valores,
            width=0.42,
            marker=dict(color=colores, line=dict(width=0)),
            text=[f"<b>{fmt_num(v, 1)}</b>" for v in valores],
            textposition="outside",
            textfont=dict(family=FUENTE_FAMILIA, size=12, color=TEXTO),
            customdata=[f"{fmt_num(v, 1)} camas por registro" for v in valores],
            hovertemplate="<b>%{x}</b><br>%{customdata}<extra></extra>",
            showlegend=False,
            cliponaxis=False,
        )
    )

    annotations = []
    if mostrar_nota_interna and prom_viv > 0:
        razon = prom_est / prom_viv
        annotations.append(
            dict(
                text=f"1 establecimiento equivale a {fmt_num(razon, 1)} viviendas en camas",
                xref="paper",
                yref="paper",
                x=0.0,
                y=-0.22,
                showarrow=False,
                font=dict(family=FUENTE_FAMILIA, size=11, color=TEXTO_SECUNDARIO),
            )
        )

    title_cfg = (
        dict(
            text=f"<b>Camas promedio por tipo en {ciudad or 'las 4 ciudades'}</b>",
            xref="paper",
            x=0.0,
            xanchor="left",
            y=0.95,
            yref="container",
            yanchor="top",
            font=dict(family=FUENTE_FAMILIA, size=14.5, color=TEXTO),
        )
        if mostrar_titulo
        else None
    )

    fig.update_layout(
        paper_bgcolor=fondo,
        plot_bgcolor=fondo,
        separators=",.",
        title=title_cfg,
        font=dict(family=FUENTE_FAMILIA, size=11.5, color=TEXTO),
        yaxis=dict(visible=False, showgrid=False, zeroline=False, range=[0, max_y], rangemode="tozero"),
        xaxis=dict(
            showgrid=False,
            showline=True,
            linecolor=NEUTRO_CLARO,
            linewidth=1,
            tickfont=dict(family=FUENTE_FAMILIA, size=11.2, color=TEXTO),
        ),
        margin=dict(t=60 if mostrar_titulo else 20, b=54 if mostrar_nota_interna else 34, l=16, r=16),
        height=height,
        annotations=annotations,
    )
    return fig

"""
Estilo visual minimalista reutilizable para gráficas de Plotly
(notebooks y dashboard en Streamlit).

Regla de color (`resaltar`):
- Si `resaltar` tiene una ciudad: esa ciudad va en verdes (#8FD0AE y #127A55)
  y el resto en grises (#D3CEC4 y #77736B), con leyenda en grises.
- Si `resaltar` es None: todas las ciudades van en verdes (#8FD0AE y #127A55),
  con leyenda en verdes.
"""

import pandas as pd
import plotly.graph_objects as go


# Paleta oficial del proyecto
FONDO = "#F6F1E7"
TEXTO = "#2B2B28"
TEXTO_FUENTE = "#6E6A63"

# Tonos neutros (grises) y de acento (verdes)
NEUTRO_CLARO = "#D3CEC4"
NEUTRO_OSCURO = "#77736B"
ACENTO_CLARO = "#8FD0AE"
ACENTO_OSCURO = "#127A55"

ORDEN_CIUDADES = ["Medellín", "Bogotá", "Cartagena", "Santa Marta"]
FUENTE_TEXTO = "Fuente: Registro Nacional de Turismo (RNT), diciembre de 2026."


def fmt_pct(valor: float, negrita: bool = False) -> str:
    """Formatea un porcentaje con un decimal y coma decimal (ej. 90,7 %)."""
    texto = f"{valor:.1f} %".replace(".", ",")
    return f"<b>{texto}</b>" if negrita else texto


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


def aplicar_estilo_minimalista(fig: go.Figure, titulo: str, y_max: float = 108) -> go.Figure:
    """Aplica fondo crema, sin cuadrícula ni eje Y visible, título alineado con la leyenda y fuente pequeña."""
    fig.update_layout(
        paper_bgcolor=FONDO,
        plot_bgcolor=FONDO,
        separators=",.",
        title=dict(
            text=f"<b>{titulo}</b>",
            xref="paper",
            x=0.0,
            xanchor="left",
            y=0.95,
            yref="container",
            yanchor="top",
            font=dict(family="Arial, sans-serif", size=19, color=TEXTO),
        ),
        font=dict(family="Arial, sans-serif", size=13, color=TEXTO),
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
            tickfont=dict(size=13, color=TEXTO),
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            yref="paper",
            xanchor="left",
            x=0.0,
            title=None,
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=12, color=TEXTO),
            itemclick=False,
            itemdoubleclick=False,
        ),
        barmode="group",
        bargap=0.28,
        bargroupgap=0.10,
        margin=dict(t=105, b=68, l=48, r=30),
        height=460,
        annotations=[
            dict(
                text=FUENTE_TEXTO,
                xref="paper",
                yref="paper",
                x=0.0,
                y=-0.16,
                showarrow=False,
                font=dict(size=10.5, color=TEXTO_FUENTE),
            )
        ],
    )
    return fig


def crear_barras_agrupadas(
    df: pd.DataFrame,
    col_s1: str,
    col_s2: str,
    nombre_s1: str,
    nombre_s2: str,
    titulo: str,
    y_max: float = 108,
    resaltar: str | None = None,
) -> go.Figure:
    """Crea una gráfica de barras agrupadas con estilo minimalista y parámetro `resaltar`.

    - `resaltar="<ciudad>"`: esa ciudad va en verdes (#8FD0AE / #127A55), el resto en
      grises (#D3CEC4 / #77736B) y la leyenda en grises.
    - `resaltar=None`: todas las ciudades y la leyenda van en verdes (#8FD0AE / #127A55).
    """
    datos = ordenar_ciudades(df)
    ciudades = list(datos["ciudad"])
    etiquetas_x = etiquetar_ciudades(ciudades, resaltar=resaltar)

    colores_1 = colores_serie(ciudades, resaltar=resaltar, oscuro=False)
    colores_2 = colores_serie(ciudades, resaltar=resaltar, oscuro=True)

    if resaltar is None:
        leyenda_c1, leyenda_c2 = ACENTO_CLARO, ACENTO_OSCURO
    else:
        leyenda_c1, leyenda_c2 = NEUTRO_CLARO, NEUTRO_OSCURO

    txt_s1 = [fmt_pct(v, negrita=(resaltar is not None and c == resaltar)) for c, v in zip(ciudades, datos[col_s1])]
    txt_s2 = [fmt_pct(v, negrita=(resaltar is not None and c == resaltar)) for c, v in zip(ciudades, datos[col_s2])]
    hover_s1 = [fmt_pct(v) for v in datos[col_s1]]
    hover_s2 = [fmt_pct(v) for v in datos[col_s2]]

    fig = go.Figure()

    # Barras reales (sin leyenda propia para que la leyenda coincida exactamente con la regla)
    fig.add_trace(
        go.Bar(
            name=nombre_s1,
            x=etiquetas_x,
            y=datos[col_s1],
            marker=dict(color=colores_1, line=dict(width=0)),
            text=txt_s1,
            textposition="outside",
            textfont=dict(size=12.5, color=TEXTO),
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
            textfont=dict(size=12.5, color=TEXTO),
            customdata=hover_s2,
            hovertemplate=f"%{{x}}<br>{nombre_s2}: %{{customdata}}<extra></extra>",
            showlegend=False,
            cliponaxis=False,
        )
    )

    # Entradas de leyenda coherentes con los colores usados
    fig.add_trace(
        go.Scatter(
            x=[None],
            y=[None],
            mode="markers",
            marker=dict(symbol="square", size=11, color=leyenda_c1),
            name=nombre_s1,
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[None],
            y=[None],
            mode="markers",
            marker=dict(symbol="square", size=11, color=leyenda_c2),
            name=nombre_s2,
            hoverinfo="skip",
        )
    )

    return aplicar_estilo_minimalista(fig, titulo=titulo, y_max=y_max)

"""
Genera las tablas agregadas para el dashboard de Streamlit:
1. `app/resumen.csv`: totales por ciudad y categoría (8 filas).
2. `app/resumen_subcategorias.csv`: totales por ciudad, categoría y subcategoría.

Reglas de privacidad:
- Sin filas individuales.
- Sin códigos RNT ni códigos geográficos.
- Sin datos personales.
"""

from pathlib import Path
import duckdb


RUTA_LIMPIO = Path("data/processed/rnt_limpio.csv")
RUTA_RESUMEN = Path("app/resumen.csv")
RUTA_SUBCATEGORIAS = Path("app/resumen_subcategorias.csv")


SQL_BASE = f"""
WITH base AS (
    SELECT
        CASE
            WHEN CODIGO_DEPARTAMENTO = '11' THEN 'Bogotá'
            WHEN CODIGO_MUNICIPIO = '5001' THEN 'Medellín'
            WHEN CODIGO_MUNICIPIO = '13001' THEN 'Cartagena'
            WHEN CODIGO_MUNICIPIO = '47001' THEN 'Santa Marta'
        END AS ciudad,
        CATEGORIA AS categoria,
        COALESCE(SUB_CATEGORIA, 'SIN SUBCATEGORÍA') AS sub_categoria,
        NUMERO_DE_HABITACIONES AS hab,
        NUMERO_DE_CAMAS AS camas,
        CASE
            WHEN NUMERO_DE_HABITACIONES IS NOT NULL
             AND NUMERO_DE_CAMAS IS NOT NULL
             AND NUMERO_DE_HABITACIONES > NUMERO_DE_CAMAS
            THEN TRUE
            ELSE FALSE
        END AS es_inconsistente
    FROM read_csv_auto(
        '{RUTA_LIMPIO.as_posix()}',
        types={{'CODIGO_RNT': 'VARCHAR', 'CODIGO_DEPARTAMENTO': 'VARCHAR', 'CODIGO_MUNICIPIO': 'VARCHAR'}}
    )
    WHERE (
        CODIGO_DEPARTAMENTO = '11'
        OR CODIGO_MUNICIPIO IN ('5001', '13001', '47001')
    )
    AND CATEGORIA IN (
        'VIVIENDAS TURÍSTICAS',
        'ESTABLECIMIENTOS DE ALOJAMIENTO TURÍSTICO'
    )
)
"""


def generar_resumen() -> None:
    """Calcula tablas agregadas desde rnt_limpio.csv y las guarda en app/."""
    con = duckdb.connect()

    sql_resumen = SQL_BASE + """
    SELECT
        ciudad,
        categoria,
        COUNT(*) AS registros,
        COUNT(*) FILTER (WHERE hab IS NOT NULL AND camas IS NOT NULL) AS registros_con_capacidad,
        COUNT(*) FILTER (WHERE hab IS NULL OR camas IS NULL) AS registros_sin_capacidad,
        COUNT(*) FILTER (WHERE es_inconsistente) AS registros_inconsistentes,
        CAST(COALESCE(SUM(hab), 0) AS BIGINT) AS habitaciones_todos,
        CAST(COALESCE(SUM(camas), 0) AS BIGINT) AS camas_todos,
        CAST(COALESCE(SUM(hab) FILTER (WHERE NOT es_inconsistente), 0) AS BIGINT) AS habitaciones_sin_inconsistentes,
        CAST(COALESCE(SUM(camas) FILTER (WHERE NOT es_inconsistente), 0) AS BIGINT) AS camas_sin_inconsistentes
    FROM base
    GROUP BY ciudad, categoria
    ORDER BY
        CASE ciudad
            WHEN 'Medellín' THEN 1
            WHEN 'Bogotá' THEN 2
            WHEN 'Cartagena' THEN 3
            WHEN 'Santa Marta' THEN 4
        END,
        categoria DESC;
    """

    sql_subcategorias = SQL_BASE + """
    SELECT
        ciudad,
        categoria,
        sub_categoria,
        COUNT(*) AS registros,
        COUNT(*) FILTER (WHERE hab IS NOT NULL AND camas IS NOT NULL) AS registros_con_capacidad,
        CAST(COALESCE(SUM(hab), 0) AS BIGINT) AS habitaciones_todos,
        CAST(COALESCE(SUM(camas), 0) AS BIGINT) AS camas_todos
    FROM base
    GROUP BY ciudad, categoria, sub_categoria
    ORDER BY
        CASE ciudad
            WHEN 'Medellín' THEN 1
            WHEN 'Bogotá' THEN 2
            WHEN 'Cartagena' THEN 3
            WHEN 'Santa Marta' THEN 4
        END,
        registros DESC;
    """

    df_resumen = con.execute(sql_resumen).fetchdf()
    df_sub = con.execute(sql_subcategorias).fetchdf()

    # Validación de consistencia interna
    assert int(df_resumen["registros"].sum()) == int(df_sub["registros"].sum()), "Totales no coinciden"

    RUTA_RESUMEN.parent.mkdir(parents=True, exist_ok=True)
    df_resumen.to_csv(RUTA_RESUMEN, index=False, encoding="utf-8")
    df_sub.to_csv(RUTA_SUBCATEGORIAS, index=False, encoding="utf-8")

    print(f"Resumen generado: {RUTA_RESUMEN} ({len(df_resumen)} filas, {len(df_resumen.columns)} cols)")
    print(f"Subcategorías generadas: {RUTA_SUBCATEGORIAS} ({len(df_sub)} filas, {len(df_sub.columns)} cols)")
    print(f"Total registros verificados: {int(df_resumen['registros'].sum()):,}")


if __name__ == "__main__":
    generar_resumen()

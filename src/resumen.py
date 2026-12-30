"""
Genera la tabla agregada `app/resumen.csv` para el dashboard de Streamlit.

Solo guarda totales por ciudad y categoría (8 filas en total):
- Sin filas individuales.
- Sin códigos RNT ni códigos geográficos.
- Sin datos personales.
"""

from pathlib import Path
import duckdb


RUTA_LIMPIO = Path("data/processed/rnt_limpio.csv")
RUTA_RESUMEN = Path("app/resumen.csv")


def generar_resumen() -> None:
    """Calcula totales por ciudad y categoría desde rnt_limpio.csv y los guarda en app/resumen.csv."""
    con = duckdb.connect()

    sql = f"""
    WITH base AS (
        SELECT
            CASE
                WHEN CODIGO_DEPARTAMENTO = '11' THEN 'Bogotá'
                WHEN CODIGO_MUNICIPIO = '5001' THEN 'Medellín'
                WHEN CODIGO_MUNICIPIO = '13001' THEN 'Cartagena'
                WHEN CODIGO_MUNICIPIO = '47001' THEN 'Santa Marta'
            END AS ciudad,
            CATEGORIA AS categoria,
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

    df_resumen = con.execute(sql).fetchdf()

    RUTA_RESUMEN.parent.mkdir(parents=True, exist_ok=True)
    df_resumen.to_csv(RUTA_RESUMEN, index=False, encoding="utf-8")

    print(f"Resumen generado en {RUTA_RESUMEN} ({len(df_resumen)} filas, {len(df_resumen.columns)} columnas):")
    print(df_resumen.to_string(index=False))


if __name__ == "__main__":
    generar_resumen()

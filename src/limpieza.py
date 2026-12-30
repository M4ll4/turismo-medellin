"""
Script de limpieza inicial del Registro Nacional de Turismo (RNT).

Pasos que realiza:
1. Lee el CSV original desde data/raw/ sin modificarlo.
2. Elimina las columnas con datos personales o sensibles.
3. Corrige las tildes y eñes dañadas por doble codificación en las columnas de texto.
4. Convierte habitaciones, camas y empleados a enteros (quitando la coma de miles).
5. Guarda el resultado limpio en data/processed/rnt_limpio.csv.
6. Muestra un resumen de filas, columnas y valores nulos antes y después (sin datos personales).
"""

from pathlib import Path
import pandas as pd


# Rutas de entrada (solo lectura) y salida
RUTA_RAW = Path("data/raw/Registro_Nacional_de_Turismo_-_RNT_20261230.csv")
RUTA_PROCESSED = Path("data/processed/rnt_limpio.csv")

# Columnas con datos personales o de contacto que debemos eliminar
COLUMNAS_PERSONALES = [
    "RAZON_SOCIAL_ESTABLECIMIENTO",
    "NIT",
    "DIGITO VERIFICACIÓN",
    "DIRECCIÓN COMERCIAL ESTABLECIMIENTO",
    "NÚM TELÉFONO",
    "NUM CELULAR",
    "CORREO ESTABLECIMIENTO",
    "CORREO PRESTADOR",
]

# Columnas numéricas que traen coma como separador de miles (ej. "1,584")
COLUMNAS_NUMERICAS = [
    "NUMERO_DE_HABITACIONES",
    "NUMERO_DE_CAMAS",
    "NUMERO_DE_EMPLEADOS",
]


def reparar_tildes(texto: object) -> object:
    """Corrige textos con tildes/eñes dañadas (ej. 'VIVIENDAS TURÃ\\x8dSTICAS' -> 'VIVIENDAS TURÍSTICAS')."""
    if pd.isna(texto) or not isinstance(texto, str):
        return texto

    # Si no aparecen los prefijos típicos de doble codificación, devolvemos el texto tal cual
    if "Ã" not in texto and "Â" not in texto:
        return texto

    # Reconstruimos los bytes originales (cp1252 con respaldo latin-1 para bytes 0x81, 0x8D, etc.)
    buffer = bytearray()
    for caracter in texto:
        try:
            buffer.extend(caracter.encode("cp1252"))
        except UnicodeEncodeError:
            if ord(caracter) <= 255:
                buffer.append(ord(caracter))
            else:
                return texto

    try:
        return buffer.decode("utf-8")
    except UnicodeDecodeError:
        return texto


def convertir_a_entero(serie: pd.Series) -> pd.Series:
    """Quita la coma de miles y convierte una columna a entero permitiendo nulos (Int64)."""
    sin_comas = serie.str.replace(",", "", regex=False).str.strip()
    return pd.to_numeric(sin_comas, errors="coerce").astype("Int64")


def limpiar_rnt() -> None:
    """Ejecuta el flujo completo de limpieza y muestra el resumen antes/después."""
    # 1. Leer el CSV original como texto para no alterar códigos ni perder formato antes de limpiar
    df_raw = pd.read_csv(RUTA_RAW, dtype=str, encoding="utf-8", low_memory=False)

    filas_antes, cols_antes = df_raw.shape
    nulos_antes = df_raw.isna().sum()

    # 2. Eliminar columnas con datos personales (trabajamos sobre una copia)
    df = df_raw.drop(columns=COLUMNAS_PERSONALES).copy()

    # 3. Corregir tildes dañadas en las columnas de texto restantes
    columnas_texto = [col for col in df.columns if col not in COLUMNAS_NUMERICAS]
    for col in columnas_texto:
        # Reparamos solo los valores únicos de cada columna para que sea mucho más rápido
        unicos = df[col].dropna().unique()
        mapa = {valor: reparar_tildes(valor) for valor in unicos}
        cambios = {k: v for k, v in mapa.items() if k != v}
        if cambios:
            df[col] = df[col].replace(cambios)

    # 4. Convertir habitaciones, camas y empleados a número entero (quitando coma de miles)
    for col in COLUMNAS_NUMERICAS:
        df[col] = convertir_a_entero(df[col])

    # 5. Guardar el archivo limpio en data/processed/
    RUTA_PROCESSED.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(RUTA_PROCESSED, index=False, encoding="utf-8")

    # 6. Resumen comparativo antes y después (sin imprimir filas ni datos personales)
    filas_despues, cols_despues = df.shape
    nulos_despues = df.isna().sum()

    print("=== RESUMEN DE LIMPIEZA RNT ===")
    print(f"Archivo de entrada : {RUTA_RAW}")
    print(f"Archivo de salida  : {RUTA_PROCESSED}")
    print(f"Filas              : {filas_antes:,} -> {filas_despues:,}")
    print(f"Columnas           : {cols_antes} -> {cols_despues} (se eliminaron {len(COLUMNAS_PERSONALES)})")

    print("\n--- Nulos ANTES de la limpieza (24 columnas) ---")
    for col, nulos in nulos_antes.items():
        print(f"  {col:<38} : {nulos:>6}")

    print("\n--- Nulos DESPUÉS de la limpieza (16 columnas) ---")
    for col, nulos in nulos_despues.items():
        print(f"  {col:<38} : {nulos:>6}  (tipo: {df[col].dtype})")


if __name__ == "__main__":
    limpiar_rnt()

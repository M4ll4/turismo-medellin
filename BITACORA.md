# Bitácora del proyecto

Registro resumido y unificado por fases del desarrollo técnico, decisiones, variables y cifras verificadas (sin datos personales).

## 1. Configuración inicial, limpieza y privacidad (`src/limpieza.py`)
- **Qué se hizo:** Se creó la estructura del proyecto (`.venv` con Python 3.15.3, `pandas`, `duckdb`, `plotly`, `streamlit`), `AGENTS.md`, `.gitignore` (`data/raw/`, `data/processed/`, `.venv/`) y `src/limpieza.py` para limpiar el CSV del RNT sin modificar `data/raw/`.
- **Archivos cambiados:** `AGENTS.md`, `.gitignore`, `requirements.txt`, `src/limpieza.py`, `data/processed/rnt_limpio.csv` (local), `BITACORA.md`.
- **Variables y transformaciones:** Reparación de doble codificación en tildes/eñes (`0` celdas dañadas); conversión a `Int64` sin coma de miles de `NUMERO_DE_HABITACIONES`, `NUMERO_DE_CAMAS` y `NUMERO_DE_EMPLEADOS`; eliminación de 8 columnas personales (`RAZON_SOCIAL_ESTABLECIMIENTO`, `NIT`, `DIGITO VERIFICACIÓN`, `DIRECCIÓN COMERCIAL ESTABLECIMIENTO`, `NÚM TELÉFONO`, `NUM CELULAR`, `CORREO ESTABLECIMIENTO`, `CORREO PRESTADOR`).
- **Cifras de verificación:** `132.466` filas intactas (`24` → `16` columnas); `20` categorías + `3` nulos sin tildes rotas; `915` nulos conservados en columnas de capacidad/empleados.
- **Hallazgos clave:** En `DEPARTAMENTO = 'BOGOTA'` hay `469` registros guardados por localidad (`USAQUEN`, `ENGATIVA`, `FONTIBON`, `SUBA`, `BOSA`, `USME`) además de `BOGOTA D.C.` (`16.049`), y existe `CARTAGENA DEL CHAIRA` (`15` en Caquetá), por lo que se decidió filtrar por códigos oficiales.

## 2. Análisis SQL en DuckDB, inconsistencias y cobertura (`notebooks/01_analisis.ipynb`)
- **Qué se hizo:** Se creó y ejecutó `notebooks/01_analisis.ipynb` con DuckDB sobre `rnt_limpio.csv`, filtrando Bogotá por `CODIGO_DEPARTAMENTO = '11'`, Medellín (`5001`), Cartagena (`13001`) y Santa Marta (`47001`) por `CODIGO_MUNICIPIO`, y las categorías `VIVIENDAS TURÍSTICAS` y `ESTABLECIMIENTOS DE ALOJAMIENTO TURÍSTICO`.
- **Archivos cambiados:** `notebooks/01_analisis.ipynb`.
- **Cifras de verificación:** `40.556` registros de alojamiento (`100 %` `ACTIVO`). Peso de viviendas (% registros / % camas): Medellín `90,7 %` / `51,7 %` (`9.796` alojamientos), Bogotá `91,8 %` / `47,8 %` (`11.073`), Cartagena `92,2 %` / `59,7 %` (`10.441`), Santa Marta `92,0 %` / `58,8 %` (`9.246`).
- **Inconsistencias y cobertura:** Sin borrar datos, se marcó `es_sospechoso` para registros con más habitaciones que camas (`769` casos; `321` viviendas en Bogotá sumaban `36.344` habitaciones y `582` camas). Al excluirlos, % en habitaciones cae en Bogotá de `63,3 %` a `37,0 %` (`-26,3 pp`), Santa Marta `57,8 %` → `49,4 %`, Cartagena `50,1 %` → `45,1 %`, Medellín `41,9 %` → `41,1 %` (en camas cambia `< 0,33 pp`). Cobertura en viviendas (`613` nulos totales, `0` ceros): Medellín `95,4 %` (`410` sin dato), Cartagena `98,3 %` (`160`), Santa Marta `99,8 %` (`20`), Bogotá `99,98 %` (`2`).

## 3. Estilo visual reutilizable y gráficas en Plotly (`src/estilo.py`, `notebooks/02_graficas.ipynb`)
- **Qué se hizo:** Se centralizó el diseño minimalista en `src/estilo.py` (registrado en `AGENTS.md`), se instaló `nbformat 5.11.1` para renderizar Plotly en notebooks y se construyó `notebooks/02_graficas.ipynb` con 2 gráficas (principal y depuración en habitaciones) más la cobertura como nota de texto.
- **Archivos cambiados:** `src/estilo.py`, `notebooks/02_graficas.ipynb`, `requirements.txt`, `AGENTS.md`.
- **Variables y reglas visuales:** Orden fijo (`ORDEN_CIUDADES`: Medellín, Bogotá, Cartagena, Santa Marta); parámetro `resaltar` (si recibe ciudad va en verdes `#8FD0AE`/`#127A55` y el resto y leyenda en grises `#D3CEC4`/`#77736B`; si es `None`, todas y la leyenda van en verdes); `FONDO = "#FAF8F3"`, `FONDO_TARJETA = "#FFFFFF"`, `CREMA_TITULO = "#E9DFC9"`, `TEXTO = "#2B2B28"`, `TEXTO_SECUNDARIO = "#4A4943"`, `FUENTE_FAMILIA = "Source Sans, sans-serif"`; sin cuadrícula ni eje Y, barras desde `0`, coma decimal y `fmt_cobertura` (evita redondear a `100,0 %` si existen faltantes).

## 4. Control de versiones en Git y migración a SHA-1
- **Qué se hizo:** Se auditó privacidad en salidas de notebooks y bitácora (`0` correos, `0` NIT, `0` códigos RNT), se verificó con `git check-ignore` la exclusión de `data/raw/`, `data/processed/` y `.venv/`, y se subió el proyecto a `https://github.com/M4ll4/turismo-medellin` en rama `main`.
- **Archivos cambiados:** `.git/` (reinicializado con `--object-format=sha1`).
- **Problemas resueltos:** El primer repositorio remoto en GitHub usaba `sha256`; se recreó en GitHub y se reinicializó localmente en `sha1` (`91d8296`) para garantizar compatibilidad estándar con herramientas y despliegue.

## 5. Dashboard interactivo en Streamlit tipo Power BI (`src/resumen.py`, `app/app.py`)
- **Qué se hizo:** Se creó `src/resumen.py` para exportar únicamente tablas agregadas sin datos personales ni códigos (`app/resumen.csv` de `8` filas × `10` cols y `app/resumen_subcategorias.csv` de `49` filas × `7` cols), se configuró `.streamlit/config.toml` y se desarrolló `app/app.py` reutilizando `src/estilo.py`.
- **Archivos cambiados:** `src/resumen.py`, `app/resumen.csv`, `app/resumen_subcategorias.csv`, `.streamlit/config.toml`, `app/app.py`, `src/estilo.py`, `AGENTS.md`.
- **Diseño y refinamientos clave:** Layout ancho; barra lateral verde oscuro (`#0E5A3E`) con navegación (`Resumen`, `Comparar ciudades`, `Calidad de datos`) y selector legible (texto oscuro sobre fondo claro) con opción `Todas las ciudades` (calculada desde totales, sin comparación "vs. otras" y todas en verde); tarjetas con franja `#E9DFC9`, fuente fuera de Plotly como pie de tarjeta, Plotly transparente (`rgba(0,0,0,0)`) con `theme=None` y fuente `Source Sans` (nativa de Streamlit); redacción sin `"·"`, `"más habitaciones que camas"` e `"Igual al resto"` cuando la diferencia es `0`.
- **Cifras y pruebas:** `AppTest` pasó `15/15` combinaciones (`3` vistas × `5` opciones) y `35` gráficas sin errores ni advertencias (`width="stretch"`). Medellín: `9.796` alojamientos, `90,7 %` registros, `51,7 %` camas, `8,5` camas promedio (`4,9` viv. vs. `43,2` est.). Total 4 ciudades: `40.556` alojamientos, `91,7 %` registros, `54,6 %` camas, `9,2` camas promedio.

## 6. Capturas, publicación en línea y documentación transparente (`README.md`, `PROMPTS.md`)
- **Qué se hizo:** Se añadieron parámetros URL opcionales (`?vista=...&ciudad=...`) en `app/app.py`, se ajustó la tabla de `Calidad de datos` para mostrar las 8 filas completas, se tomaron las 3 capturas en `assets/`, se completó `README.md` con hallazgos y enlace a la demo en vivo, se desplegó en Streamlit Community Cloud y se agregó `PROMPTS.md` con el registro transparente de interacciones con IA.
- **Archivos cambiados:** `app/app.py`, `assets/dashboard_resumen.png`, `assets/dashboard_comparar.png`, `assets/dashboard_calidad.png`, `README.md`, `PROMPTS.md`, `BITACORA.md`.
- **Publicación verificada:** Demo activa en `https://turismo-medellin-aqrma3jnttqyagevxlxw7k.streamlit.app` y repositorio actualizado en `https://github.com/M4ll4/turismo-medellin` (`fa1e38b`).
- **Siguiente paso:** Revisar el código y las cifras para entrevistas, probar la demo con terceros y completar la sección "About" en GitHub.

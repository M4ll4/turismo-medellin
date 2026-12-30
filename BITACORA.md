# Bitácora del proyecto

## 2026-12-30 — Verificación de limpieza, bitácora y revisión de las 4 ciudades
- **Qué se hizo:** Se confirmó el total de filas y valores únicos de `CATEGORIA` en `rnt_limpio.csv`, se agregó la regla de bitácora en `AGENTS.md`, se creó `BITACORA.md` y se revisó cómo aparecen escritas Medellín, Cartagena, Santa Marta y Bogotá.
- **Archivos cambiados:** `AGENTS.md` (editado), `BITACORA.md` (creado).
- **Cifras de verificación:** 132.466 filas totales; 20 categorías + 3 nulos sin tildes dañadas. Registros por ciudad principal: `BOGOTA D.C.` (16.049), `CARTAGENA` (13.352), `MEDELLIN` (12.624) y `SANTA MARTA` (10.585).
- **Problemas / hallazgos:** En `DEPARTAMENTO = 'BOGOTA'` aparecen 469 registros extra guardados por localidad (`USAQUEN`, `ENGATIVA`, `FONTIBON`, `SUBA`, `BOSA`, `USME`) en lugar de `BOGOTA D.C.`; también existe `CARTAGENA DEL CHAIRA` (15, en Caquetá), que no debe mezclarse con Cartagena.
- **Siguiente paso:** Decidir si incluimos las 469 localidades de Bogotá dentro de Bogotá y revisar `ESTADO_RNT` y `SUB_CATEGORIA` antes de calcular el peso de las viviendas turísticas.

## 2026-12-30 — Análisis comparativo con DuckDB en `notebooks/01_analisis.ipynb`
- **Qué se hizo:** Se creó y ejecutó `notebooks/01_analisis.ipynb` con 4 consultas SQL en DuckDB sobre `rnt_limpio.csv` filtrando las 4 ciudades por código y las 2 categorías de alojamiento.
- **Archivos cambiados:** `notebooks/01_analisis.ipynb` (creado y ejecutado), `BITACORA.md` (actualizado).
- **Cifras de verificación:** 40.556 registros de alojamiento (100% `ACTIVO`). Peso de `VIVIENDAS TURÍSTICAS` (% registros / % hab / % camas): Cartagena (92,24% / 50,06% / 59,71%), Santa Marta (91,96% / 57,80% / 58,77%), Bogotá (91,79% / 63,30% / 47,84%) y Medellín (90,70% / 41,89% / 51,73%).
- **Problemas / hallazgos:** 613 registros tienen capacidad nula (0 en cero), con 427 concentrados en Medellín (410 viviendas, 17 establecimientos); en Bogotá las viviendas suman más habitaciones (54.621) que camas (46.312), lo que sugiere posibles valores atípicos por revisar.
- **Siguiente paso:** Revisar valores atípicos (outliers) en habitaciones/camas (especialmente en Bogotá) y definir cómo tratar los nulos antes de hacer las gráficas.

## 2026-12-30 — Sospechosos (`habitaciones > camas`), escenarios y cobertura
- **Qué se hizo:** Se agregaron 3 bloques SQL en `notebooks/01_analisis.ipynb` para marcar registros sospechosos (`habitaciones > camas`) sin alterar datos, listar el top 10 extremo sin datos personales, recalcular el peso de viviendas con/sin sospechosos y medir la cobertura de capacidad.
- **Archivos cambiados:** `notebooks/01_analisis.ipynb` (editado y ejecutado), `BITACORA.md` (actualizado).
- **Cifras de verificación:** 769 sospechosos totales (Bogotá 331, Santa Marta 155, Medellín 143, Cartagena 140). Peso de viviendas en habitaciones (con todos -> sin sospechosos): Bogotá 63,30% -> 37,03% (-26,27 pp), Santa Marta 57,80% -> 49,44% (-8,36 pp), Cartagena 50,06% -> 45,07% (-4,99 pp), Medellín 41,89% -> 41,13% (-0,76 pp). En camas el cambio fue menor a 0,33 pp en todas las ciudades.
- **Problemas / hallazgos:** En Bogotá, 321 viviendas sospechosas inflaban el total en 36.344 habitaciones (con solo 582 camas). Medellín tiene la menor cobertura de capacidad en viviendas (95,39%, 410 nulos) frente a Cartagena (98,34%), Santa Marta (99,76%) y Bogotá (99,98%).
- **Siguiente paso:** Definir si las gráficas y el dashboard en Streamlit mostrarán ambos escenarios (o un filtro interactivo) y construir las primeras visualizaciones con Plotly.

## 2026-12-30 — Creación de 3 gráficas en Plotly (`notebooks/02_graficas.ipynb`)
- **Qué se hizo:** Se creó y ejecutó `notebooks/02_graficas.ipynb` con 3 visualizaciones interactivas en Plotly alimentadas desde `rnt_limpio.csv` con DuckDB, aplicando diseño limpio (paleta de 3 colores con Medellín resaltada, ejes desde 0, etiquetas a 1 decimal y fuente con fecha).
- **Archivos cambiados:** `notebooks/02_graficas.ipynb` (creado y ejecutado con salidas embebidas), `BITACORA.md` (actualizado).
- **Cifras de verificación:** Gráfica 1 (% registros / % camas): Cartagena 92,2% / 59,7%, Santa Marta 92,0% / 58,8%, Medellín 90,7% / 51,7%, Bogotá 91,8% / 47,8%. Gráfica 2 (% hab. con / sin inconsistentes): Santa Marta 57,8% / 49,4%, Cartagena 50,1% / 45,1%, Medellín 41,9% / 41,1%, Bogotá 63,3% / 37,0%. Gráfica 3 (cobertura viviendas): Bogotá 100,0%, Santa Marta 99,8%, Cartagena 98,3%, Medellín 95,4%.
- **Problemas / hallazgos:** Ninguno; las 4 celdas ejecutaron sin errores y las 3 gráficas quedaron guardadas en el notebook.
- **Siguiente paso:** Revisar las gráficas en el notebook y, con aprobación, construir el dashboard interactivo en `app/` con Streamlit.

## 2026-12-30 — Instalación de `nbformat` para renderizar Plotly en notebooks
- **Qué se hizo:** Se instaló `nbformat` (`5.11.1`) en `.venv` y se agregó a `requirements.txt` para resolver el error de renderizado de `fig.show()` en VS Code / Jupyter.
- **Archivos cambiados:** `requirements.txt` (editado), `BITACORA.md` (actualizado).
- **Cifras de verificación:** `nbformat 5.11.1` instalado correctamente (cumple requisito `>= 4.2.0`).
- **Problemas / hallazgos:** `plotly` requiere `nbformat>=4.2.0` para mostrar gráficas interactivas dentro de notebooks; no venía instalado en el entorno inicial.
- **Siguiente paso:** Reiniciar el kernel en `notebooks/02_graficas.ipynb` y volver a ejecutar las celdas para visualizar las 3 gráficas.

## 2026-12-30 — Ajustes de diseño y narrativa en `notebooks/02_graficas.ipynb`
- **Qué se hizo:** Se actualizó `notebooks/02_graficas.ipynb` con orden fijo de ciudades (Medellín, Bogotá, Cartagena, Santa Marta), solo 2 colores de serie (gris y azul oscuro), resalte de Medellín con fondo suave y negrita, leyenda debajo del subtítulo sin superposiciones, títulos narrativos, coma decimal en todas las cifras y reemplazo de la 3.ª gráfica por una nota de texto de cobertura.
- **Archivos cambiados:** `notebooks/02_graficas.ipynb` (editado y ejecutado), `BITACORA.md` (actualizado).
- **Cifras de verificación:** Gráfica 1 (% reg. / % camas): Medellín 90,7 % / 51,7 %, Bogotá 91,8 % / 47,8 %, Cartagena 92,2 % / 59,7 %, Santa Marta 92,0 % / 58,8 %. Gráfica 2 (% hab. con / sin inconsistentes): Medellín 41,9 % / 41,1 %, Bogotá 63,3 % / 37,0 %, Cartagena 50,1 % / 45,1 %, Santa Marta 57,8 % / 49,4 %. Cobertura viviendas: Medellín 95,4 %, Bogotá 100,0 %, Cartagena 98,3 %, Santa Marta 99,8 %.
- **Problemas / hallazgos:** Ninguno; las 4 celdas ejecutaron sin errores.
- **Siguiente paso:** Revisar el resultado visual en el notebook y decidir si pasamos al dashboard en Streamlit (`app/`) o a la configuración de Git.

## 2026-12-30 — Rediseño minimalista y módulo reutilizable `src/estilo.py`
- **Qué se hizo:** Se creó `src/estilo.py` con el estilo minimalista oficial (fondo `#F6F1E7`, texto `#2B2B28`, sin cuadrícula ni eje Y, barras desde 0, paleta `#D3CEC4`/`#77736B` y Medellín `#8FD0AE`/`#127A55`, leyenda neutra y coma decimal), se registró en `AGENTS.md` y se rediseñó y ejecutó `notebooks/02_graficas.ipynb`.
- **Archivos cambiados:** `src/estilo.py` (creado), `AGENTS.md` (editado), `notebooks/02_graficas.ipynb` (editado y ejecutado), `BITACORA.md` (actualizado).
- **Cifras de verificación:** 2 gráficas con títulos cortos ("90 % de registros, muchas menos camas" y "Bogotá cambia al depurar") y 1 nota de cobertura en orden fijo (Medellín, Bogotá, Cartagena, Santa Marta). Cifras verificadas sin cambios respecto al paso anterior.
- **Problemas / hallazgos:** Se usaron trazas auxiliares en la leyenda para garantizar tonos neutros (`#D3CEC4` y `#77736B`) en lugar del verde de Medellín.
- **Siguiente paso:** Revisar el nuevo diseño en `notebooks/02_graficas.ipynb` y, con aprobación, reutilizar `src/estilo.py` en el dashboard de Streamlit (`app/`).

## 2026-12-30 — Ajuste de títulos, color por intención y `.gitignore`
- **Qué se hizo:** Se actualizaron los títulos y colores de `notebooks/02_graficas.ipynb` y `src/estilo.py` (Gráfica 1 con foco en Medellín; Gráfica 2 con `#77736B` para "Todos los registros" y `#127A55` para "Sin inconsistentes" en las 4 ciudades), se alineó el título con margen izquierdo igual a la leyenda (`xref="paper"`, `margin.l=48`), se registró la regla de color en `AGENTS.md` y se añadió `data/processed/` a `.gitignore`.
- **Archivos cambiados:** `src/estilo.py`, `notebooks/02_graficas.ipynb` (ejecutado), `AGENTS.md`, `.gitignore`, `BITACORA.md`.
- **Cifras de verificación:** Títulos y series validados sin cambios en datos (Gráfica 1: Medellín 90,7 % / 51,7 %; Gráfica 2: Bogotá 63,3 % -> 37,0 %). `title.xref='paper'` y `x=0.0` alineados con `legend.x=0.0`.
- **Problemas / hallazgos:** Ninguno; las 4 celdas del notebook ejecutaron sin errores.
- **Siguiente paso:** Revisar el ajuste en `notebooks/02_graficas.ipynb` y, con aprobación, construir el dashboard en `app/` con Streamlit o inicializar Git.

## 2026-12-30 — Regla de color con parámetro `resaltar` en `src/estilo.py`
- **Qué se hizo:** Se reemplazó la regla de color en `AGENTS.md` y se simplificó `src/estilo.py` con el parámetro `resaltar`: si recibe una ciudad, esa ciudad va en verdes (`#8FD0AE`/`#127A55`) y el resto y la leyenda en grises (`#D3CEC4`/`#77736B`); si es `None`, todas las ciudades y la leyenda van en verdes. Se aplicó en `notebooks/02_graficas.ipynb` (`resaltar="Medellín"` en Gráfica 1 y `resaltar=None` en Gráfica 2) y se ejecutó el notebook.
- **Archivos cambiados:** `AGENTS.md`, `src/estilo.py`, `notebooks/02_graficas.ipynb` (ejecutado), `BITACORA.md`.
- **Cifras de verificación:** Gráfica 1 (`resaltar="Medellín"`): leyenda en `#D3CEC4`/`#77736B`; Gráfica 2 (`resaltar=None`): todas las barras y leyenda en `#8FD0AE`/`#127A55`. Cifras sin cambios.
- **Problemas / hallazgos:** Ninguno; las 4 celdas del notebook ejecutaron sin errores.
- **Siguiente paso:** Revisar el resultado visual y, con aprobación, construir el dashboard en Streamlit (`app/`) o inicializar Git.

## 2026-12-30 — Preparación del primer commit y auditoría de privacidad
- **Qué se hizo:** Se verificó `.gitignore` con `git check-ignore`, se auditaron las salidas de `01_analisis.ipynb` y `02_graficas.ipynb` confirmando ausencia de datos personales y códigos RNT, y se inicializó el repositorio Git en rama `main` (sin hacer commit ni push aún).
- **Archivos cambiados:** `.git/` (inicializado), `BITACORA.md` (actualizado).
- **Cifras de verificación:** 9 archivos listos para subir; `data/raw/`, `data/processed/` y `.venv/` confirmados como ignorados; 0 correos, 0 NIT, 0 códigos RNT en salidas de notebooks.
- **Problemas / hallazgos:** Ninguno.
- **Siguiente paso:** Esperar aprobación del usuario para ejecutar el primer `git commit` y el `git push` a `https://github.com/M4ll4/turismo-medellin`.

## 2026-12-30 — Primer commit y push a GitHub (`main`)
- **Qué se hizo:** Se auditó privacidad en los notebooks y `BITACORA.md` (0 hallazgos sensibles), se configuró la identidad de Git del repositorio, se creó el commit `"Limpieza, análisis y gráficas iniciales"` y se subió la rama `main` a `https://github.com/M4ll4/turismo-medellin`.
- **Archivos cambiados:** 9 archivos subidos en el commit `0294c35` (`.gitignore`, `AGENTS.md`, `BITACORA.md`, `README.md`, `requirements.txt`, `notebooks/01_analisis.ipynb`, `notebooks/02_graficas.ipynb`, `src/estilo.py`, `src/limpieza.py`); `BITACORA.md` actualizada localmente.
- **Cifras de verificación:** 0 datos personales/códigos RNT detectados; 9 archivos, 3.352 líneas subidas; `data/raw/`, `data/processed/` y `.venv/` excluidos.
- **Problemas / hallazgos:** El repositorio remoto en GitHub usaba formato `sha256` mientras Git local inició en `sha1`; se reinicializó localmente con `--object-format=sha256` y el `push` funcionó a la primera.
- **Siguiente paso:** Construir el dashboard interactivo en Streamlit dentro de `app/` reutilizando `src/estilo.py`.

## 2026-12-30 — Migración del repositorio a formato SHA-1
- **Qué se hizo:** Se recreó el repositorio en GitHub con formato estándar SHA-1 para asegurar máxima compatibilidad con herramientas y despliegue, se eliminó únicamente la carpeta `.git` local, se reinicializó con `--object-format=sha1`, se creó el commit inicial y se subió a `main`.
- **Archivos cambiados:** `.git/` (reinicializado en SHA-1), `BITACORA.md` (actualizado).
- **Cifras de verificación:** Formato confirmado `sha1`; mismos 9 archivos rastreados (`data/raw/`, `data/processed/` y `.venv/` excluidos).
- **Problemas / hallazgos:** Ninguno; cambio preventivo para evitar incompatibilidades futuras con repositorios SHA-256.
- **Siguiente paso:** Construir el dashboard interactivo en Streamlit dentro de `app/` reutilizando `src/estilo.py`.

## 2026-12-30 — Creación del dashboard minimalista en Streamlit (`app/`)
- **Qué se hizo:** Se creó `src/resumen.py` para generar la tabla agregada `app/resumen.csv` (8 filas por ciudad y categoría, sin filas individuales ni códigos), se configuró el tema en `.streamlit/config.toml`, se construyó `app/app.py` reutilizando `src/estilo.py` y se ejecutó en local (`http://localhost:8501`).
- **Archivos cambiados:** `src/resumen.py`, `app/resumen.csv`, `.streamlit/config.toml`, `app/app.py`, `BITACORA.md`.
- **Cifras de verificación:** `app/resumen.csv` con 8 filas y 10 columnas agregadas (40.556 registros totales). Tarjetas de Medellín: 9.796 alojamientos, 90,7 % en registros y 51,7 % en camas. Nota de calidad: 613 sin capacidad y 769 inconsistentes (`habitaciones > camas`).
- **Problemas / hallazgos:** Ninguno; el dashboard carga solo `app/resumen.csv` sin depender de `data/raw/` ni `data/processed/`.
- **Siguiente paso:** Revisar el dashboard en el navegador y, con aprobación, hacer commit y push para publicarlo.

## 2026-12-30 — Rediseño del dashboard tipo Power BI y respaldo local
- **Qué se hizo:** Se verificó SHA-1 y remoto `M4ll4/turismo-medellin`, se creó el commit de respaldo local `f179bcb` (sin push), se extendió `src/resumen.py` (agregando `app/resumen_subcategorias.csv`) y `src/estilo.py` (dona, subcategorías, camas promedio y `fmt_cobertura`), y se rediseñó `app/app.py` con layout ancho, barra lateral verde oscuro, 3 vistas (`Resumen`, `Comparar ciudades`, `Calidad de datos`), selector de ciudad y tarjetas con sombra suave.
- **Archivos cambiados:** `src/resumen.py`, `app/resumen.csv`, `app/resumen_subcategorias.csv`, `src/estilo.py`, `.streamlit/config.toml`, `app/app.py`, `BITACORA.md`.
- **Cifras de verificación:** Medellín intacta: 9.796 alojamientos, 90,7 % en registros, 51,7 % en camas y 8,5 camas promedio (4,9 viviendas vs. 43,2 establecimientos). Bogotá corregida: cobertura en viviendas 99,98 % (con 2 sin dato, ya no 100,0 %). `AppTest` pasó sin errores en las 3 vistas y 4 ciudades.
- **Problemas / hallazgos:** Se reemplazó `use_container_width=True` por `width="stretch"` para eliminar avisos de deprecación de Streamlit 1.69; app corriendo en `http://localhost:8501`.
- **Siguiente paso:** Revisar visualmente el dashboard en el navegador y decidir si se aprueba para hacer commit y push.

## 2026-12-30 — Ajustes visuales, "Todas las ciudades" y contraste en el dashboard
- **Qué se hizo:** Se creó respaldo local `04b9af7` (sin push), se añadió `CREMA_TITULO = "#E9DFC9"` y `TEXTO_SECUNDARIO = "#4A4943"` en `src/estilo.py` y `AGENTS.md`, y se actualizó `app/app.py`: selector con texto oscuro sobre fondo claro, opción `"Todas las ciudades"` en las 3 vistas (calculada desde totales, sin "vs. otras" y todas en verde), títulos en franja `#E9DFC9`, fuentes fuera de Plotly como pie de tarjeta, escala ~20 % más compacta y `"Igual al resto"` cuando la diferencia es cero.
- **Archivos cambiados:** `src/estilo.py`, `AGENTS.md`, `app/app.py`, `BITACORA.md`.
- **Cifras de verificación:** `"Todas las ciudades"`: 40.556 alojamientos, 91,7 % registros, 54,6 % camas, 9,2 camas promedio. Medellín intacta: 9.796, 90,7 % y 51,7 %. `AppTest` pasó 15/15 combinaciones (3 vistas × 5 opciones), 0 ocurrencias de `-0,0`, `"Igual al resto"` verificado y 0 fuentes dentro de Plotly.
- **Problemas / hallazgos:** Ninguno; servidor reiniciado en `http://localhost:8501`.
- **Siguiente paso:** Revisar el dashboard al 100 % de zoom en el navegador y aprobar para commit final y push.

## 2026-12-30 — Fondo `#FAF8F3`, Plotly transparente, fuente `Source Sans` y redacción natural
- **Qué se hizo:** Se creó respaldo local `a179b21` (sin push), se cambió el fondo general a `#FAF8F3` manteniendo `#E9DFC9` en las franjas de títulos (`src/estilo.py`, `.streamlit/config.toml`, `AGENTS.md`), se unificó la tipografía `Source Sans, sans-serif` (la misma que carga Streamlit) con `theme=None` y fondo transparente (`rgba(0,0,0,0)`) en todas las gráficas Plotly, se redujo la escala otro ~10 % cuidando legibilidad, se eliminó `"·"` de toda la interfaz y se reemplazó `"habitaciones > camas"` por `"más habitaciones que camas"`.
- **Archivos cambiados:** `src/estilo.py`, `.streamlit/config.toml`, `app/app.py`, `AGENTS.md`, `BITACORA.md`.
- **Cifras de verificación:** `AppTest` pasó 15/15 combinaciones (3 vistas × 5 opciones) y 35 gráficas verificadas: 0 ocurrencias de `"·"`, 0 de `"habitaciones > camas"`, 100 % con fondo transparente y fuente `Source Sans, sans-serif` aplicada; Medellín 9.796 / 90,7 % / 51,7 % y Todas 40.556 / 91,7 % / 54,6 %.
- **Problemas / hallazgos:** Se comprobó en el CSS estático de Streamlit que su fuente nativa es `Source Sans` (`SourceSansVF-Upright`) y se fijó `theme=None` en `st.plotly_chart` para que Streamlit no sobreescriba la fuente ni el fondo transparente.
- **Siguiente paso:** Revisar el dashboard en `http://localhost:8501` y aprobar para commit final y push a GitHub.

## 2026-12-30 — Capturas del dashboard, README de portafolio y publicación en GitHub
- **Qué se hizo:** Se añadió soporte de parámetros URL en `app/app.py` (manteniendo `Resumen` y `Medellín` por defecto), se ajustó el ancho/altura de la tabla de `Calidad de datos` para mostrar las 8 filas sin recorte, se capturaron las 3 vistas en `assets/`, se redactó `README.md` con capturas y hallazgos verificados, y se hizo commit y push a `main`.
- **Archivos cambiados:** `app/app.py`, `assets/dashboard_resumen.png`, `assets/dashboard_comparar.png`, `assets/dashboard_calidad.png`, `README.md`, `BITACORA.md`.
- **Cifras de verificación:** 0 datos personales ni códigos RNT en archivos rastreados; `data/raw/`, `data/processed/` y `.venv/` excluidos; Medellín 9.796 / 90,7 % / 51,7 % y Total 4 ciudades 40.556 / 91,7 % / 54,6 %.
- **Problemas / hallazgos:** El despliegue en Streamlit Community Cloud requiere iniciar sesión con GitHub (`M4ll4`) en `share.streamlit.io` y pegar luego la URL pública en `README.md`.
- **Siguiente paso:** Activar la demo en `https://share.streamlit.io` apuntando a `app/app.py` y agregar la URL pública al `README.md`.

## 2026-12-30 — Demo en línea publicada y enlace agregado a `README.md`
- **Qué se hizo:** Se actualizó `README.md` con el enlace público de la demo desplegada en Streamlit Community Cloud (`https://turismo-medellin-aqrma3jnttqyagevxlxw7k.streamlit.app`), se creó el commit final y se hizo `push` a `main`.
- **Archivos cambiados:** `README.md`, `BITACORA.md`.
- **Cifras de verificación:** Repositorio sincronizado con `origin/main` en formato SHA-1; `data/raw/`, `data/processed/` y `.venv/` excluidos; 0 datos personales en el repositorio.
- **Problemas / hallazgos:** Ninguno; la demo en línea quedó activa y accesible públicamente.
- **Siguiente paso:** Compartir el repositorio y la demo en el portafolio / hoja de vida y LinkedIn.

## 2026-12-30 — Documentación transparente de uso de IA (`PROMPTS.md`)
- **Qué se hizo:** Se creó `PROMPTS.md` conservando la bitácora original de interacciones con IA (manteniendo la voz real del autor y la división de roles), se enlazó desde `README.md` y se subió a `main` en GitHub.
- **Archivos cambiados:** `PROMPTS.md` (creado), `README.md` (editado), `BITACORA.md` (actualizado).
- **Cifras de verificación:** 14 hitos documentados, 0 datos personales incluidos; repositorio sincronizado con `origin/main`.
- **Problemas / hallazgos:** Ninguno.
- **Siguiente paso:** Revisar el código y las cifras para dominarlos en entrevista, probar la demo con terceros y completar la sección "About" en GitHub.

# Viviendas turísticas en Colombia: foco en Medellín (RNT 2026)

Proyecto de portafolio de análisis de datos sobre la oferta de alojamiento turístico registrado en Colombia a partir del **Registro Nacional de Turismo (RNT)**, con corte de **diciembre de 2026**.

> **Pregunta principal:** ¿Qué tanto pesan las viviendas turísticas en la oferta de alojamiento de **Medellín** frente a **Bogotá**, **Cartagena** y **Santa Marta**?

---

## Demo interactiva en línea

- **Abrir dashboard en vivo:** [https://turismo-medellin-aqrma3jnttqyagevxlxw7k.streamlit.app](https://turismo-medellin-aqrma3jnttqyagevxlxw7k.streamlit.app)

### Vista general del dashboard

![Resumen del dashboard enfocado en Medellín](assets/dashboard_resumen.png)

### Comparación de las 4 ciudades

![Comparación de las 4 ciudades con todas en verde](assets/dashboard_comparar.png)

### Calidad de datos y depuración de inconsistencias

![Calidad de datos en las 4 ciudades](assets/dashboard_calidad.png)

---

## Hallazgos principales (datos verificados)

Sobre **40.556 registros activos** de alojamiento (`VIVIENDAS TURÍSTICAS` y `ESTABLECIMIENTOS DE ALOJAMIENTO TURÍSTICO`) en las 4 ciudades:

1. **Más del 90 % de los registros son viviendas turísticas, pero su peso en camas es mucho menor:**
   - **Medellín:** `9.796` alojamientos (`8.885` viviendas y `911` establecimientos). Las viviendas son el **90,7 %** de los registros, pero representan el **51,7 %** de las camas reportadas (`4,9` camas por vivienda frente a `43,2` por establecimiento).
   - **Consolidado 4 ciudades:** `40.556` alojamientos, **91,7 %** de registros en viviendas y **54,6 %** de camas (`5,5` camas por vivienda frente a `49,7` por establecimiento).
2. **Al depurar registros inconsistentes (más habitaciones que camas), el mapa de habitaciones cambia drásticamente en Bogotá:**
   - Se marcaron **769 registros** con más habitaciones que camas (sin borrar ni alterar los datos originales).
   - Solo `321` viviendas inconsistentes en Bogotá concentraban `36.344` habitaciones con `582` camas; al excluirlos, el peso de las viviendas en habitaciones en Bogotá cae de **63,3 % a 37,0 %** (`-26,3 pp`), mientras el porcentaje en camas varía menos de `0,33 pp` en las 4 ciudades.
3. **Transparencia en cobertura de capacidad reportada (viviendas turísticas):**
   - **Medellín:** `95,4 %` (`410` sin dato de `8.885`)
   - **Cartagena:** `98,3 %` (`160` sin dato de `9.631`)
   - **Santa Marta:** `99,8 %` (`20` sin dato de `8.503`)
   - **Bogotá:** `99,98 %` (`2` sin dato de `10.164`)

| Ciudad | Alojamientos | Viviendas | Establecimientos | % viv. registros | % viv. camas | Camas prom. viv. | Camas prom. est. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Medellín** | 9.796 | 8.885 | 911 | 90,7 % | 51,7 % | 4,9 | 43,2 |
| **Bogotá** | 11.073 | 10.164 | 909 | 91,8 % | 47,8 % | 4,6 | 55,6 |
| **Cartagena** | 10.441 | 9.631 | 810 | 92,2 % | 59,7 % | 6,0 | 47,2 |
| **Santa Marta** | 9.246 | 8.503 | 743 | 92,0 % | 58,8 % | 6,6 | 53,1 |
| **Total 4 ciudades** | **40.556** | **37.183** | **3.373** | **91,7 %** | **54,6 %** | **5,5** | **49,7** |

---

## Stack tecnológico

- **Python** (entorno virtual `.venv`)
- **pandas** y **DuckDB** para limpieza, consultas SQL y agregación
- **Plotly** para visualizaciones con estilo editorial reutilizable (`src/estilo.py`)
- **Streamlit** para el dashboard interactivo (`app/app.py`)
- **Git / GitHub** para control de versiones

## Estructura del proyecto

```text
turismo-medellin/
├── .streamlit/
│   └── config.toml                # Tema visual del dashboard (#FAF8F3 y #127A55)
├── app/
│   ├── app.py                     # Dashboard interactivo en Streamlit
│   ├── resumen.csv                # Totales agregados por ciudad y categoría (8 filas)
│   └── resumen_subcategorias.csv  # Totales agregados por subcategoría (49 filas)
├── assets/                        # Capturas del dashboard para el README
├── data/
│   ├── raw/                       # CSV original del RNT (excluido en .gitignore)
│   └── processed/                 # CSV limpio local (excluido en .gitignore)
├── notebooks/
│   ├── 01_analisis.ipynb          # Consultas SQL con DuckDB, inconsistencias y cobertura
│   └── 02_graficas.ipynb          # Visualizaciones en Plotly con src/estilo.py
├── src/
│   ├── limpieza.py                # Reparación de tildes, conversión numérica y anonimización
│   ├── resumen.py                 # Generación de tablas agregadas para app/
│   └── estilo.py                  # Paleta, tipografía Source Sans y funciones de gráficas
├── BITACORA.md                    # Registro técnico cronológico y verificaciones
├── PROMPTS.md                     # Bitácora transparente de interacciones con IA
├── requirements.txt               # Dependencias del proyecto
└── README.md
```

## Privacidad, trazabilidad y uso transparente de IA

- El archivo fuente del RNT (`132.466` filas) contiene campos personales (NIT, razón social, direcciones, teléfonos y correos), por lo que **`data/raw/` y `data/processed/` están excluidos del repositorio** mediante `.gitignore`.
- El dashboard lee únicamente `app/resumen.csv` y `app/resumen_subcategorias.csv`, que contienen **solo totales agregados** por ciudad, categoría y subcategoría (sin filas individuales, códigos RNT ni datos personales).
- Todo el proceso está documentado de forma transparente: las decisiones técnicas y verificaciones numéricas están en [BITACORA.md](BITACORA.md), y el flujo real de trabajo humano + IA (quién hizo qué y qué decisiones dirigí) está en [PROMPTS.md](PROMPTS.md).

## Cómo ejecutar el dashboard en local (Windows)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app/app.py
```

Si cuentas con el CSV original en `data/raw/`, puedes regenerar todo el flujo desde cero:

```powershell
python src/limpieza.py
python src/resumen.py
streamlit run app/app.py
```

---

**Fuente de datos:** Registro Nacional de Turismo (RNT), corte de diciembre de 2026.

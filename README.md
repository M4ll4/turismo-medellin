# Oferta Turística en Colombia: Foco en Medellín (RNT 2026)

Proyecto de portafolio de análisis de datos sobre la oferta de alojamiento turístico en Colombia a partir del **Registro Nacional de Turismo (RNT)** (corte de diciembre de 2026).

## Pregunta de negocio
> **¿Qué tanto pesan las viviendas turísticas en la oferta de alojamiento de Medellín frente a Cartagena, Santa Marta y Bogotá?**

## Stack tecnológico
- **Python** (entorno virtual `.venv`)
- **pandas** y **DuckDB** para limpieza, transformación y consultas analíticas
- **Plotly** para visualizaciones interactivas
- **Streamlit** para el dashboard interactivo
- **Git** para control de versiones

## Estructura del proyecto
```text
turismo-medellin/
├── app/              # Aplicación interactiva en Streamlit
├── data/
│   ├── raw/          # Datos originales (no versionados en Git, solo lectura)
│   └── processed/    # Datos limpios y listos para análisis
├── notebooks/        # Notebooks de exploración y análisis
├── src/              # Scripts reutilizables de limpieza y procesamiento
├── AGENTS.md         # Contexto y reglas de trabajo del proyecto
├── requirements.txt  # Dependencias de Python
└── README.md         # Documentación principal
```

## Cómo configurar el entorno (Windows)
1. Crear y activar el entorno virtual:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. Instalar las dependencias:
   ```powershell
   pip install -r requirements.txt
   ```

## Privacidad de los datos
El archivo fuente del RNT incluye campos con datos personales, por lo que `data/raw/` está excluido del repositorio mediante `.gitignore` y el análisis trabaja únicamente con información agregada y campos no personales.

## Estado actual
- [x] Estructura inicial del proyecto y entorno virtual
- [ ] Exploración inicial y limpieza de datos
- [ ] Análisis comparativo (Medellín vs. Cartagena, Santa Marta y Bogotá)
- [ ] Dashboard interactivo en Streamlit

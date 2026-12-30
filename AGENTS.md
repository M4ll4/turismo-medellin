# Contexto e instrucciones del proyecto

## Perfil y estilo de comunicación
- Soy estudiante de Ingeniería Informática, próximo a graduarme.
- Este es mi primer proyecto de portafolio para postularme a un puesto de **analista de datos junior**.
- Es la primera vez que uso un agente de IA: **explica siempre en español y en palabras sencillas**, evitando jerga innecesaria o explicando brevemente cada concepto técnico nuevo.

## Proyecto
- **Tema:** Oferta turística en Colombia con foco en Medellín, usando el **Registro Nacional de Turismo (RNT)** (foto de diciembre de 2026).
- **Pregunta principal:** ¿Qué tanto pesan las viviendas turísticas en la oferta de alojamiento de Medellín frente a Cartagena, Santa Marta y Bogotá?

## Stack tecnológico
- **Sistema operativo:** Windows
- **Lenguaje y entorno:** Python con entorno virtual `.venv`
- **Librerías principales:** `pandas`, `DuckDB`, `Plotly`, `Streamlit`
- **Control de versiones:** Git

## Estilo visual reutilizable
- El estilo minimalista de las gráficas está centralizado en `src/estilo.py` (reutilizar en notebooks y en `app/`):
  - **Regla de color (`resaltar`):**
    - Si `resaltar` tiene una ciudad: esa ciudad va en verdes (`#8FD0AE` y `#127A55`) y el resto en grises (`#D3CEC4` y `#77736B`); la leyenda coincide con los grises (`#D3CEC4` y `#77736B`).
    - Si `resaltar` es `None`: todas las ciudades van en verdes (`#8FD0AE` y `#127A55`) y la leyenda coincide con los verdes (`#8FD0AE` y `#127A55`).
  - Fondo general `#FAF8F3`, tarjetas `#FFFFFF`, franja de título de tarjeta `#E9DFC9` (`CREMA_TITULO`), texto principal `#2B2B28`, textos secundarios/leyendas/fuentes `#4A4943` (`TEXTO_SECUNDARIO`).
  - Tipografía unificada en app y gráficas Plotly: `Source Sans, sans-serif` (`FUENTE_FAMILIA`), con fondo de Plotly transparente (`rgba(0,0,0,0)`) y `theme=None` en `st.plotly_chart` para respetar las esquinas redondeadas de cada tarjeta.
  - Sin cuadrícula ni eje Y visible, barras desde 0 con valor encima y coma decimal.
  - Orden fijo de ciudades: Medellín, Bogotá, Cartagena, Santa Marta.
  - En el dashboard, los títulos de tarjeta van en su franja `#E9DFC9` y la fuente (`RNT, diciembre de 2026`) va fuera de Plotly como pie de tarjeta para evitar solapamientos.
  - En textos visibles no usar el separador `"·"` (redactar frases naturales) y usar siempre `"más habitaciones que camas"` en lugar de `"habitaciones > camas"`.
  - Si una diferencia frente a otras ciudades es cero, mostrar `"Igual al resto"` (nunca `"-0,0"`).
  - En cobertura, nunca redondear a `100,0 %` si existen registros sin dato (`fmt_cobertura`).

## Sobre los datos
- El archivo CSV original se encuentra en `data/raw/`.
- Tiene **132.466 filas**.
- Problemas conocidos detectados inicialmente:
  - Tildes y caracteres especiales dañados (encoding).
  - Números con coma como separador de miles.
  - 915 filas sin información de capacidad ni empleados.
- **Privacidad:** Contiene datos personales. **Nunca muestres datos personales en pantalla**, en salidas de consola, en notebooks ni en el dashboard.

## Reglas estrictas de trabajo
1. **No modifiques `data/raw/`.** Los datos crudos son de solo lectura; cualquier versión limpia debe guardarse en `data/processed/`.
2. **Trabaja en pasos pequeños y espera mi aprobación entre cada uno.** No avances a la siguiente fase sin confirmación explícita.
3. **No inventes datos ni conclusiones.** Toda cifra, hallazgo o interpretación debe salir directamente del análisis verificable de los datos.
4. **Protege la privacidad.** No imprimas filas crudas ni columnas con datos personales (nombres propios, correos, teléfonos, direcciones personales, documentos de identidad, etc.).
5. **Actualiza `BITACORA.md` al final de cada tarea.** Agrega una entrada breve de **máximo 10 líneas** indicando: qué se hizo, archivos cambiados, cifras de verificación, problemas encontrados y siguiente paso. Nunca incluyas datos personales.

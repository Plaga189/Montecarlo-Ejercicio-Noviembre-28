# Modelo Monte Carlo básico

Aplicación didáctica en Python y Streamlit para proyectar una variable mediante simulación Monte Carlo.

## Entradas
- Base de datos Excel (`.xlsx`, `.xls`) o CSV.
- Columna numérica a proyectar.
- Función de probabilidad: normal, lognormal, exponencial, triangular o uniforme.
- Intervalo de confianza: 1% a 99.9%.
- Iteraciones: 500 a 50,000.

## Resultados
- Valor esperado.
- Desviación estándar.
- Percentil superior correspondiente al intervalo de confianza (equivalente VaR).
- Histograma.

## Ejecución local
Se recomienda Python 3.10 o posterior.

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Publicación en GitHub y Streamlit Community Cloud
1. Crea un repositorio en GitHub y sube `app.py`, `requirements.txt` y `README.md`.
2. En Streamlit Community Cloud, conecta GitHub.
3. Selecciona el repositorio y define `app.py` como archivo principal.

## Consideraciones metodológicas
- Los parámetros se estiman a partir de la columna seleccionada.
- Normal: media y desviación estándar muestral.
- Lognormal: requiere observaciones estrictamente positivas.
- Exponencial: requiere observaciones no negativas.
- Triangular: la moda se estima con el punto medio del intervalo de mayor frecuencia de un histograma.
- Uniforme: utiliza el mínimo y el máximo observados.
- El percentil superior se presenta como equivalente VaR según el prompt; su interpretación depende de si la variable representa pérdidas, rendimientos u otra magnitud.
- Es un modelo didáctico; los resultados dependen de la calidad y cantidad de datos.

## Alcance
Se limita a los controles y resultados descritos en el prompt. No incorpora pronósticos adicionales, análisis de sensibilidad ni exportación de resultados.

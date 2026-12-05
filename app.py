import numpy as np
import pandas as pd
import scipy.stats as stats
import streamlit as st
import matplotlib.pyplot as plt

st.set_page_config(page_title="Modelo Monte Carlo", page_icon="📊", layout="wide")
st.markdown("""
<style>
.stApp {background:#000;color:#fff}
[data-testid="stSidebar"] {background:#101010}
html, body, [class*="css"], h1, h2, h3, p, label, span {color:#fff !important}
[data-testid="stFileUploader"] section {background:#181818;border:1px solid #555}
</style>
""", unsafe_allow_html=True)

st.title("Modelo Monte Carlo")
st.caption("Modelo básico para proyectar una variable con fines didácticos.")

with st.sidebar:
    st.header("Controles")
    archivo = st.file_uploader("Carga una base de datos", type=["xlsx", "xls", "csv"])
    distribucion = st.selectbox("Función de probabilidad",
        ["Normal", "Lognormal", "Exponencial", "Triangular", "Uniforme"])
    confianza = st.slider("Intervalo de confianza (%)", 1.0, 99.9, 95.0, 0.1)
    iteraciones = st.number_input("Número de iteraciones", 500, 50000, 10000, 500)

if archivo is None:
    st.info("Carga un archivo Excel o CSV desde el panel lateral para comenzar.")
    st.stop()

try:
    if archivo.name.lower().endswith(".csv"):
        try:
            datos = pd.read_csv(archivo)
        except UnicodeDecodeError:
            archivo.seek(0)
            datos = pd.read_csv(archivo, encoding="latin-1")
    else:
        datos = pd.read_excel(archivo)
except Exception as e:
    st.error(f"No fue posible leer el archivo: {e}")
    st.stop()

columnas = datos.select_dtypes(include="number").columns.tolist()
if not columnas:
    st.error("El archivo no contiene columnas numéricas.")
    st.stop()

variable = st.sidebar.selectbox("Variable que se proyectará", columnas)
serie = pd.to_numeric(datos[variable], errors="coerce").replace([np.inf, -np.inf], np.nan).dropna()
x = serie.to_numpy(dtype=float)
if len(x) < 2:
    st.error("La variable debe contener al menos dos observaciones numéricas válidas.")
    st.stop()

rng = np.random.default_rng()
n = int(iteraciones)

try:
    if distribucion == "Normal":
        media, desv = float(np.mean(x)), float(np.std(x, ddof=1))
        if desv <= 0:
            raise ValueError("La desviación estándar debe ser mayor que cero.")
        simulacion = rng.normal(media, desv, n)

    elif distribucion == "Lognormal":
        if np.any(x <= 0):
            raise ValueError("La distribución lognormal requiere datos estrictamente positivos.")
        forma, loc, escala = stats.lognorm.fit(x, floc=0)
        simulacion = stats.lognorm.rvs(forma, loc=loc, scale=escala, size=n, random_state=rng)

    elif distribucion == "Exponencial":
        if np.any(x < 0):
            raise ValueError("La distribución exponencial requiere datos no negativos.")
        loc, escala = stats.expon.fit(x, floc=0)
        if escala <= 0:
            raise ValueError("No se pudo estimar un parámetro exponencial válido.")
        simulacion = stats.expon.rvs(loc=loc, scale=escala, size=n, random_state=rng)

    elif distribucion == "Triangular":
        minimo, maximo = float(np.min(x)), float(np.max(x))
        if minimo == maximo:
            raise ValueError("La distribución triangular requiere valores distintos.")
        frecuencias, bordes = np.histogram(x, bins="auto")
        i = int(np.argmax(frecuencias))
        moda = float((bordes[i] + bordes[i + 1]) / 2)
        moda = min(max(moda, minimo), maximo)
        simulacion = rng.triangular(minimo, moda, maximo, n)

    else:
        minimo, maximo = float(np.min(x)), float(np.max(x))
        if minimo == maximo:
            raise ValueError("La distribución uniforme requiere valores distintos.")
        simulacion = rng.uniform(minimo, maximo, n)

except Exception as e:
    st.error(str(e))
    st.stop()

esperado = float(np.mean(simulacion))
desviacion = float(np.std(simulacion, ddof=1))
percentil = float(np.percentile(simulacion, confianza))

st.subheader("Resultados de la simulación")
c1, c2, c3 = st.columns(3)
c1.metric("Valor esperado", f"{esperado:,.4f}")
c2.metric("Desviación estándar", f"{desviacion:,.4f}")
c3.metric(f"Percentil al {confianza:.1f}% (equivalente VaR)", f"{percentil:,.4f}")

st.subheader("Histograma de la simulación")
fig, ax = plt.subplots(figsize=(10, 5))
fig.patch.set_facecolor("#000")
ax.set_facecolor("#111")
ax.hist(simulacion, bins=30, edgecolor="white", alpha=0.85)
ax.axvline(percentil, linestyle="--", linewidth=2,
           label=f"Percentil {confianza:.1f}%: {percentil:,.4f}")
ax.set_title(f"Distribución simulada: {distribucion}", color="white")
ax.set_xlabel(variable, color="white")
ax.set_ylabel("Frecuencia", color="white")
ax.tick_params(colors="white")
for spine in ax.spines.values():
    spine.set_color("white")
legend = ax.legend()
for t in legend.get_texts():
    t.set_color("white")
st.pyplot(fig)
plt.close(fig)

st.caption(f"{n:,} iteraciones y {len(x):,} observaciones válidas de «{variable}».")
st.caption("El equivalente VaR se calcula como el percentil superior de la simulación. Su interpretación depende de cómo esté definida la variable (pérdidas, rendimientos u otra magnitud).")

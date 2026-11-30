import numpy as np
import pandas as pd
from scipy.interpolate import Rbf

# Porcentaje de humedad ideal aproximado para cada cultivo de la región
HUMEDAD_IDEAL = {
    "Maíz": 30.0,
    "Tomate": 35.0,
    "Chile": 32.0
}


def cargar_datos(ruta_csv, cultivo=None):
    """Lee el archivo CSV de Guasave y permite filtrar por un cultivo si se requiere."""
    df = pd.read_csv(ruta_csv)
    if cultivo is not None:
        df = df[df["cultivo"] == cultivo].reset_index(drop=True)
    return df


def normalizar(arreglo):
    """Convierte los valores de una columna a una escala de 0 a 1."""
    val_min = np.min(arreglo)
    val_max = np.max(arreglo)
    if val_max == val_min:
        return np.zeros_like(arreglo, dtype=float)
    return (arreglo - val_min) / (val_max - val_min)


def calcular_pesos(df):
    """
    Calcula qué tanta urgencia de monitoreo tiene cada parcela.
    Toma en cuenta cuánta agua le falta al cultivo (40%), salinidad (25%),
    temperatura (20%) y elevación del terreno (15%).
    """
    humedad_deseada = df["cultivo"].map(HUMEDAD_IDEAL).values
    humedad_actual = df["humedad"].values

    # Solo nos interesa si la humedad actual está por debajo de lo ideal
    falta_agua = np.maximum(0, (humedad_deseada - humedad_actual) / humedad_deseada)

    p_agua = normalizar(falta_agua)
    p_sal = normalizar(df["salinidad"].values)
    p_temp = normalizar(df["temperatura"].values)
    p_elev = normalizar(df["elevacion"].values)

    pesos = (0.40 * p_agua) + (0.25 * p_sal) + (0.20 * p_temp) + (0.15 * p_elev)

    # Sumamos 0.05 para que ninguna parcela quede con peso cero
    return pesos + 0.05


def obtener_limites(df):
    """Saca las coordenadas mínimas y máximas del mapa con un pequeño margen."""
    lat_min = df["latitud"].min() - 0.002
    lat_max = df["latitud"].max() + 0.002
    lon_min = df["longitud"].min() - 0.002
    lon_max = df["longitud"].max() + 0.002
    return (lat_min, lon_min), (lat_max, lon_max)


def interpolar_mapa(df, pesos, puntos=70):
    """Crea una malla suavizada de criticidad usando SciPy para el fondo del mapa."""
    (lat_min, lon_min), (lat_max, lon_max) = obtener_limites(df)
    eje_lat = np.linspace(lat_min, lat_max, puntos)
    eje_lon = np.linspace(lon_min, lon_max, puntos)
    LON, LAT = np.meshgrid(eje_lon, eje_lat)

    modelo_rbf = Rbf(df["longitud"].values, df["latitud"].values, pesos, function="multiquadric", smooth=0.1)
    Z = modelo_rbf(LON, LAT)
    return LON, LAT, Z

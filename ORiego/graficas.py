import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.spatial.distance import cdist
from src.datos import interpolar_mapa


def graficar_convergencia(historial, ruta_salida):
    """Guarda la gráfica que muestra cómo baja el costo en cada iteración."""
    plt.figure(figsize=(8, 4.5))
    plt.plot(range(1, len(historial) + 1), historial, color="darkgreen", linewidth=2)
    plt.title("Convergencia del Algoritmo PSO")
    plt.xlabel("Iteración")
    plt.ylabel("Costo de la Función Objetivo")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(ruta_salida, dpi=300)
    plt.close()


def graficar_mapa(df, pesos, sensores, ruta_salida):
    """Dibuja el mapa de Guasave con los cultivos, zonas críticas y ubicación de sensores."""
    LON, LAT, Z = interpolar_mapa(df, pesos)
    coords = df[["latitud", "longitud"]].values

    fig, ax = plt.subplots(figsize=(9.5, 7))
    fondo = ax.contourf(LON, LAT, Z, levels=16, cmap="YlOrRd", alpha=0.45)
    plt.colorbar(fondo, ax=ax, label="Nivel de Criticidad del Suelo")

    # Líneas que conectan cada parcela con su sensor más cercano
    distancias = cdist(coords, sensores)
    mas_cercano = np.argmin(distancias, axis=1)
    for i in range(len(coords)):
        s = mas_cercano[i]
        ax.plot(
            [coords[i, 1], sensores[s, 1]],
            [coords[i, 0], sensores[s, 0]],
            color="gray", alpha=0.25, linewidth=0.8
        )

    # Círculos de 1 km (~0.009 grados) alrededor de cada sensor
    for idx, (lat, lon) in enumerate(sensores):
        circulo = plt.Circle(
            (lon, lat), 0.009, color="blue", fill=True, alpha=0.07,
            linestyle="--", label="Radio 1.0 km" if idx == 0 else None
        )
        ax.add_patch(circulo)

    colores = {"Maíz": "green", "Chile": "red", "Tomate": "orange"}
    for cultivo, color in colores.items():
        sub = df[df["cultivo"] == cultivo]
        ax.scatter(sub["longitud"], sub["latitud"], c=color, label=cultivo, s=40, edgecolors="black", linewidth=0.4)

    ax.scatter(
        sensores[:, 1], sensores[:, 0],
        c="blue", marker="^", s=160, edgecolors="white", linewidth=1.2,
        label="Sensor PSO", zorder=5
    )

    for idx, (lat, lon) in enumerate(sensores, start=1):
        ax.text(lon, lat + 0.0013, f"S{idx}", fontsize=8.5, fontweight="bold", ha="center", color="navy")

    ax.set_title("Ubicación Óptima de Sensores de Humedad - Guasave, Sinaloa")
    ax.set_xlabel("Longitud")
    ax.set_ylabel("Latitud")
    ax.legend(loc="lower left")
    plt.tight_layout()
    plt.savefig(ruta_salida, dpi=300)
    plt.close()


def graficar_comparativa(tabla, ruta_salida):
    """Compara el desempeño del PSO contra el método aleatorio y la rejilla fija."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.2))

    sns.barplot(data=tabla, x="Metodo", y="Distancia Ponderada (km)", hue="Metodo", palette="Blues_d", legend=False, ax=ax1)
    ax1.set_title("Distancia a Zonas Críticas (Menor es mejor)")
    ax1.set_xlabel("")

    sns.barplot(data=tabla, x="Metodo", y="Cobertura Critica (%)", hue="Metodo", palette="Greens_d", legend=False, ax=ax2)
    ax2.set_title("Cobertura Crítica < 1.0 km (Mayor es mejor)")
    ax2.set_xlabel("")
    ax2.set_ylim(0, 100)

    plt.tight_layout()
    plt.savefig(ruta_salida, dpi=300)
    plt.close()

import os
import numpy as np
import pandas as pd
from src.datos import cargar_datos, calcular_pesos, obtener_limites
from src.pso import correr_pso, calcular_costo, sacar_estadisticas
from src.graficas import graficar_convergencia, graficar_mapa, graficar_comparativa
from src.reporte import guardar_reporte_txt


def crear_rejilla(limites, k):
    """Genera una cuadrícula uniforme de K sensores para tener un punto de comparación."""
    (lat_min, lon_min), (lat_max, lon_max) = limites
    filas = int(np.floor(np.sqrt(k)))
    cols = int(np.ceil(k / filas))

    lats = np.linspace(lat_min, lat_max, filas + 2)[1:-1]
    lons = np.linspace(lon_min, lon_max, cols + 2)[1:-1]

    puntos = []
    for la in lats:
        for lo in lons:
            puntos.append([la, lo])
    return np.array(puntos[:k])


def main():
    os.makedirs("resultados", exist_ok=True)
    ruta_csv = os.path.join("data", "parcelas_guasave.csv")

    # 1. Cargar datos y calcular criticidad
    df = cargar_datos(ruta_csv)
    coords = df[["latitud", "longitud"]].values
    pesos = calcular_pesos(df)
    limites = obtener_limites(df)

    num_sensores = 10

    # 2. Correr optimización PSO
    sensores_pso, costo_pso, historial = correr_pso(
        coords, pesos, limites, num_sensores=num_sensores, particulas=50, iteraciones=150
    )
    stats_pso = sacar_estadisticas(sensores_pso, coords, pesos, radio_km=1.0)

    # 3. Comparar contra colocación al azar y cuadrícula fija
    np.random.seed(42)
    (lat_min, lon_min), (lat_max, lon_max) = limites
    sensores_azar = np.column_stack([
        np.random.uniform(lat_min, lat_max, num_sensores),
        np.random.uniform(lon_min, lon_max, num_sensores)
    ])
    costo_azar = calcular_costo(sensores_azar.flatten(), coords, pesos, num_sensores)
    stats_azar = sacar_estadisticas(sensores_azar, coords, pesos, radio_km=1.0)

    sensores_rejilla = crear_rejilla(limites, num_sensores)
    costo_rejilla = calcular_costo(sensores_rejilla.flatten(), coords, pesos, num_sensores)
    stats_rejilla = sacar_estadisticas(sensores_rejilla, coords, pesos, radio_km=1.0)

    tabla_comp = pd.DataFrame([
        {
            "Metodo": "Aleatorio",
            "Costo": round(costo_azar, 5),
            "Distancia Ponderada (km)": stats_azar["dist_ponderada_km"],
            "Cobertura Critica (%)": stats_azar["cobertura_critica_pct"]
        },
        {
            "Metodo": "Rejilla Fija",
            "Costo": round(costo_rejilla, 5),
            "Distancia Ponderada (km)": stats_rejilla["dist_ponderada_km"],
            "Cobertura Critica (%)": stats_rejilla["cobertura_critica_pct"]
        },
        {
            "Metodo": "PSO",
            "Costo": round(costo_pso, 5),
            "Distancia Ponderada (km)": stats_pso["dist_ponderada_km"],
            "Cobertura Critica (%)": stats_pso["cobertura_critica_pct"]
        }
    ])

    tabla_sensores = pd.DataFrame({
        "Sensor": [f"S{i}" for i in range(1, num_sensores + 1)],
        "Latitud": np.round(sensores_pso[:, 0], 6),
        "Longitud": np.round(sensores_pso[:, 1], 6),
        "Parcelas_Cubiertas": stats_pso["parcelas_por_sensor"]
    })

    # 4. Guardar resultados y gráficas
    tabla_comp.to_csv("resultados/comparativa.csv", index=False)
    tabla_sensores.to_csv("resultados/sensores_optimos.csv", index=False)

    graficar_convergencia(historial, "resultados/convergencia_pso.png")
    graficar_mapa(df, pesos, sensores_pso, "resultados/mapa_sensores.png")
    graficar_comparativa(tabla_comp, "resultados/comparativa_grafica.png")
    guardar_reporte_txt(df, pesos, sensores_pso, stats_pso, tabla_comp, historial, "resultados/reporte.txt")

    print("\n--- COMPARATIVA DE METODOS ---")
    print(tabla_comp.to_string(index=False))
    print("\n--- COORDENADAS OPTIMAS (WGS 84) ---")
    print(tabla_sensores.to_string(index=False))


if __name__ == "__main__":
    main()

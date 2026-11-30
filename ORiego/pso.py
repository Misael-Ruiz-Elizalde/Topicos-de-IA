import numpy as np
import pyswarms as ps
from scipy.spatial.distance import cdist


def calcular_costo(posicion, coords_parcelas, pesos, num_sensores, dist_minima=0.008):
    """
    Evalúa qué tan buena es una propuesta de coordenadas para los sensores.
    Mientras más cerca queden los sensores de las parcelas críticas, menor es el costo.
    """
    # Acomodamos el arreglo lineal en una tabla de (num_sensores, 2)
    sensores = posicion.reshape((num_sensores, 2))

    # Calculamos la distancia de cada parcela hacia todos los sensores y nos quedamos con la menor
    matriz_dist = cdist(coords_parcelas, sensores)
    dist_cercana = np.min(matriz_dist, axis=1)
    costo_cobertura = np.average(dist_cercana, weights=pesos)

    # Revisamos que dos sensores no queden encimados (menos de 0.008 grados ~ 880 metros)
    castigo = 0.0
    for i in range(num_sensores):
        for j in range(i + 1, num_sensores):
            dist_par = np.linalg.norm(sensores[i] - sensores[j])
            if dist_par < dist_minima:
                castigo += 15.0 * ((dist_minima - dist_par) ** 2)

    return float(costo_cobertura + castigo)


def correr_pso(coords_parcelas, pesos, limites, num_sensores=10, particulas=50, iteraciones=150):
    """Configura y ejecuta el algoritmo GlobalBestPSO de PySwarms."""
    np.random.seed(42)
    dimensiones = num_sensores * 2
    (lat_min, lon_min), (lat_max, lon_max) = limites

    # Armamos los límites inferiores y superiores para cada coordenada
    lim_inf = []
    lim_sup = []
    for _ in range(num_sensores):
        lim_inf.extend([lat_min, lon_min])
        lim_sup.extend([lat_max, lon_max])

    fronteras = (np.array(lim_inf), np.array(lim_sup))

    # PySwarms exige una función que evalúe todas las partículas juntas
    def funcion_enjambre(enjambre):
        costos = []
        for particula in enjambre:
            c = calcular_costo(particula, coords_parcelas, pesos, num_sensores)
            costos.append(c)
        return np.array(costos)

    # Parámetros del enjambre: inercia (w), memoria propia (c1) y memoria grupal (c2)
    opciones = {"c1": 1.5, "c2": 1.5, "w": 0.7}

    optimizador = ps.single.GlobalBestPSO(
        n_particles=particulas,
        dimensions=dimensiones,
        options=opciones,
        bounds=fronteras
    )

    mejor_costo, mejor_pos = optimizador.optimize(funcion_enjambre, iters=iteraciones, verbose=False)
    sensores_finales = mejor_pos.reshape((num_sensores, 2))

    return sensores_finales, float(mejor_costo), optimizador.cost_history


def sacar_estadisticas(sensores, coords_parcelas, pesos, radio_km=1.0):
    """Convierte distancias a kilómetros y mide cuántas parcelas críticas quedan cubiertas."""
    matriz_dist = cdist(coords_parcelas, sensores)
    dist_min = np.min(matriz_dist, axis=1)
    sensor_cercano = np.argmin(matriz_dist, axis=1)

    # 1 grado equivale aproximadamente a 111.1 km
    dist_km = dist_min * 111.1
    dist_ponderada = np.average(dist_km, weights=pesos)

    # Tomamos como críticas el 25% de parcelas con mayor peso
    umbral = np.percentile(pesos, 75)
    es_critica = pesos >= umbral
    cobertura_pct = np.mean(dist_km[es_critica] <= radio_km) * 100.0

    # Contamos cuántas parcelas le tocaron a cada sensor
    conteo = [0] * len(sensores)
    for s in sensor_cercano:
        conteo[s] += 1

    return {
        "dist_ponderada_km": round(float(dist_ponderada), 3),
        "cobertura_critica_pct": round(float(cobertura_pct), 1),
        "parcelas_por_sensor": conteo,
        "asignacion": sensor_cercano
    }

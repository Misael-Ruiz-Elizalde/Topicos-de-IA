def guardar_reporte_txt(df, pesos, sensores, stats, tabla_comp, historial, ruta_salida):
    """Escribe un archivo de texto con los resultados obtenidos para anexar al reporte."""
    costo_ini = historial[0]
    costo_fin = historial[-1]
    mejora_pso = ((costo_ini - costo_fin) / costo_ini) * 100.0

    costo_rejilla = tabla_comp.loc[tabla_comp["Metodo"] == "Rejilla Fija", "Costo"].values[0]
    mejora_rejilla = ((costo_rejilla - costo_fin) / costo_rejilla) * 100.0

    df_aux = df.copy()
    df_aux["sensor"] = stats["asignacion"]
    df_aux["criticidad"] = pesos

    lineas = [
        "REPORTE DE RESULTADOS - OPTIMIZACION DE RIEGO CON PSO (GUASAVE, SINALOA)",
        "-" * 72,
        f"Total de parcelas analizadas: {len(df)}",
        f"Humedad promedio: {df['humedad'].mean():.2f}% | Salinidad promedio: {df['salinidad'].mean():.2f} dS/m",
        f"Sensores colocados: {len(sensores)} | Particulas: 50 | Iteraciones: {len(historial)}",
        "",
        f"Costo inicial: {costo_ini:.5f}",
        f"Costo final  : {costo_fin:.5f} (Mejora interna: {mejora_pso:.2f}%)",
        f"Mejora frente a rejilla fija: {mejora_rejilla:.2f}%",
        "",
        "TABLA COMPARATIVA DE METODOS:",
        tabla_comp.to_string(index=False),
        "",
        "DETALLE POR SENSOR INSTALADO:",
    ]

    for i, (lat, lon) in enumerate(sensores):
        grupo = df_aux[df_aux["sensor"] == i]
        cultivos = grupo["cultivo"].value_counts().to_dict() if len(grupo) > 0 else {}
        lineas.append(
            f"Sensor S{i+1}: Lat={lat:.6f}, Lon={lon:.6f} | Parcelas={len(grupo)} | Cultivos={cultivos}"
        )

    with open(ruta_salida, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas))

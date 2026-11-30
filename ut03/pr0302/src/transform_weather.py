import pandas as pd


def crear_predicciones(lista_jsons):
    filas = []

    for fichero in lista_jsons:
        key = fichero["key"]
        datos_json = fichero["datos"]

        # El id de la playa va en el nombre: pred_playa_<ID_PLAYA>_<HHMMSS>.json
        id_playa = key.split("/")[-1].split("_")[2]
        fecha_ingesta = fichero["metadata"]["ingestion_timestamp"]

        if not datos_json:
            continue

        # Una fila por cada día de predicción
        for dia in datos_json[0].get("prediccion", {}).get("dia", []):
            fecha_raw = str(dia.get("fecha", ""))
            fecha_fmt = f"{fecha_raw[:4]}-{fecha_raw[4:6]}-{fecha_raw[6:8]}"

            filas.append({
                "id_playa": id_playa,
                "fecha_prediccion": fecha_fmt,
                "estado_cielo": dia.get("estadoCielo", {}).get("descripcion1"),
                "viento": dia.get("viento", {}).get("descripcion1"),
                "oleaje": dia.get("oleaje", {}).get("descripcion1"),
                "temp_maxima": dia.get("tMaxima", {}).get("valor1"),
                "temp_agua": dia.get("tAgua", {}).get("valor1"),
                "uv_max": dia.get("uvMax", {}).get("valor1"),
                "fecha_ingesta": fecha_ingesta,
            })

    predicciones_diarias = pd.DataFrame(filas)

    # Conversión de tipos
    cols_texto = ["id_playa", "fecha_prediccion", "estado_cielo", "viento", "oleaje", "fecha_ingesta"]
    for col in cols_texto:
        predicciones_diarias[col] = predicciones_diarias[col].astype("string")

    cols_numero = ["temp_maxima", "temp_agua", "uv_max"]
    for col in cols_numero:
        predicciones_diarias[col] = pd.to_numeric(predicciones_diarias[col], errors="coerce")

    # Deduplicación: nos quedamos con la fila más reciente
    predicciones_diarias = predicciones_diarias.sort_values("fecha_ingesta")
    predicciones_diarias = predicciones_diarias.drop_duplicates(subset=["id_playa", "fecha_prediccion"], keep="last")
    predicciones_diarias = predicciones_diarias.sort_values(["id_playa", "fecha_prediccion"]).reset_index(drop=True)
    return predicciones_diarias
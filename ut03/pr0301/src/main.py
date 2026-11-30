import logging
import time
from datetime import datetime, timezone
import pandas as pd
import config
from s3_manager import subir_fichero, subir_json
from aemet_client import obtener_prediccion

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)


def main():
    logging.info("Iniciando pipeline de ingesta hacia Capa Bronce...")

    ruta_miteco = config.DATA_DIR / "playas.csv"
    ruta_aemet = config.DATA_DIR / "playas_codigos.csv"

    # 1. Subida de los catálogos
    subir_fichero(ruta_miteco, "bronce/catalogos/miteco_playas/v1/playas.csv", "MITECO_OpenData")
    logging.info("Subido playas.csv")

    subir_fichero(ruta_aemet, "bronce/catalogos/aemet_codigos/v1/playas_codigos.csv", "AEMET_Catalogo")
    logging.info("Subido playas_codigos.csv")

    # 2. Códigos INE de los municipios de la provincia
    df_miteco = pd.read_csv(ruta_miteco, sep=",", encoding="utf-8", dtype={"Código_IN": str})
    df_miteco["Código_IN"] = df_miteco["Código_IN"].str.zfill(5)

    df_provincia = df_miteco[df_miteco["Provincia"] == config.PROVINCIA]
    codigos_ine = df_provincia["Código_IN"].unique()
    logging.info(f"Municipios de {config.PROVINCIA}: {len(codigos_ine)}")

    # 3. Selección de las playas de AEMET
    df_aemet = pd.read_csv(ruta_aemet, sep=";", encoding="latin-1", dtype={"ID_MUNICIPIO": str, "ID_PLAYA": str})
    df_aemet["ID_MUNICIPIO"] = df_aemet["ID_MUNICIPIO"].str.zfill(5)
    df_aemet["ID_PLAYA"] = df_aemet["ID_PLAYA"].str.zfill(7)

    df_playas_aemet = df_aemet[df_aemet["ID_MUNICIPIO"].isin(codigos_ine)].head(config.MAX_PLAYAS)
    ids_playas = df_playas_aemet["ID_PLAYA"].tolist()
    logging.info(f"Playas seleccionadas: {len(ids_playas)}")

    # 4. Descarga de las predicciones y subida desde memoria
    json_subidos = 0

    for id_playa in ids_playas:
        datos = obtener_prediccion(id_playa)

        if datos is not None:
            ahora = datetime.now(timezone.utc)
            ruta_particion = f"year={ahora.year}/month={ahora.month:02d}/day={ahora.day:02d}"
            s3_key_json = f"bronce/meteorologia/aemet_prediccion_playas/{ruta_particion}/pred_playa_{id_playa}_{ahora.strftime('%H%M%S')}.json"

            subir_json(datos, s3_key_json, "AEMET_API")
            json_subidos += 1
            logging.info(f"Subido {s3_key_json}")

        time.sleep(1.5)

    # 5. Resumen final
    logging.info(f"Resumen: 2 CSV y {json_subidos} de {len(ids_playas)} JSON subidos. Total: {2 + json_subidos} archivos.")


if __name__ == "__main__":
    main()
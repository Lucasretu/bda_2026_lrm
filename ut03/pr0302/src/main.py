import logging
import config
from s3_manager import listar_objetos, leer_csv, leer_json, subir_parquet
from transform_catalogs import limpiar_miteco, limpiar_aemet, cruzar_catalogos
from transform_weather import crear_predicciones

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)


def main():
    logging.info(f"Iniciando pipeline Bronce -> Plata. Fecha: {config.FECHA_PARTICION}")

    # 1. Catálogos
    df_miteco = leer_csv(config.KEY_MITECO, ",", "utf-8", {"Código_IN": str})
    df_aemet = leer_csv(config.KEY_AEMET, ";", "ISO-8859-1", {"ID_PLAYA": str, "ID_MUNICIPIO": str})
    logging.info(f"Filas leídas: {len(df_miteco)} de MITECO y {len(df_aemet)} de AEMET")

    df_miteco = limpiar_miteco(df_miteco, config.PROVINCIA)
    df_aemet = limpiar_aemet(df_aemet, df_miteco["id_municipio"])
    logging.info(f"Filas de {config.PROVINCIA}: {len(df_miteco)} de MITECO y {len(df_aemet)} de AEMET")

    maestro_playas = cruzar_catalogos(df_miteco, df_aemet)

    cruzadas = maestro_playas["id_playa"].notna().sum()
    tasa = cruzadas / len(df_aemet) * 100 if len(df_aemet) > 0 else 0
    logging.info(f"Playas AEMET cruzadas: {cruzadas} de {len(df_aemet)} ({tasa:.2f}%)")

    # 2. Predicciones
    lista_jsons = []

    for objeto in listar_objetos(config.PREFIJO_JSON):
        if objeto["Key"].endswith(".json"):
            datos, metadata = leer_json(objeto["Key"])
            lista_jsons.append({"key": objeto["Key"], "datos": datos, "metadata": metadata})

    if not lista_jsons:
        logging.error(f"No hay JSON en {config.PREFIJO_JSON}. Revisa FECHA_PARTICION")
        return

    predicciones_diarias = crear_predicciones(lista_jsons)
    logging.info(f"JSON leídos: {len(lista_jsons)}. Filas de predicciones: {len(predicciones_diarias)}")

    # 3. Subida a la capa Plata
    subir_parquet(maestro_playas, config.KEY_MAESTRO)
    logging.info(f"Subido {config.KEY_MAESTRO} ({len(maestro_playas)} filas)")

    subir_parquet(predicciones_diarias, config.KEY_PREDICCIONES)
    logging.info(f"Subido {config.KEY_PREDICCIONES} ({len(predicciones_diarias)} filas)")

    logging.info("Pipeline finalizado")


if __name__ == "__main__":
    main()
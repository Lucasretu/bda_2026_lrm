import logging
import requests
import config


def obtener_prediccion(id_playa):
    url_endpoint = f"https://opendata.aemet.es/opendata/api/prediccion/especifica/playa/{id_playa}"
    headers = {"api_key": config.api_key, "Accept": "application/json"}

    try:
        # PASO 1: Petición inicial para obtener la URL de los datos
        resp_control = requests.get(url_endpoint, headers=headers, timeout=10)
        resp_control.raise_for_status()
        info_control = resp_control.json()

        if info_control.get("estado") != 200:
            logging.warning(f"La playa {id_playa} no tiene predicción disponible (estado {info_control.get('estado')}). Saltando...")
            return None

        # PASO 2: Descarga de los datos reales
        resp_datos = requests.get(info_control["datos"], timeout=10)
        resp_datos.raise_for_status()
        resp_datos.encoding = "ISO-8859-15"
        return resp_datos.json()

    except requests.exceptions.RequestException as e:
        logging.warning(f"Error con la playa {id_playa}: {e}. Saltando...")
        return None
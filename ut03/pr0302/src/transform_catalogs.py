import re
import unicodedata
from difflib import SequenceMatcher
import numpy as np
import pandas as pd


def limpiar_miteco(df_miteco, provincia):
    # Filtramos por provincia
    df_miteco = df_miteco[df_miteco["Provincia"] == provincia]

    # Las celdas que solo tienen espacios pasan a ser nulos reales
    df_miteco = df_miteco.copy()
    for col in df_miteco.select_dtypes(include="object"):
        vacias = df_miteco[col].str.strip() == ""
        df_miteco.loc[vacias, col] = np.nan

    # Seleccionamos y renombramos las columnas a snake_case
    columnas = {
        "Identifica": "id_miteco",
        "Nombre": "nombre_playa",
        "Código_IN": "id_municipio",
        "Término_M": "municipio",
        "Provincia": "provincia",
        "Duchas": "tiene_duchas",
        "Aseos": "tiene_aseos",
        "Acceso_dis": "tiene_acceso_discapacitados",
        "Bandera_az": "tiene_bandera_azul",
        "Grado_ocup": "grado_ocupacion",
        "Grado_urba": "grado_urbanizacion",
        "Coordena_4": "longitud",
        "Coordena_5": "latitud",
    }
    df_miteco = df_miteco[list(columnas.keys())].rename(columns=columnas)

    # Conversión de tipos
    df_miteco["id_miteco"] = pd.to_numeric(df_miteco["id_miteco"], errors="coerce").astype("Int64").astype("string")
    df_miteco["id_municipio"] = df_miteco["id_municipio"].astype(str).str.strip().str.zfill(5)

    cols_bool = ["tiene_duchas", "tiene_aseos", "tiene_acceso_discapacitados", "tiene_bandera_azul"]
    for col in cols_bool:
        df_miteco[col] = df_miteco[col].astype(str).str.strip().str.lower().isin(["sí", "si"])

    df_miteco["longitud"] = pd.to_numeric(df_miteco["longitud"], errors="coerce")
    df_miteco["latitud"] = pd.to_numeric(df_miteco["latitud"], errors="coerce")

    # Eliminamos duplicados
    df_miteco = df_miteco.drop_duplicates().reset_index(drop=True)
    return df_miteco


def limpiar_aemet(df_aemet, codigos_ine):
    df_aemet["ID_PLAYA"] = df_aemet["ID_PLAYA"].str.strip().str.zfill(7)
    df_aemet["ID_MUNICIPIO"] = df_aemet["ID_MUNICIPIO"].str.strip().str.zfill(5)

    df_aemet = df_aemet[["ID_PLAYA", "NOMBRE_PLAYA", "ID_MUNICIPIO"]].rename(columns={
        "ID_PLAYA": "id_playa",
        "NOMBRE_PLAYA": "nombre_playa_aemet",
        "ID_MUNICIPIO": "id_municipio",
    })

    # Nos quedamos con las playas de los municipios de la provincia
    df_aemet = df_aemet[df_aemet["id_municipio"].isin(codigos_ine)]
    df_aemet = df_aemet.drop_duplicates(subset="id_playa").reset_index(drop=True)
    return df_aemet


def normalizar_nombre(texto):
    if not isinstance(texto, str):
        return ""

    # Minúsculas y sin tildes
    texto = unicodedata.normalize("NFKD", texto.lower()).encode("ascii", "ignore").decode("ascii")
    texto = texto.strip()

    # Quitamos los prefijos habituales
    prefijos = ["playa del ", "playa de ", "playa ", "platja de ", "cala "]
    for prefijo in prefijos:
        if texto.startswith(prefijo):
            texto = texto[len(prefijo):]
            break

    # Solo letras, números y un espacio simple
    texto = re.sub(r"[^a-z0-9\s]", " ", texto)
    return " ".join(texto.split())


def similitud(a, b):
    nombre_a = normalizar_nombre(a)
    nombre_b = normalizar_nombre(b)

    if not nombre_a or not nombre_b:
        return 0.0

    return SequenceMatcher(None, nombre_a, nombre_b).ratio()


def cruzar_catalogos(df_miteco, df_aemet):
    maestro_playas = df_miteco.copy()
    maestro_playas["id_playa"] = None
    maestro_playas["nombre_playa_aemet"] = None
    maestro_playas["match_score"] = np.nan

    for _, playa_aemet in df_aemet.iterrows():
        # Solo comparamos con las playas del mismo municipio
        candidatas = maestro_playas[maestro_playas["id_municipio"] == playa_aemet["id_municipio"]]

        mejor_score = 0
        mejor_indice = None

        for indice, playa_miteco in candidatas.iterrows():
            score = similitud(playa_aemet["nombre_playa_aemet"], playa_miteco["nombre_playa"])

            if score > mejor_score:
                mejor_score = score
                mejor_indice = indice

        if mejor_score >= 0.75:
            porcentaje = round(mejor_score * 100, 2)
            score_actual = maestro_playas.loc[mejor_indice, "match_score"]

            # Si la playa ya tenía pareja, solo se cambia si esta es mejor
            if pd.isna(score_actual) or porcentaje > score_actual:
                maestro_playas.loc[mejor_indice, "id_playa"] = playa_aemet["id_playa"]
                maestro_playas.loc[mejor_indice, "nombre_playa_aemet"] = playa_aemet["nombre_playa_aemet"]
                maestro_playas.loc[mejor_indice, "match_score"] = porcentaje

    maestro_playas["id_playa"] = maestro_playas["id_playa"].astype("string")
    maestro_playas["nombre_playa_aemet"] = maestro_playas["nombre_playa_aemet"].astype("string")
    return maestro_playas
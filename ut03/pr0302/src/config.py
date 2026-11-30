import os
from datetime import datetime, timezone
from pathlib import Path
from dotenv import load_dotenv

# Rutas del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent

# Carga las variables del fichero .env en el entorno del sistema
load_dotenv(BASE_DIR / ".env", override=True)

# Recupera las variables con os.getenv()
aws_access_key_id = os.getenv("AWS_ACCESS_KEY_ID")
aws_secret_access_key = os.getenv("AWS_SECRET_ACCESS_KEY")
aws_session_token = os.getenv("AWS_SESSION_TOKEN")
aws_region = os.getenv("AWS_DEFAULT_REGION")
bucket_name = os.getenv("S3_BUCKET_NAME")

if not all([aws_access_key_id, aws_secret_access_key, aws_session_token, aws_region, bucket_name]):
    raise ValueError("Faltan variables de entorno críticas en el archivo .env")

# Constantes globales
PROVINCIA = "Málaga"

# Fecha de la partición: la del .env o, si no está, la de hoy en UTC
FECHA_PARTICION = os.getenv("FECHA_PARTICION") or datetime.now(timezone.utc).strftime("%Y-%m-%d")
year, month, day = FECHA_PARTICION.split("-")

# Rutas de S3
KEY_MITECO = "bronce/catalogos/miteco_playas/v1/playas.csv"
KEY_AEMET = "bronce/catalogos/aemet_codigos/v1/playas_codigos.csv"
PREFIJO_JSON = f"bronce/meteorologia/aemet_prediccion_playas/year={year}/month={month}/day={day}/"
KEY_MAESTRO = "plata/maestro_playas/maestro_playas.parquet"
KEY_PREDICCIONES = f"plata/predicciones_diarias/year={year}/month={month}/day={day}/predicciones.parquet"
import os
from pathlib import Path
from dotenv import load_dotenv

# Rutas del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# Carga las variables del fichero .env en el entorno del sistema
load_dotenv(BASE_DIR / ".env", override=True)

# Recupera las variables con os.getenv()
aws_access_key_id = os.getenv("AWS_ACCESS_KEY_ID")
aws_secret_access_key = os.getenv("AWS_SECRET_ACCESS_KEY")
aws_session_token = os.getenv("AWS_SESSION_TOKEN")
aws_region = os.getenv("AWS_DEFAULT_REGION")
bucket_name = os.getenv("S3_BUCKET_NAME")
api_key = os.getenv("AEMET_API_KEY")

if not all([aws_access_key_id, aws_secret_access_key, aws_session_token, aws_region, bucket_name, api_key]):
    raise ValueError("Faltan variables de entorno críticas en el archivo .env")

# Constantes globales
PROVINCIA = "Málaga"
MAX_PLAYAS = 15
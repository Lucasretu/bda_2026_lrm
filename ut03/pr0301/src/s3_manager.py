import json
from datetime import datetime, timezone
import boto3
import config

s3 = boto3.client("s3")


def crear_metadatos(source):
    timestamp_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"source": source, "ingestion_timestamp": timestamp_iso}


# CASO A: subir ficheros locales (upload_file)
def subir_fichero(ruta_local, s3_key, source):
    s3.upload_file(
        Filename=str(ruta_local),
        Bucket=config.bucket_name,
        Key=s3_key,
        ExtraArgs={"Metadata": crear_metadatos(source)},
    )


# CASO B: subir JSON desde memoria (put_object)
def subir_json(datos, s3_key, source):
    json_en_bytes = json.dumps(datos, ensure_ascii=False, indent=2).encode("utf-8")

    s3.put_object(
        Bucket=config.bucket_name,
        Key=s3_key,
        Body=json_en_bytes,
        ContentType="application/json",
        Metadata=crear_metadatos(source),
    )
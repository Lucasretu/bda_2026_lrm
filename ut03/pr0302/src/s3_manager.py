import io
import json
from datetime import datetime, timezone
import boto3
import pandas as pd
import config

s3 = boto3.client("s3")


def listar_objetos(prefijo):
    respuesta = s3.list_objects_v2(Bucket=config.bucket_name, Prefix=prefijo)
    return respuesta.get("Contents", [])


def leer_csv(s3_key, sep, encoding, dtype):
    resp = s3.get_object(Bucket=config.bucket_name, Key=s3_key)
    return pd.read_csv(io.BytesIO(resp["Body"].read()), sep=sep, encoding=encoding, dtype=dtype)


def leer_json(s3_key):
    resp = s3.get_object(Bucket=config.bucket_name, Key=s3_key)
    datos_json = json.loads(resp["Body"].read().decode("utf-8"))
    return datos_json, resp["Metadata"]


def subir_parquet(df, s3_key):
    buffer = io.BytesIO()
    df.to_parquet(buffer, engine="pyarrow", compression="snappy", index=False)

    timestamp_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    s3.put_object(
        Bucket=config.bucket_name,
        Key=s3_key,
        Body=buffer.getvalue(),
        Metadata={"layer": "silver", "processed_timestamp": timestamp_iso},
    )
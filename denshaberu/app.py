import boto3
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from pydantic import HttpUrl, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="DENSHABERU_")

    endpoint_url: HttpUrl
    bucket: str
    access_key_id: str
    secret_access_key: SecretStr


app = FastAPI()
settings = Settings()


@app.get("/health")
async def health():
    return


@app.get("/{key:path}")
async def get_file(key: str):
    s3 = boto3.client(
        "s3",
        endpoint_url=str(settings.endpoint_url),
        aws_access_key_id=settings.access_key_id,
        aws_secret_access_key=settings.secret_access_key.get_secret_value(),
    )
    url = s3.generate_presigned_url(
        "get_object", Params={"Bucket": settings.bucket, "Key": key}, ExpiresIn=3600
    )

    return RedirectResponse(url, status_code=302)

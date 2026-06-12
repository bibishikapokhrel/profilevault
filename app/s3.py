import os
import uuid
import boto3
from dotenv import load_dotenv
load_dotenv()

Bucket=os.getenv("S3_BUCKET_NAME")
Endpoint=os.getenv("S3_ENDPOINT_URL")
REGION=os.getenv("S3_REGION")

s3=boto3.client(
    "s3",
    endpoint_url=Endpoint,
    region_name=REGION,
    aws_access_key_id=os.getenv("S3_ACCESS_KEY"),
    aws_secret_access_key=os.getenv("S3_SECRET_KEY"),
)

def ensure_bucket_exist():
    existing_buckets=s3.list_buckets()   
    if not any(bucket["Name"]==Bucket for bucket in existing_buckets.get("Buckets",[])):
        s3.create_bucket(Bucket=Bucket)
    s3.put_bucket_cors(
        Bucket=Bucket,
        CORSConfiguration={
            "CORSRules": [
                {
                    "AllowedOrigins": ["http://localhost:5173"],
                    "AllowedMethods": ["GET", "PUT", "HEAD"],
                    "AllowedHeaders": ["*"],
                    "ExposeHeaders": ["ETag"],
                    "MaxAgeSeconds": 3600,
                }
            ]
        },
    )

_MIME_TYPES = {
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "png": "image/png",
    "gif": "image/gif",
    "webp": "image/webp",
}

def upload_photo(user_id:str, file_bytes:bytes, filename:str="photo.jpg")->tuple[str,str]:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else "jpg"
    content_type = _MIME_TYPES.get(ext, "application/octet-stream")
    s3_key= f"photos/{user_id}.{ext}"
    s3.put_object(
        Bucket=Bucket,
        Key=s3_key,
        Body=file_bytes,
        ContentType=content_type,
    )
    photourl=f"{Endpoint}/{Bucket}/{s3_key}"
    return s3_key, photourl

def get_document_upload_url(user_id:str,filename:str)->tuple[str, str]:
    ext= filename.rsplit(".",1)[-1] if "." in filename else "bin"
    s3_key=f"documents/{user_id}/{uuid.uuid4()}.{ext}"
    upload_url=s3.generate_presigned_url(
        "put_object",
        Params={"Bucket": Bucket, "Key": s3_key},
        ExpiresIn=90
    )
    return upload_url,s3_key

def get_photo_url(s3_key: str) -> str:
    return f"{Endpoint}/{Bucket}/{s3_key}"

def get_document_download_url(s3_key:str)->str:
    return s3.generate_presigned_url(
        "get_object",
        Params={"Bucket": Bucket, "Key": s3_key},
        ExpiresIn=90
    )

def delete_documents(s3_key:str)->None:
    s3.delete_object(Bucket=Bucket,Key=s3_key)

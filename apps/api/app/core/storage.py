"""Evidence, screenshot, and log storage abstraction (local disk or S3-compatible)."""
import hashlib
from pathlib import Path
from typing import Dict

from app.core.config import settings


def save_evidence_bytes(key: str, data: bytes, content_type: str = "application/octet-stream") -> Dict[str, str]:
    """Store evidence bytes and return storage reference + SHA-256 checksum."""
    sha256 = hashlib.sha256(data).hexdigest()

    if settings.STORAGE_BACKEND.lower() == "s3" and settings.S3_BUCKET:
        import boto3  # optional dependency when S3 storage is enabled

        client = boto3.client(
            "s3",
            endpoint_url=settings.S3_ENDPOINT_URL,
            aws_access_key_id=settings.S3_ACCESS_KEY_ID,
            aws_secret_access_key=settings.S3_SECRET_ACCESS_KEY,
            region_name=settings.S3_REGION,
        )
        client.put_object(Bucket=settings.S3_BUCKET, Key=key, Body=data, ContentType=content_type)
        return {
            "backend": "s3",
            "storage_reference": f"s3://{settings.S3_BUCKET}/{key}",
            "checksum_sha256": sha256,
        }

    base_dir = Path(settings.LOCAL_STORAGE_DIR).resolve()
    target_path = (base_dir / key).resolve()
    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_bytes(data)
    return {
        "backend": "local",
        "storage_reference": str(target_path),
        "checksum_sha256": sha256,
    }

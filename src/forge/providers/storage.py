import os
from abc import ABC, abstractmethod
from typing import Optional
from pathlib import Path
from forge.core.config import settings

class ObjectStorage(ABC):
    @abstractmethod
    async def put_object(self, key: str, data: bytes) -> str:
        """Stores object and returns URI/path key."""
        pass

    @abstractmethod
    async def get_object(self, key: str) -> bytes:
        """Retrieves object by key."""
        pass

    @abstractmethod
    async def delete_object(self, key: str) -> bool:
        """Deletes object by key."""
        pass

class LocalStorage(ObjectStorage):
    def __init__(self, base_dir: str = settings.LOCAL_STORAGE_DIR):
        self.base_path = Path(base_dir)
        self.base_path.mkdir(parents=True, exist_ok=True)

    async def put_object(self, key: str, data: bytes) -> str:
        file_path = self.base_path / key
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_bytes(data)
        return str(file_path)

    async def get_object(self, key: str) -> bytes:
        file_path = self.base_path / key
        if not file_path.exists():
            raise FileNotFoundError(f"Storage object '{key}' not found at {file_path}")
        return file_path.read_bytes()

    async def delete_object(self, key: str) -> bool:
        file_path = self.base_path / key
        if file_path.exists():
            file_path.unlink()
            return True
        return False

class S3Storage(ObjectStorage):
    def __init__(self, bucket_name: str = settings.AWS_S3_BUCKET, region: str = settings.AWS_REGION):
        self.bucket_name = bucket_name
        self.region = region
        # Lazy import boto3 to avoid hard requirement when using LocalStorage
        try:
            import boto3
            self.s3_client = boto3.client('s3', region_name=region)
        except ImportError:
            self.s3_client = None

    async def put_object(self, key: str, data: bytes) -> str:
        if not self.s3_client:
            raise RuntimeError("boto3 is not installed for S3Storage provider")
        self.s3_client.put_object(Bucket=self.bucket_name, Key=key, Body=data)
        return f"s3://{self.bucket_name}/{key}"

    async def get_object(self, key: str) -> bytes:
        if not self.s3_client:
            raise RuntimeError("boto3 is not installed for S3Storage provider")
        response = self.s3_client.get_object(Bucket=self.bucket_name, Key=key)
        return response['Body'].read()

    async def delete_object(self, key: str) -> bool:
        if not self.s3_client:
            raise RuntimeError("boto3 is not installed for S3Storage provider")
        self.s3_client.delete_object(Bucket=self.bucket_name, Key=key)
        return True

def get_storage_provider() -> ObjectStorage:
    if settings.STORAGE_PROVIDER == "s3":
        return S3Storage()
    return LocalStorage()

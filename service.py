from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import random
import asyncio
from pathlib import Path
from resources import ResourceManager

from botocore.exceptions import ClientError
import httpx


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    from fastapi import HTTPException

    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                raise HTTPException(
                    status_code=422,
                    detail=f"Improper format in datetime: {date_string}",
                )
    else:
        try:
            return datetime.strptime(date_string, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(
                status_code=422, detail=f"Improper format in datetime: {date_string}"
            )


async def post_get_image(
    request: Request, db: Session, resources: ResourceManager, image_path: str
):

    # S3 Download Operation - User Provisioned (Direct SDK)
    try:
        # Get credentials from ResourceManager
        resource_info = resources.get_resource_by_alias(
            "resource_storage_bc41be2e92c94fd7b8c38a90f2d2fd72"
        )
        credentials = resource_info["credentials"]

        # Initialize S3 client with user-provided credentials
        s3_client = boto3.client(
            "s3",
            aws_access_key_id=credentials.get("aws_access_key_id"),
            aws_secret_access_key=credentials.get("aws_secret_access_key"),
            region_name=credentials.get("region", "us-east-1"),
        )

        # Get bucket name from credentials
        bucket_name = credentials.get("bucket_name", "None")

        # Generate presigned URL with expiration
        file_url = s3_client.generate_presigned_url(
            "get_object",
            Params={"Bucket": bucket_name, "Key": "image_path"},
            ExpiresIn=1 * 60,
        )

        # Get object metadata
        head_response = s3_client.head_object(Bucket=bucket_name, Key="image_path")

        image_data = {
            "success": True,
            "file_url": file_url,
            "file_key": "image_path",
            "content_type": head_response.get("ContentType", ""),
            "size": head_response.get("ContentLength", 0),
            "last_modified": head_response.get("LastModified"),
            "etag": head_response.get("ETag", ""),
            "expires_in": 1 * 60,
            "error": None,
        }

    except Exception as e:
        image_data = {
            "success": False,
            "file_url": None,
            "error": f"Failed to download file: {str(e)}",
        }

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"image_data": image_data},
    }
    return res


async def post_delete_file(
    request: Request, db: Session, resources: ResourceManager, delete_file: str
):

    # S3 Delete Operation - Platform Provisioned
    resource_id, resource_type = resources.get_resource_info(
        "resource_storage_bc41be2e92c94fd7b8c38a90f2d2fd72"
    )
    api_base_path = resources.get_api_base_path(resource_type)

    try:
        async with httpx.AsyncClient() as client:
            delete_response = await client.delete(
                f"{resources.platform_base_url}{api_base_path}/{resource_id}/files/{delete_file}",
                headers=await resources.get_platform_auth_headers(),
            )

        if delete_response.status_code == 200:
            response_data = delete_response.json()
            # Extract the actual file delete data from the platform response
            file_data = response_data.get("value", {})
            delete_file_image = {
                "success": True,
                "message": response_data.get("message", "File deleted successfully"),
                "file_key": file_data.get("file_key", delete_file),
                "deleted": file_data.get("deleted", True),
                "error": None,
            }
        else:
            delete_file_image = {
                "success": False,
                "message": "Failed to delete file",
                "deleted": False,
                "error": delete_response.text,
            }
    except Exception as e:
        delete_file_image = {
            "success": False,
            "message": "Failed to delete file",
            "deleted": False,
            "error": f"Exception during delete operation: {str(e)}",
        }

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"delete_file_image": delete_file_image},
    }
    return res


async def post_image(
    request: Request, db: Session, resources: ResourceManager, image: UploadFile
):

    # S3 Upload Operation - User Provisioned (Direct SDK)
    try:
        # Get credentials from ResourceManager
        resource_info = resources.get_resource_by_alias(
            "resource_storage_bc41be2e92c94fd7b8c38a90f2d2fd72"
        )
        credentials = resource_info["credentials"]

        # Initialize S3 client with user-provided credentials
        s3_client = boto3.client(
            "s3",
            aws_access_key_id=credentials.get("aws_access_key_id"),
            aws_secret_access_key=credentials.get("aws_secret_access_key"),
            region_name=credentials.get("region", "us-east-1"),
        )

        # Upload file to S3 bucket - stream without loading into memory
        await image.seek(0)  # Reset file pointer
        object_key = f"folder1/{image.filename}"

        # Get bucket name from credentials
        bucket_name = credentials.get("bucket_name", "None")

        # Use underlying file object for streaming (boto3 handles chunked reads)
        content_type = image.content_type or "application/octet-stream"
        expires_in = 3600

        put_response = s3_client.put_object(
            Bucket=bucket_name,
            Key=object_key,
            Body=image.file,
            ContentType=content_type,
            StorageClass="STANDARD",
            Metadata={},
        )
        presigned_url = s3_client.generate_presigned_url(
            "get_object",
            Params={"Bucket": bucket_name, "Key": object_key},
            ExpiresIn=expires_in,
        )

        image_upload = {
            "file_key": object_key,
            "file_url": presigned_url,
            "size": getattr(image.file, "size", None)
            or getattr(image.file, "spool_max_size", 0),
            "etag": put_response.get("ETag", "").strip('"'),
            "content_type": content_type,
            "expires_in": expires_in,
        }
    except ClientError as e:
        image_upload = {"success": False, "error": str(e)}

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"image_upload": image_upload},
    }
    return res

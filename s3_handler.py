"""
AWS S3 handler for image uploads.
Handles uploading images from Telegram to S3 bucket.
"""
import boto3
from botocore.exceptions import ClientError
from config import Config
from typing import Optional
import logging
from io import BytesIO
import uuid
from datetime import datetime

logger = logging.getLogger(__name__)


class S3Handler:
    """Handler for AWS S3 operations."""
    
    def __init__(self):
        """Initialize S3 client."""
        # Validate AWS credentials
        if not Config.AWS_ACCESS_KEY_ID:
            logger.error("AWS_ACCESS_KEY_ID is not set in .env file")
        if not Config.AWS_SECRET_ACCESS_KEY:
            logger.error("AWS_SECRET_ACCESS_KEY is not set in .env file")
        if not Config.S3_BUCKET_NAME:
            logger.error("S3_BUCKET_NAME is not set in .env file")
        
        try:
            self.s3_client = boto3.client(
                's3',
                aws_access_key_id=Config.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=Config.AWS_SECRET_ACCESS_KEY,
                region_name=Config.AWS_REGION
            )
            # Strip leading/trailing slashes from bucket name
            self.bucket_name = Config.S3_BUCKET_NAME.strip('/') if Config.S3_BUCKET_NAME else None
            if Config.S3_BUCKET_NAME and Config.S3_BUCKET_NAME != self.bucket_name:
                logger.warning(
                    f"Bucket name had leading/trailing slashes. "
                    f"Changed from '{Config.S3_BUCKET_NAME}' to '{self.bucket_name}'"
                )
            logger.info(f"S3 client initialized for bucket: {self.bucket_name}, region: {Config.AWS_REGION}")
        except Exception as e:
            logger.error(f"Failed to initialize S3 client: {type(e).__name__}: {str(e)}")
            raise
    
    def upload_image(
        self,
        image_data: bytes,
        file_name: Optional[str] = None,
        folder: str = "telegram_uploads"
    ) -> Optional[str]:
        """
        Upload an image to S3 bucket.
        
        Args:
            image_data: Binary image data
            file_name: Optional custom file name
            folder: S3 folder path
            
        Returns:
            S3 URL of uploaded image, or None if upload failed
        """
        try:
            # Generate unique file name if not provided
            if not file_name:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                unique_id = str(uuid.uuid4())[:8]
                file_name = f"{timestamp}_{unique_id}.jpg"
            
            # Ensure file has extension
            if not any(file_name.lower().endswith(ext) for ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp']):
                file_name = f"{file_name}.jpg"
            
            # Construct S3 key
            s3_key = f"{folder}/{file_name}"
            
            # Detect content type based on file extension
            file_lower = file_name.lower()
            if file_lower.endswith('.png'):
                content_type = 'image/png'
            elif file_lower.endswith(('.jpg', '.jpeg')):
                content_type = 'image/jpeg'
            elif file_lower.endswith('.gif'):
                content_type = 'image/gif'
            elif file_lower.endswith('.webp'):
                content_type = 'image/webp'
            else:
                content_type = 'image/jpeg'  # Default
            
            # Prepare upload parameters
            upload_params = {
                'Bucket': self.bucket_name,
                'Key': s3_key,
                'Body': image_data,
                'ContentType': content_type
            }
            
            # Try to upload with ACL first (for public access)
            # If ACL is not supported by the bucket, retry without it
            try:
                upload_params['ACL'] = 'public-read'
                self.s3_client.put_object(**upload_params)
                logger.info(f"Uploaded with ACL: {s3_key}")
            except ClientError as acl_error:
                error_code = acl_error.response.get('Error', {}).get('Code', '')
                error_message = acl_error.response.get('Error', {}).get('Message', '')
                
                # Check if error is ACL-related
                acl_errors = [
                    'AccessControlListNotSupported',
                    'InvalidRequest',
                    'NotImplemented'
                ]
                
                if any(err in error_code for err in acl_errors) or 'ACL' in error_message or 'acl' in error_message.lower():
                    # ACL not supported, retry without ACL
                    logger.warning(
                        f"Bucket does not support ACLs (Error: {error_code}). "
                        f"Uploading without ACL. Make sure bucket policy allows public access."
                    )
                    upload_params.pop('ACL', None)
                    self.s3_client.put_object(**upload_params)
                    logger.info(f"Uploaded without ACL: {s3_key}")
                else:
                    # Different error, re-raise it
                    raise
            
            # Construct and return public URL
            url = f"https://{self.bucket_name}.s3.{Config.AWS_REGION}.amazonaws.com/{s3_key}"
            logger.info(f"Successfully uploaded image to S3: {url}")
            return url
        
        except ClientError as e:
            error_code = e.response.get('Error', {}).get('Code', 'Unknown')
            error_message = e.response.get('Error', {}).get('Message', str(e))
            logger.error(
                f"AWS S3 ClientError: Code={error_code}, Message={error_message}, "
                f"Bucket={self.bucket_name}, Key={s3_key if 's3_key' in locals() else 'N/A'}"
            )
            return None
        except Exception as e:
            logger.error(
                f"Unexpected error uploading to S3: {type(e).__name__}: {str(e)}, "
                f"Bucket={self.bucket_name}, Key={s3_key if 's3_key' in locals() else 'N/A'}"
            )
            return None
    
    def upload_from_telegram_file(
        self,
        file_obj,
        file_name: Optional[str] = None,
        folder: str = "telegram_uploads"
    ) -> Optional[str]:
        """
        Upload an image from a Telegram file object.
        
        Args:
            file_obj: Telegram file object
            file_name: Optional custom file name
            folder: S3 folder path
            
        Returns:
            S3 URL of uploaded image, or None if upload failed
        """
        try:
            # Download file data
            image_data = file_obj.download_as_bytearray()
            return self.upload_image(bytes(image_data), file_name, folder)
        except Exception as e:
            logger.error(f"Error uploading Telegram file to S3: {str(e)}")
            return None
    
    def upload_validator_image(
        self,
        image_data: bytes,
        validator_name: str,
        image_type: str
    ) -> Optional[str]:
        """
        Upload a validator image to S3 with specific naming convention.
        
        Args:
            image_data: Binary image data
            validator_name: Validator name (will be normalized)
            image_type: Either 'psol' or 'ysol'
            
        Returns:
            S3 URL of uploaded image, or None if upload failed
        """
        try:
            # Normalize validator name: lowercase, replace spaces with underscores
            normalized_name = validator_name.lower().replace(" ", "_")
            
            # Validate image type
            if image_type not in ["psol", "ysol"]:
                logger.error(f"Invalid image_type: {image_type}. Must be 'psol' or 'ysol'")
                return None
            
            # Generate filename: {normalized_name}_{type}.png
            file_name = f"{normalized_name}_{image_type}.png"
            
            # Use validator S3 folder
            from config import Config
            folder = Config.VALIDATOR_S3_FOLDER
            
            # Upload to S3
            return self.upload_image(image_data, file_name, folder)
        
        except Exception as e:
            logger.error(f"Error uploading validator image to S3: {str(e)}")
            return None
    
    async def upload_validator_image_from_telegram(
        self,
        file_obj,
        validator_name: str,
        image_type: str
    ) -> Optional[str]:
        """
        Upload a validator image from Telegram file object with specific naming convention.
        
        Args:
            file_obj: Telegram file object
            validator_name: Validator name (will be normalized)
            image_type: Either 'psol' or 'ysol'
            
        Returns:
            S3 URL of uploaded image, or None if upload failed
        """
        try:
            # Download file data (async method)
            logger.info(f"Downloading image from Telegram for validator: {validator_name}, type: {image_type}")
            image_data = await file_obj.download_as_bytearray()
            logger.info(f"Downloaded {len(image_data)} bytes from Telegram")
            return self.upload_validator_image(bytes(image_data), validator_name, image_type)
        except Exception as e:
            logger.error(
                f"Error uploading validator image from Telegram to S3: {type(e).__name__}: {str(e)}, "
                f"Validator: {validator_name}, Type: {image_type}"
            )
            return None


# Global S3 handler instance
s3_handler = S3Handler()


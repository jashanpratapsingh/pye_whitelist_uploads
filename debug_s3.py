"""
Debug script to test S3 connectivity and upload functionality.
Run this to verify your AWS S3 configuration.
"""
import os
from dotenv import load_dotenv
from config import Config
from s3_handler import s3_handler
import logging

# Set up logging to see detailed errors
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

load_dotenv()

print("="*60)
print("🔍 S3 CONFIGURATION DEBUG CHECK")
print("="*60)

# Check AWS credentials
print("\n1️⃣ AWS Credentials Check:")
aws_key_id = Config.AWS_ACCESS_KEY_ID
aws_secret = Config.AWS_SECRET_ACCESS_KEY
aws_region = Config.AWS_REGION
bucket_name = Config.S3_BUCKET_NAME

if aws_key_id:
    print(f"   ✅ AWS_ACCESS_KEY_ID is set: {aws_key_id[:10]}...{aws_key_id[-4:]}")
else:
    print("   ❌ AWS_ACCESS_KEY_ID is NOT set in .env file")

if aws_secret:
    print(f"   ✅ AWS_SECRET_ACCESS_KEY is set: {'*' * 20}...{aws_secret[-4:]}")
else:
    print("   ❌ AWS_SECRET_ACCESS_KEY is NOT set in .env file")

if aws_region:
    print(f"   ✅ AWS_REGION is set: {aws_region}")
else:
    print("   ⚠️  AWS_REGION is not set, using default: us-east-1")

if bucket_name:
    print(f"   ✅ S3_BUCKET_NAME is set: {bucket_name}")
else:
    print("   ❌ S3_BUCKET_NAME is NOT set in .env file")

# Check validator S3 folder
print("\n2️⃣ Validator S3 Configuration:")
validator_folder = Config.VALIDATOR_S3_FOLDER
print(f"   ✅ VALIDATOR_S3_FOLDER: {validator_folder}")

# Test S3 client initialization
print("\n3️⃣ S3 Client Test:")
try:
    import boto3
    from botocore.exceptions import ClientError, NoCredentialsError
    
    s3_client = boto3.client(
        's3',
        aws_access_key_id=aws_key_id,
        aws_secret_access_key=aws_secret,
        region_name=aws_region or 'us-east-1'
    )
    print("   ✅ S3 client created successfully")
    
    # Test bucket access
    if bucket_name:
        # Strip leading/trailing slashes (same as s3_handler does)
        bucket_name_clean = bucket_name.strip('/')
        if bucket_name != bucket_name_clean:
            print(f"   ⚠️  Bucket name has leading/trailing slashes")
            print(f"      Original: '{bucket_name}'")
            print(f"      Cleaned: '{bucket_name_clean}'")
            print(f"      (This will be auto-corrected in the bot)")
        
        try:
            print(f"\n4️⃣ Testing bucket access: {bucket_name_clean}")
            s3_client.head_bucket(Bucket=bucket_name_clean)
            print("   ✅ Bucket exists and is accessible")
            
            # List some objects to verify permissions
            try:
                response = s3_client.list_objects_v2(Bucket=bucket_name, MaxKeys=5)
                print(f"   ✅ Can list objects in bucket")
                if 'Contents' in response:
                    print(f"   📁 Found {len(response['Contents'])} objects (showing first 5)")
                else:
                    print("   📁 Bucket is empty")
            except ClientError as e:
                error_code = e.response.get('Error', {}).get('Code', 'Unknown')
                print(f"   ⚠️  Cannot list objects: {error_code}")
                print(f"      This might be okay if you only need upload permissions")
            
            # Test write permission with a small test file
            print(f"\n5️⃣ Testing write permission...")
            test_key = f"{validator_folder}/test_upload.txt"
            try:
                s3_client.put_object(
                    Bucket=bucket_name_clean,
                    Key=test_key,
                    Body=b"test content",
                    ContentType='text/plain'
                )
                print(f"   ✅ Can upload to bucket!")
                print(f"   ✅ Test file uploaded: {test_key}")
                
                # Clean up test file
                try:
                    s3_client.delete_object(Bucket=bucket_name_clean, Key=test_key)
                    print(f"   ✅ Test file deleted (cleanup successful)")
                except Exception as e:
                    print(f"   ⚠️  Could not delete test file (not critical): {e}")
                    
            except ClientError as e:
                error_code = e.response.get('Error', {}).get('Code', 'Unknown')
                error_msg = e.response.get('Error', {}).get('Message', str(e))
                print(f"   ❌ Cannot upload to bucket!")
                print(f"      Error Code: {error_code}")
                print(f"      Error Message: {error_msg}")
                print(f"\n   💡 Possible issues:")
                print(f"      - IAM user doesn't have s3:PutObject permission")
                print(f"      - Bucket policy doesn't allow uploads")
                print(f"      - Bucket name is incorrect")
                
        except ClientError as e:
            error_code = e.response.get('Error', {}).get('Code', 'Unknown')
            error_msg = e.response.get('Error', {}).get('Message', str(e))
            print(f"   ❌ Cannot access bucket!")
            print(f"      Error Code: {error_code}")
            print(f"      Error Message: {error_msg}")
            print(f"\n   💡 Possible issues:")
            if error_code == '404':
                print(f"      - Bucket '{bucket_name}' does not exist")
                print(f"      - Check bucket name in .env file")
            elif error_code == '403':
                print(f"      - Access denied (check IAM permissions)")
                print(f"      - Check bucket policy")
            else:
                print(f"      - Check AWS credentials")
                print(f"      - Check bucket name and region")
                
        except Exception as e:
            print(f"   ❌ Unexpected error: {type(e).__name__}: {str(e)}")
            
except NoCredentialsError:
    print("   ❌ AWS credentials not found or invalid")
    print("   💡 Check your AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY in .env")
except Exception as e:
    print(f"   ❌ Failed to create S3 client: {type(e).__name__}: {str(e)}")

print("\n" + "="*60)
print("📝 TROUBLESHOOTING TIPS:")
print("="*60)
print("\nIf uploads are failing:")
print("1. Verify AWS credentials are correct in .env")
print("2. Check IAM user has these permissions:")
print("   - s3:PutObject")
print("   - s3:GetObject (optional, for reading)")
print("   - s3:DeleteObject (optional, for cleanup)")
print("3. Check bucket name matches exactly (case-sensitive)")
print("4. Verify bucket exists in the specified region")
print("5. Check bucket policy allows uploads from your IAM user")
print("\n" + "="*60)


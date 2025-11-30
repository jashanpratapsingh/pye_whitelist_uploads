"""
Script to inspect Supabase and AWS structure.
Run this to understand your current setup and share the output.
"""
import os
from dotenv import load_dotenv
from supabase import create_client
import boto3
from botocore.exceptions import ClientError
import json

load_dotenv()

def inspect_supabase():
    """Inspect Supabase structure."""
    print("=" * 60)
    print("SUPABASE STRUCTURE INSPECTION")
    print("=" * 60)
    
    try:
        supabase_url = os.getenv("SUPABASE_URL")
        supabase_key = os.getenv("SUPABASE_KEY")
        
        if not supabase_url or not supabase_key:
            print("❌ Missing Supabase credentials in .env file")
            return
        
        client = create_client(supabase_url, supabase_key)
        
        # Try to get table structure by querying with limit 0 or checking schema
        print("\n📊 Checking for 'stakes' table...")
        
        try:
            # Try to get a sample entry to understand structure
            response = client.table("stakes").select("*").limit(1).execute()
            
            if response.data and len(response.data) > 0:
                print("\n✅ Found 'stakes' table with sample data:")
                print(json.dumps(response.data[0], indent=2))
                
                # Get all columns from the sample
                print("\n📋 Detected columns:")
                for key in response.data[0].keys():
                    value = response.data[0][key]
                    value_type = type(value).__name__
                    print(f"  - {key}: {value_type}")
            else:
                print("✅ 'stakes' table exists but is empty")
                print("   (This is fine - we can work with the expected structure)")
        
        except Exception as e:
            print(f"❌ Error accessing 'stakes' table: {str(e)}")
            print("\n💡 Possible issues:")
            print("   - Table name might be different")
            print("   - Table might not exist yet")
            print("   - API key might not have correct permissions")
        
        # Try to list all tables (if possible)
        print("\n🔍 Attempting to list available tables...")
        # Note: Supabase Python client doesn't have a direct way to list tables
        # We'll need to try common table names or check the error message
        
    except Exception as e:
        print(f"❌ Error connecting to Supabase: {str(e)}")
        print("\n💡 Please check:")
        print("   - SUPABASE_URL is correct")
        print("   - SUPABASE_KEY is correct")
        print("   - Internet connection")


def inspect_aws_s3():
    """Inspect AWS S3 structure."""
    print("\n" + "=" * 60)
    print("AWS S3 STRUCTURE INSPECTION")
    print("=" * 60)
    
    try:
        aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
        aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
        aws_region = os.getenv("AWS_REGION", "us-east-1")
        bucket_name = os.getenv("S3_BUCKET_NAME")
        
        if not all([aws_access_key, aws_secret_key, bucket_name]):
            print("❌ Missing AWS credentials in .env file")
            return
        
        s3_client = boto3.client(
            's3',
            aws_access_key_id=aws_access_key,
            aws_secret_access_key=aws_secret_key,
            region_name=aws_region
        )
        
        print(f"\n🪣 Checking bucket: {bucket_name}")
        
        try:
            # Check if bucket exists and is accessible
            s3_client.head_bucket(Bucket=bucket_name)
            print("✅ Bucket exists and is accessible")
            
            # List some objects to understand structure
            print("\n📁 Checking existing objects (first 10)...")
            response = s3_client.list_objects_v2(Bucket=bucket_name, MaxKeys=10)
            
            if 'Contents' in response and response['Contents']:
                print(f"\n   Found {len(response['Contents'])} objects (showing first 10):")
                for obj in response['Contents']:
                    print(f"   - {obj['Key']} ({obj['Size']} bytes)")
                
                # Check folder structure
                folders = set()
                for obj in response['Contents']:
                    if '/' in obj['Key']:
                        folder = obj['Key'].split('/')[0]
                        folders.add(folder)
                
                if folders:
                    print(f"\n📂 Detected folders: {', '.join(folders)}")
            else:
                print("   Bucket is empty (this is fine)")
            
            # Check bucket permissions
            print("\n🔐 Checking bucket permissions...")
            try:
                acl = s3_client.get_bucket_acl(Bucket=bucket_name)
                print("   ACL retrieved successfully")
            except Exception as e:
                print(f"   ⚠️  Could not retrieve ACL: {str(e)}")
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == '404':
                print(f"❌ Bucket '{bucket_name}' not found")
            elif error_code == '403':
                print(f"❌ Access denied to bucket '{bucket_name}'")
                print("   Check IAM permissions")
            else:
                print(f"❌ Error accessing bucket: {str(e)}")
        
    except Exception as e:
        print(f"❌ Error connecting to AWS: {str(e)}")
        print("\n💡 Please check:")
        print("   - AWS credentials are correct")
        print("   - AWS_REGION is correct")
        print("   - S3_BUCKET_NAME is correct")


def generate_structure_report():
    """Generate a complete structure report."""
    print("\n" + "=" * 60)
    print("GENERATING STRUCTURE REPORT")
    print("=" * 60)
    
    inspect_supabase()
    inspect_aws_s3()
    
    print("\n" + "=" * 60)
    print("NEXT STEPS")
    print("=" * 60)
    print("\n1. Review the output above")
    print("2. Share this output with the developer")
    print("3. If 'stakes' table doesn't exist, we'll need to create it")
    print("4. If table structure is different, we'll adjust the bot code")
    print("\n✅ Run this script with: python inspect_structure.py")


if __name__ == "__main__":
    generate_structure_report()


import os
import boto3

# 1. AWS Configuration
AWS_ACCESS_KEY = "YOUR_ACCESS_KEY_ID"
AWS_SECRET_KEY = "YOUR_SECRET_ACCESS_KEY"
BUCKET_NAME = "YOUR_BUCKET_NAME"          # e.g., 'priyanka-credit-risk-project-2026'
REGION_NAME = "us-east-1"                 # Change if you picked a different region

# 2. Path details
LOCAL_FOLDER = "engineered_loans.parquet"
S3_FOLDER = "engineered_loans.parquet"

# 3. Connect to AWS S3 using Boto3
print("Connecting to AWS S3...")
s3_client = boto3.client(
    "s3",
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
    region_name=REGION_NAME
)

# 4. Upload every file inside the Parquet directory
print(f"Starting upload to S3 bucket: '{BUCKET_NAME}'...\n")

for root, dirs, files in os.walk(LOCAL_FOLDER):
    for file in files:
        # Get local file location
        local_file_path = os.path.join(root, file)
        
        # Build the destination path inside S3
        relative_path = os.path.relpath(local_file_path, LOCAL_FOLDER)
        s3_file_path = os.path.join(S3_FOLDER, relative_path).replace("\\", "/")

        print(f"Uploading: {file}  -->  s3://{BUCKET_NAME}/{s3_file_path}")
        s3_client.upload_file(local_file_path, BUCKET_NAME, s3_file_path)

print("\nSUCCESS: All engineered Parquet files are now stored safely in AWS S3!")
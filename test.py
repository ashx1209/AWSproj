from dotenv import load_dotenv
import boto3

load_dotenv()  # reads .env in the current working directory into environment variables

BUCKET_NAME = "ash-aws-proj"
REGION_NAME = "ap-southeast-2"

# No aws_access_key_id / aws_secret_access_key passed here on purpose —
# boto3 finds them itself from the AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY
# environment variables that load_dotenv() just set.
s3_client = boto3.client("s3", region_name=REGION_NAME)

try:
    response = s3_client.list_buckets()
    print("Connected successfully with the new key. Buckets visible to this key:")
    for bucket in response["Buckets"]:
        print(f" - {bucket['Name']}")

    s3_client.head_bucket(Bucket=BUCKET_NAME)
    print(f"\nConfirmed read access to target bucket: {BUCKET_NAME}")

except Exception as e:
    print("Connection FAILED:", e)
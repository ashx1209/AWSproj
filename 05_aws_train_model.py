import boto3
import os
from dotenv import load_dotenv
import sagemaker
from sagemaker.xgboost import XGBoost
from sagemaker.inputs import TrainingInput

load_dotenv()

# 1. AWS Configuration (Use the exact same keys from 04_upload_to_s3.py)
# AWS_ACCESS_KEY = "PASTE_YOUR_ACCESS_KEY_HERE"
# AWS_SECRET_KEY = "PASTE_YOUR_SECRET_KEY_HERE"
# REGION = "us-east-1"
ROLE_ARN = os.getenv("ROLE_ARN")

bucket_name = os.environ["BUCKET_NAME"]
s3_data_uri = f's3://{bucket_name}/engineered_loans.parquet'
output_path = f's3://{bucket_name}/model_artifacts'

print("Authenticating with AWS...")
# 2. Create a session using your IAM User keys
boto_session = boto3.Session()
session = sagemaker.Session(boto_session=boto_session)

print("Configuring Managed Training Job...")
# 3. Define the Managed Training Estimator
xgb_estimator = XGBoost(
    entry_point='train_script.py',
    framework_version='1.7-1',
    role=ROLE_ARN,
    instance_count=1,
    instance_type='ml.m5.xlarge',
    output_path=output_path,
    hyperparameters={
        'n_estimators': 300,
        'max_depth': 6,
        'learning_rate': 0.05
    },
    sagemaker_session=session
)

print("Triggering Remote Training Job in AWS...")
# 4. Start the job!
train_input = TrainingInput(s3_data_uri, content_type='application/x-parquet')
xgb_estimator.fit({'train': train_input})

print(f"\nSuccess! Trained model artifacts are stored at: {xgb_estimator.model_data}")
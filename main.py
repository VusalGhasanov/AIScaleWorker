import os
import requests
import time
import boto3
from botocore.exceptions import NoCredentialsError

# Configuration (These should be set as Environment Variables on Vast.ai)
API_BASE_URL = os.getenv('API_BASE_URL', 'https://your-laravel-site.com/api')
API_TOKEN = os.getenv('API_TOKEN', '') # If using Sanctum/Token
S3_BUCKET = os.getenv('AWS_BUCKET', '')
S3_ACCESS_KEY = os.getenv('AWS_ACCESS_KEY_ID', '')
S3_SECRET_KEY = os.getenv('AWS_SECRET_ACCESS_KEY', '')
S3_REGION = os.getenv('AWS_DEFAULT_REGION', 'us-east-1')

s3_client = boto3.client(
    's3',
    aws_access_key_id=S3_ACCESS_KEY,
    aws_secret_access_key=S3_SECRET_KEY,
    region_name=S3_REGION
)

def get_pending_jobs():
    try:
        response = requests.get(f"{API_BASE_URL}/recognition/pending")
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        print(f"Error fetching jobs: {e}")
    return []

def complete_job(job_id, result):
    try:
        response = requests.post(
            f"{API_BASE_URL}/recognition/complete/{job_id}",
            json={"result": result}
        )
        return response.status_code == 200
    except Exception as e:
        print(f"Error completing job {job_id}: {e}")
    return False

def process_image(image_path):
    # This is where the AI model (e.g. YOLO) would run
    # Mocking a result for now
    print(f"Processing image: {image_path}")
    
    # Simulate processing time
    time.sleep(2)
    
    return {
        "product_name": "Nümunə Məhsul",
        "confidence": 98.5,
        "processed_at": time.strftime("%Y-%m-%d %H:%M:%S")
    }

def main():
    print("AI Worker started. Checking for jobs...")
    
    jobs = get_pending_jobs()
    
    if not jobs:
        print("No pending jobs found.")
        return

    for job in jobs:
        job_id = job['id']
        s3_path = job['image_path']
        local_path = f"temp_{job_id}.jpg"
        
        try:
            print(f"Downloading {s3_path} from S3...")
            s3_client.download_file(S3_BUCKET, s3_path, local_path)
            
            result = process_image(local_path)
            
            if complete_job(job_id, result):
                print(f"Job {job_id} completed successfully.")
            
            # Clean up
            if os.path.exists(local_path):
                os.remove(local_path)
                
        except Exception as e:
            print(f"Failed to process job {job_id}: {e}")

if __name__ == "__main__":
    main()

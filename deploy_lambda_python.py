import boto3
import zipfile
import io
import json

FUNCTION_NAME = "video-agent-lambda"
ROLE_NAME = "video-agent-lambda-role"

def deploy_lambda():
    lambda_client = boto3.client('lambda', region_name='us-east-1')
    
    # Create zip package
    print("📦 Creating Lambda package...")
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zipf:
        zipf.write('lambda_function.py', 'lambda_function.py')
    
    zip_buffer.seek(0)
    zip_content = zip_buffer.read()
    
    # Update Lambda function
    print("⬆️  Updating Lambda function...")
    try:
        response = lambda_client.update_function_code(
            FunctionName=FUNCTION_NAME,
            ZipFile=zip_content
        )
        print(f"✅ Lambda updated: {response['FunctionArn']}")
    except Exception as e:
        print(f"❌ Update failed: {e}")
        return
    
    # Add S3 permissions to Lambda role
    print("🔐 Adding S3 permissions...")
    iam = boto3.client('iam')
    try:
        iam.attach_role_policy(
            RoleName=ROLE_NAME,
            PolicyArn='arn:aws:iam::aws:policy/AmazonS3FullAccess'
        )
        print("✅ S3 permissions added")
    except:
        print("⚠️  S3 permissions already attached")
    
    print("\n✅ Lambda 배포 완료!")
    print(f"API: https://f71s1zm51j.execute-api.us-east-1.amazonaws.com")

if __name__ == "__main__":
    deploy_lambda()

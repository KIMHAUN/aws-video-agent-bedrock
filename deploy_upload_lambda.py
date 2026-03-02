import boto3
import zipfile
import io
import json

FUNCTION_NAME = "video-upload-lambda"
ROLE_ARN = "arn:aws:iam::715428147916:role/video-agent-lambda-role"

lambda_client = boto3.client('lambda', region_name='us-east-1')

print("Creating upload Lambda package...")
zip_buffer = io.BytesIO()
with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zipf:
    zipf.write('lambda_upload.py', 'lambda_function.py')

zip_buffer.seek(0)
zip_content = zip_buffer.read()

try:
    print("Creating Lambda function...")
    response = lambda_client.create_function(
        FunctionName=FUNCTION_NAME,
        Runtime='python3.11',
        Role=ROLE_ARN,
        Handler='lambda_function.lambda_handler',
        Code={'ZipFile': zip_content},
        Timeout=900,
        MemorySize=1024
    )
    print(f"Created: {response['FunctionArn']}")
except lambda_client.exceptions.ResourceConflictException:
    print("Updating existing function...")
    response = lambda_client.update_function_code(
        FunctionName=FUNCTION_NAME,
        ZipFile=zip_content
    )
    print(f"Updated: {response['FunctionArn']}")

# Create API Gateway
apigw = boto3.client('apigatewayv2', region_name='us-east-1')

try:
    api = apigw.create_api(
        Name='video-upload-api',
        ProtocolType='HTTP',
        Target=response['FunctionArn']
    )
    api_id = api['ApiId']
    api_endpoint = api['ApiEndpoint']
    
    # Add Lambda permission
    lambda_client.add_permission(
        FunctionName=FUNCTION_NAME,
        StatementId='apigateway-invoke',
        Action='lambda:InvokeFunction',
        Principal='apigateway.amazonaws.com',
        SourceArn=f"arn:aws:execute-api:us-east-1:715428147916:{api_id}/*"
    )
    
    print(f"\nUpload API: {api_endpoint}")
except:
    print("\nAPI already exists or permission already added")

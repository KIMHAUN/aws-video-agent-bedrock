import json
import boto3

AGENT_ARN = "arn:aws:bedrock-agentcore:us-east-1:715428147916:runtime/ameowzon_pegasus_agent-CZ4ONw2Pxu"

def lambda_handler(event, context):
    try:
        if isinstance(event.get('body'), str):
            body = json.loads(event['body']) if event.get('body') else {}
        else:
            body = event.get('body', {})
    except:
        return {'statusCode': 400, 'body': json.dumps({'error': 'Invalid JSON'})}
    
    # Extract parameters
    bucket_name = body.get('bucket_name', 'media-video-agent-videos-715428147916-us-east-1')
    video_key = body.get('video_key', '')
    keyword = body.get('keyword', '')
    
    if not video_key or not keyword:
        return {'statusCode': 400, 'body': json.dumps({'error': 'video_key and keyword required'})}
    
    # Build prompt
    prompt = f"Analyze the video '{video_key}' in bucket '{bucket_name}'. Does it contain '{keyword}'? Respond in this exact format: 'Probability: [0-100]% - Reason: [brief explanation]'"
    
    try:
        client = boto3.client('bedrock-agentcore', region_name='us-east-1')
        response = client.invoke_agent_runtime(
            agentRuntimeArn=AGENT_ARN,
            qualifier='DEFAULT',
            payload=json.dumps({'prompt': prompt})
        )
        
        result = ''
        for chunk in response['response']:
            result += chunk.decode('utf-8')
        
        return {
            'statusCode': 200,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({'response': result})
        }
    except Exception as e:
        import traceback
        print(f"Error: {traceback.format_exc()}")
        return {'statusCode': 500, 'body': json.dumps({'error': str(e)})}

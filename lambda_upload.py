import json
import boto3
import base64

BUCKET_NAME = "media-video-agent-videos-715428147916-us-east-1"

def lambda_handler(event, context):
    try:
        if isinstance(event.get('body'), str):
            body = json.loads(event['body']) if event.get('body') else {}
        else:
            body = event.get('body', {})
    except:
        return {'statusCode': 400, 'body': json.dumps({'error': 'Invalid JSON'})}
    
    video_base64 = body.get('video_base64', '')
    filename = body.get('filename', 'video.mp4')
    
    if not video_base64:
        return {'statusCode': 400, 'body': json.dumps({'error': 'video_base64 required'})}
    
    try:
        s3 = boto3.client('s3')
        video_bytes = base64.b64decode(video_base64)
        
        s3.put_object(
            Bucket=BUCKET_NAME,
            Key=filename,
            Body=video_bytes,
            ContentType='video/mp4'
        )
        
        return {
            'statusCode': 200,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({
                'success': True,
                'bucket': BUCKET_NAME,
                'key': filename,
                'size': len(video_bytes)
            })
        }
    except Exception as e:
        import traceback
        print(f"Error: {traceback.format_exc()}")
        return {'statusCode': 500, 'body': json.dumps({'error': str(e)})}

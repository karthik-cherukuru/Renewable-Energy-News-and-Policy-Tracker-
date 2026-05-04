import json
import os
import boto3
from boto3.dynamodb.conditions import Key

dynamodb = boto3.resource('dynamodb')
TABLE_NAME = os.environ.get('TABLE_NAME')

def lambda_handler(event, context):
    print("API Event: ", json.dumps(event))
    
    # Enable CORS
    headers = {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Headers": "Content-Type,Authorization",
        "Access-Control-Allow-Methods": "OPTIONS,POST,GET"
    }
    
    http_method = event.get('requestContext', {}).get('http', {}).get('method', '')
    path = event.get('requestContext', {}).get('http', {}).get('path', '')
    
    if http_method == 'OPTIONS':
        return {
            'statusCode': 200,
            'headers': headers,
            'body': ''
        }
        
    table = dynamodb.Table(TABLE_NAME)
    
    if True: # Always serve policies from this endpoint regardless of API Gateway stage path mapping
        try:
            # For simplicity, scanning. In production, use query with specific GSI/partition keys
            response = table.scan(Limit=50)
            items = response.get('Items', [])
            
            # Format response
            policies = []
            for item in items:
                policy_data = json.loads(item.get('data', '{}'))
                policies.append(policy_data)
                
            # Sort by timestamp descending
            policies.sort(key=lambda x: x.get('published_at', ''), reverse=True)
            
            return {
                'statusCode': 200,
                'headers': headers,
                'body': json.dumps(policies)
            }
        except Exception as e:
            print(f"Error fetching policies: {e}")
            return {
                'statusCode': 500,
                'headers': headers,
                'body': json.dumps({'error': 'Failed to fetch policies'})
            }
            
    return {
        'statusCode': 404,
        'headers': headers,
        'body': json.dumps({'error': 'Not found'})
    }

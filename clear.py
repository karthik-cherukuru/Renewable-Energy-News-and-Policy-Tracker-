import boto3
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('RenewableEnergyPolicies')
scan = table.scan()
with table.batch_writer() as batch:
    for item in scan.get('Items', []):
        batch.delete_item(Key={'country': item['country'], 'timestamp': item['timestamp']})
print('Table cleared!')

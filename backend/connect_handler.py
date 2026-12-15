import time, boto3
from datetime import datetime, timezone

conn_table = boto3.resource('dynamodb').Table('Connections')

def lambda_handler(event, context):
    conn_id = event['requestContext']['connectionId']
    params = event.get('queryStringParameters') or {}
    poll_id = params.get('pollId', 'unassigned')
    conn_table.put_item(Item={
        'connectionId': conn_id,
        'pollId': poll_id,
        'connectedAt': datetime.now(timezone.utc).isoformat(),
        'ttl': int(time.time()) + 86400
    })
    return {'statusCode': 200}

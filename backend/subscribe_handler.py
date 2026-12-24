import json, boto3

conn_table = boto3.resource('dynamodb').Table('Connections')

def lambda_handler(event, context):
    conn_id = event['requestContext']['connectionId']
    try:
        body = json.loads(event.get('body') or '{}')
    except ValueError:
        return {'statusCode': 400, 'body': 'Invalid JSON'}

    poll_id = str(body.get('pollId') or '').strip()
    if not poll_id:
        return {'statusCode': 400, 'body': 'Missing pollId'}

    conn_table.update_item(
        Key={'connectionId': conn_id},
        UpdateExpression='SET pollId = :pid',
        ExpressionAttributeValues={':pid': poll_id}
    )
    print(f"[INFO] WS subscribed: {conn_id} -> pollId={poll_id}")
    return {'statusCode': 200}

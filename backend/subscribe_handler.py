import json, boto3

conn_table = boto3.resource('dynamodb').Table('Connections')

def lambda_handler(event, context):
    conn_id = event['requestContext']['connectionId']
    body = json.loads(event.get('body') or '{}')
    poll_id = body.get('pollId')
    if not poll_id:
        return {'statusCode': 400, 'body': 'Missing pollId'}

    # Cập nhật lại pollId mà connectionId này đang xem trong bảng Connections
    conn_table.update_item(
        Key={'connectionId': conn_id},
        UpdateExpression='SET pollId = :pid',
        ExpressionAttributeValues={':pid': poll_id}
    )
    return {'statusCode': 200}

import boto3

conn_table = boto3.resource('dynamodb').Table('Connections')

def lambda_handler(event, context):
    conn_id = event['requestContext']['connectionId']
    conn_table.delete_item(Key={'connectionId': conn_id})
    print(f"[INFO] WS disconnected: {conn_id}")
    return {'statusCode': 200}

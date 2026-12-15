import json, os, boto3
from boto3.dynamodb.conditions import Key

conn_table = boto3.resource('dynamodb').Table('Connections')

def lambda_handler(event, context):
    apigw = boto3.client('apigatewaymanagementapi', endpoint_url=os.environ['WS_ENDPOINT'])

    for record in event.get('Records', []):
        if record['eventName'] not in ('INSERT', 'MODIFY'):
            continue
        new_img = record['dynamodb']['NewImage']
        poll_id = new_img['pollId']['S']
        counts = {k: int(v['N']) for k, v in new_img['counts']['M'].items()}
        payload = json.dumps({'pollId': poll_id, 'counts': counts}).encode('utf-8')

        conns = conn_table.query(
            IndexName='pollId-index',
            KeyConditionExpression=Key('pollId').eq(poll_id)
        ).get('Items', [])

        for c in conns:
            cid = c['connectionId']
            try:
                apigw.post_to_connection(ConnectionId=cid, Data=payload)
            except apigw.exceptions.GoneException:
                conn_table.delete_item(Key={'connectionId': cid})

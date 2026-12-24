import json, os, boto3
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

conn_table = boto3.resource('dynamodb').Table('Connections')
WS_ENDPOINT = os.environ['WS_ENDPOINT'].rstrip('/')
apigw = boto3.client('apigatewaymanagementapi', endpoint_url=WS_ENDPOINT)

def lambda_handler(event, context):
    for record in event.get('Records', []):
        if record.get('eventName') not in ('INSERT', 'MODIFY'):
            continue

        new_img = record.get('dynamodb', {}).get('NewImage', {})
        if 'pollId' not in new_img or 'counts' not in new_img:
            continue

        try:
            poll_id = new_img['pollId']['S']
            counts = {k: int(v['N']) for k, v in new_img['counts']['M'].items()}
        except (KeyError, ValueError, TypeError) as e:
            print(f"[ERROR] Invalid stream record: {e}")
            continue

        payload = json.dumps({'pollId': poll_id, 'counts': counts}).encode('utf-8')

        # Query có phân trang qua GSI pollId-index để không sót kết nối khi đông người dùng
        conns = []
        query_kwargs = {
            'IndexName': 'pollId-index',
            'KeyConditionExpression': Key('pollId').eq(poll_id)
        }
        while True:
            res = conn_table.query(**query_kwargs)
            conns.extend(res.get('Items', []))
            if 'LastEvaluatedKey' not in res:
                break
            query_kwargs['ExclusiveStartKey'] = res['LastEvaluatedKey']

        sent_count = 0
        for c in conns:
            cid = c['connectionId']
            try:
                apigw.post_to_connection(ConnectionId=cid, Data=payload)
                sent_count += 1
            except apigw.exceptions.GoneException:
                conn_table.delete_item(Key={'connectionId': cid})
            except ClientError as e:
                print(f"[WARN] Failed to push to {cid}: {e}")

        print(f"[INFO] pollId={poll_id} pushed={sent_count}/{len(conns)}")

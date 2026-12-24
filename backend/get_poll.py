import json, boto3
from decimal import Decimal

polls_table = boto3.resource('dynamodb').Table('Polls')

CORS_HEADERS = {
    'Content-Type': 'application/json',
    'Access-Control-Allow-Origin': 'http://voting-web-24110360-24110351.s3-website-us-east-1.amazonaws.com',
    'Access-Control-Allow-Headers': 'Content-Type,Authorization',
    'Access-Control-Allow-Methods': 'GET,POST,PUT,OPTIONS'
}

def _json_default(obj):
    if isinstance(obj, Decimal):
        return int(obj)
    return str(obj)

def lambda_handler(event, context):
    items = []
    scan_kwargs = {}
    while True:
        res = polls_table.scan(**scan_kwargs)
        items.extend(res.get('Items', []))
        if 'LastEvaluatedKey' not in res:
            break
        scan_kwargs['ExclusiveStartKey'] = res['LastEvaluatedKey']

    # Sắp xếp cuộc bình chọn mới nhất lên đầu
    items.sort(key=lambda x: x.get('createdAt', ''), reverse=True)
    return {
        'statusCode': 200,
        'headers': CORS_HEADERS,
        'body': json.dumps({'polls': items}, default=_json_default, ensure_ascii=False)
    }

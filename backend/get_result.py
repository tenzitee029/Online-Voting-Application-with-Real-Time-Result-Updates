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

def _resp(code, payload):
    return {
        'statusCode': code,
        'headers': CORS_HEADERS,
        'body': json.dumps(payload, default=_json_default, ensure_ascii=False)
    }

def lambda_handler(event, context):
    poll_id = (event.get('pathParameters') or {}).get('pollId')
    if not poll_id:
        return _resp(400, {'error': 'Thiếu pollId trên đường dẫn'})

    item = polls_table.get_item(Key={'pollId': poll_id}).get('Item')
    if not item:
        return _resp(404, {'error': 'Không tìm thấy cuộc bình chọn'})
    return _resp(200, {
        'pollId': poll_id,
        'title': item.get('title'),
        'counts': item.get('counts', {}),
        'status': item.get('status', 'OPEN')
    })
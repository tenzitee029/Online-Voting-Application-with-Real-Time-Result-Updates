import json, boto3
from decimal import Decimal

polls_table = boto3.resource('dynamodb').Table('Polls')

# Chuyển kiểu số Decimal của DynamoDB sang int khi trả JSON
def _json_default(obj):
    if isinstance(obj, Decimal):
        return int(obj)
    return str(obj)

def lambda_handler(event, context):
    # Truy vấn bảng Polls theo pollId
    poll_id = event['pathParameters']['pollId']
    item = polls_table.get_item(Key={'pollId': poll_id}).get('Item')
    if not item:
        return {
            'statusCode': 404,
            'headers': {'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({'error': 'Không tìm thấy cuộc bình chọn'})
        }
    return {
        'statusCode': 200,
        'headers': {'Access-Control-Allow-Origin': '*'},
        'body': json.dumps({
            'pollId': poll_id,
            'title': item.get('title'),
            'counts': item.get('counts', {}),
            'status': item.get('status', 'OPEN')
        }, default=_json_default)
    }
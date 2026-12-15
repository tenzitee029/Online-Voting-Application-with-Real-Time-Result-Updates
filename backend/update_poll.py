import json, boto3
from decimal import Decimal

polls_table = boto3.resource('dynamodb').Table('Polls')

def _json_default(obj):
    if isinstance(obj, Decimal):
        return int(obj)
    return str(obj)

def lambda_handler(event, context):
    poll_id = event['pathParameters']['pollId']
    body = json.loads(event.get('body') or '{}')
    status = body.get('status')
    title = body.get('title')

    expr_parts, attr_names, attr_vals = [], {}, {}
    if status in ('OPEN', 'CLOSED'):
        expr_parts.append('#st = :st')
        attr_names['#st'] = 'status'
        attr_vals[':st'] = status
    if title:
        expr_parts.append('#tt = :tt')
        attr_names['#tt'] = 'title'
        attr_vals[':tt'] = title

    if not expr_parts:
        return {
            'statusCode': 400,
            'headers': {'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({'error': 'Không có dữ liệu hợp lệ để cập nhật'})
        }

    res = polls_table.update_item(
        Key={'pollId': poll_id},
        UpdateExpression='SET ' + ', '.join(expr_parts),
        ExpressionAttributeNames=attr_names,
        ExpressionAttributeValues=attr_vals,
        ReturnValues='ALL_NEW'
    )
    return {
        'statusCode': 200,
        'headers': {'Access-Control-Allow-Origin': '*'},
        'body': json.dumps(res['Attributes'], default=_json_default)
    }

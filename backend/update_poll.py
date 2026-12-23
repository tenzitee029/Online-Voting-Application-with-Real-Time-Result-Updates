import json, boto3
from decimal import Decimal

polls_table = boto3.resource('dynamodb').Table('Polls')

# Chuyển kiểu số Decimal của DynamoDB sang int khi trả JSON
def _json_default(obj):
    if isinstance(obj, Decimal):
        return int(obj)
    return str(obj)

def lambda_handler(event, context):
    # Lấy pollId trên URL và dữ liệu cần sửa trong body
    poll_id = event['pathParameters']['pollId']
    body = json.loads(event.get('body') or '{}')
    status = body.get('status')
    title = body.get('title')
    # Xây dựng động biểu thức cập nhật SET cho các trường hợp lệ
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
    # Cập nhật bảng Polls và trả về toàn bộ bản ghi mới (ALL_NEW)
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

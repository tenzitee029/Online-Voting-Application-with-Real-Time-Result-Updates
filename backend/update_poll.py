import json, boto3
from decimal import Decimal
from botocore.exceptions import ClientError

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

    try:
        body = json.loads(event.get('body') or '{}')
    except ValueError:
        return _resp(400, {'error': 'JSON không hợp lệ'})

    status = body.get('status')
    title = str(body.get('title') or '').strip()
    if title and len(title) > 200:
        return _resp(400, {'error': 'Tiêu đề tối đa 200 ký tự'})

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
        return _resp(400, {'error': 'Không có dữ liệu hợp lệ để cập nhật'})

    try:
        res = polls_table.update_item(
            Key={'pollId': poll_id},
            UpdateExpression='SET ' + ', '.join(expr_parts),
            ConditionExpression='attribute_exists(pollId)',
            ExpressionAttributeNames=attr_names,
            ExpressionAttributeValues=attr_vals,
            ReturnValues='ALL_NEW'
        )
    except ClientError as e:
        if e.response['Error']['Code'] == 'ConditionalCheckFailedException':
            return _resp(404, {'error': 'Không tìm thấy cuộc bình chọn'})
        raise

    print(f"[INFO] Updated pollId={poll_id} status={status}")
    return _resp(200, res['Attributes'])

import json, uuid, boto3
from datetime import datetime, timezone

polls_table = boto3.resource('dynamodb').Table('Polls')

CORS_HEADERS = {
    'Content-Type': 'application/json',
    'Access-Control-Allow-Origin': 'http://voting-web-24110360-24110351.s3-website-us-east-1.amazonaws.com',
    'Access-Control-Allow-Headers': 'Content-Type,Authorization',
    'Access-Control-Allow-Methods': 'GET,POST,PUT,OPTIONS'
}

def _resp(code, payload):
    return {
        'statusCode': code,
        'headers': CORS_HEADERS,
        'body': json.dumps(payload, ensure_ascii=False)
    }

def lambda_handler(event, context):
    try:
        body = json.loads(event.get('body') or '{}')
    except ValueError:
        return _resp(400, {'error': 'JSON không hợp lệ'})

    title = str(body.get('title') or '').strip()
    raw_options = body.get('options', [])
    if not title or len(title) > 200:
        return _resp(400, {'error': 'Tiêu đề không được trống và tối đa 200 ký tự'})
    if not isinstance(raw_options, list):
        return _resp(400, {'error': 'Danh sách phương án không hợp lệ'})

    # Cắt khoảng trắng, bỏ rỗng và loại bỏ các phương án trùng lặp
    options = list(dict.fromkeys(str(o).strip() for o in raw_options if str(o).strip()))
    if len(options) < 2 or len(options) > 10:
        return _resp(400, {'error': 'Cần từ 2 đến 10 phương án khác nhau'})

    # Ghi nhận người tạo nếu có Cognito Authorizer
    claims = (event.get('requestContext') or {}).get('authorizer', {}).get('claims') or {}
    created_by = claims.get('email') or claims.get('sub') or 'anonymous'

    poll_id = str(uuid.uuid4())[:8]
    item = {
        'pollId': poll_id,
        'title': title,
        'options': options,
        'counts': {opt: 0 for opt in options},
        'status': 'OPEN',
        'createdBy': created_by,
        'createdAt': datetime.now(timezone.utc).isoformat()
    }
    polls_table.put_item(Item=item)
    print(f"[INFO] Created pollId={poll_id} by={created_by} options={len(options)}")
    return _resp(201, item)

import json, uuid, boto3
from datetime import datetime, timezone

polls_table = boto3.resource('dynamodb').Table('Polls')

def lambda_handler(event, context):
    body = json.loads(event.get('body') or '{}')
    title = body.get('title')
    options = body.get('options', [])
    options = list(dict.fromkeys(str(o).strip() for o in options if str(o).strip()))
    if not title or not isinstance(options, list) or len(options) < 2:
        return {
            'statusCode': 400,
            'headers': {'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({'error': 'Cần nhập tiêu đề và ít nhất 2 lựa chọn'})
        }

    # Sinh mã pollId ngẫu nhiên 8 ký tự và khởi tạo số phiếu bằng 0
    poll_id = str(uuid.uuid4())[:8]
    counts = {opt: 0 for opt in options}
    item = {
        'pollId': poll_id,
        'title': title,
        'options': options,
        'counts': counts,
        'status': 'OPEN',
        'createdAt': datetime.now(timezone.utc).isoformat()
    }
    # Lưu cuộc bình chọn mới vào bảng Polls
    polls_table.put_item(Item=item)
    return {
        'statusCode': 201,
        'headers': {'Access-Control-Allow-Origin': '*'},
        'body': json.dumps(item)
    }

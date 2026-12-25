import json, boto3, random, time, uuid, re
from datetime import datetime, timezone
from decimal import Decimal
from botocore.exceptions import ClientError, BotoCoreError

dynamodb = boto3.resource('dynamodb')
polls_table = dynamodb.Table('Polls')
votes_table = dynamodb.Table('Votes')
MAX_ATTEMPTS = 10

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
        'body': json.dumps(
            payload,
            default=_json_default,
            ensure_ascii=False
        )
    }

def lambda_handler(event, context):
    if event.get('httpMethod') == 'OPTIONS':
        return _resp(200, {})
    poll_id = (event.get('pathParameters') or {}).get('pollId')
    if not poll_id:
        return _resp(400, {'error': 'Thiếu pollId trên đường dẫn'})
    try:
        body = json.loads(event.get('body') or '{}')
    except (ValueError, TypeError):
        return _resp(400, {'error': 'JSON không hợp lệ'})
    if not isinstance(body, dict):
        return _resp(400, {'error': 'Request body không hợp lệ'})
    # Lay voterId tu Cognito hoac request body
    request_context = event.get('requestContext') or {}
    authorizer = request_context.get('authorizer') or {}
    claims = authorizer.get('claims') or {}
    # Dinh danh Cognito neu co, nguoc lai dung ma cu tri / MSSV
    cognito_sub = claims.get('sub')

    if cognito_sub:
        voter_id = str(cognito_sub).strip()
    else:
        raw_voter_id = body.get('voterId')
        if not isinstance(raw_voter_id, str):
            return _resp(400, {'error': 'Mã cử tri phải là chuỗi ký tự'})
        voter_id = raw_voter_id.strip().lower()
        if not re.fullmatch(r'[a-z0-9_-]{1,64}', voter_id):
            return _resp(400, {'error': 'Mã cử tri không hợp lệ'})
    option = str(body.get('option') or '').strip()
    if not voter_id or not option:
        return _resp(400, {'error': 'Thiếu voterId hoặc option'})
    try:
        # Kiem tra poll
        poll = polls_table.get_item(
            Key={'pollId': poll_id},
            ConsistentRead=True
        ).get('Item')
        if not poll:
            return _resp(404, {'error': 'Không tìm thấy cuộc bình chọn'})
        if poll.get('status') != 'OPEN':
            return _resp(403, {'error': 'Cuộc bình chọn đã đóng'})
        if option not in poll.get('counts', {}):
            return _resp(400, {'error': 'Phương án không hợp lệ'})

        request_token = str(uuid.uuid4())
        voted_at = datetime.now(timezone.utc).isoformat()
        transaction = [
            {
                'Put': {
                    'TableName': 'Votes',
                    'Item': {
                        'pollId': poll_id,
                        'voterId': voter_id,
                        'option': option,
                        'votedAt': voted_at
                    },
                    'ConditionExpression': (
                        'attribute_not_exists(pollId) AND '
                        'attribute_not_exists(voterId)'
                    )
                }
            },
            {
                'Update': {
                    'TableName': 'Polls',
                    'Key': {
                        'pollId': poll_id
                    },
                    'UpdateExpression': (
                        'SET #counts.#opt = '
                        '#counts.#opt + :inc'
                    ),
                    'ConditionExpression': (
                        '#status = :open AND '
                        'attribute_exists(#counts.#opt)'
                    ),
                    'ExpressionAttributeNames': {
                        '#counts': 'counts',
                        '#opt': option,
                        '#status': 'status'
                    },
                    'ExpressionAttributeValues': {
                        ':inc': 1,
                        ':open': 'OPEN'
                    }
                }
            }
        ]
        # Retry khi DynamoDB phat sinh xung dot
        for attempt in range(MAX_ATTEMPTS):
            if (context is not None and context.get_remaining_time_in_millis() < 3000):
                break
            try:
                dynamodb.meta.client.transact_write_items(TransactItems=transaction, ClientRequestToken=request_token)
            except ClientError as e:
                error_code = e.response.get('Error', {}).get('Code', '')
                reasons = e.response.get('CancellationReasons', [])
                reason_codes = [r.get('Code', 'None') for r in reasons]
                if error_code == 'TransactionCanceledException':
                    # Chong bo phieu trung lap
                    if (len(reason_codes) > 0 and reason_codes[0] == 'ConditionalCheckFailed'):
                        return _resp(409, {'error': 'Bạn đã bỏ phiếu cho cuộc thăm dò này rồi!'})
                    # Poll da thay doi hoac dong
                    if (len(reason_codes) > 1 and reason_codes[1] == 'ConditionalCheckFailed'):
                        return _resp(409, {'error': 'Cuộc bình chọn đã thay đổi hoặc đóng'})
                    retryable = any(
                        code in (
                            'TransactionConflict',
                            'ProvisionedThroughputExceeded',
                            'ThrottlingError'
                        )
                        for code in reason_codes
                    )
                    if not retryable:
                        print(f'[ERROR] {e}')
                        return _resp(500, {'error': 'Giao dịch không thành công'})

                elif error_code not in (
                    'TransactionConflictException',
                    'TransactionInProgressException',
                    'ProvisionedThroughputExceededException',
                    'ThrottlingException',
                    'RequestLimitExceeded',
                    'InternalServerError'
                ):
                    print(f'[ERROR] {e}')
                    return _resp(500, {'error': 'Lỗi DynamoDB'})
            except BotoCoreError as e:
                print(f'[WARNING] Connection error: {e}')
            else:
                # Transaction da thanh cong
                print(
                    f'[INFO] Vote accepted: '
                    f'pollId={poll_id} '
                    f'attempt={attempt + 1}'
                )
                # Doc ket qua sau khi transaction thanh cong
                response = {
                    'message': 'Bỏ phiếu thành công',
                    'pollId': poll_id
                }
                try:
                    updated = polls_table.get_item(Key={'pollId': poll_id}, ConsistentRead=True)
                    response['counts'] = {k: int(v) for k, v in updated.get('Item', {}).get('counts', {}).items()}
                except (ClientError, BotoCoreError) as e:
                    print(f'[WARNING] Read counts failed: {e}')
                return _resp(200, response)

            # Exponential Backoff + Random Jitter
            if attempt + 1 < MAX_ATTEMPTS:
                delay = random.uniform(0, min(0.05 * (2 ** attempt), 1.0))
                print(
                    f'[WARNING] Transaction retry: '
                    f'pollId={poll_id} '
                    f'attempt={attempt + 1} '
                    f'delay={delay:.3f}s'
                )
                time.sleep(delay)
        print(
            f'[ERROR] Transaction retries exhausted: '
            f'pollId={poll_id}'
        )
        return _resp(503, {'error': 'Hệ thống đang bận, vui lòng thử lại'})

    except Exception as e:
        import traceback
        print(f'[ERROR] {e}')
        traceback.print_exc()
        return _resp(500, {'error': 'Lỗi hệ thống'})
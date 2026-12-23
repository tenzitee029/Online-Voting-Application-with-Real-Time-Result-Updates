import json, boto3
from datetime import datetime, timezone
from botocore.exceptions import ClientError

dynamodb = boto3.resource('dynamodb')
polls_table = dynamodb.Table('Polls')
votes_table = dynamodb.Table('Votes')

def lambda_handler(event, context):
    poll_id = event['pathParameters']['pollId']
    body = json.loads(event.get('body') or '{}')
    voter_id = body.get('voterId')
    option = body.get('option')

    if not voter_id or not option:
        return {
            'statusCode': 400,
            'headers': {'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({'error': 'Thiếu voterId hoặc option'})
        }

    # Kiểm tra poll tồn tại (404), đang mở (403) và lựa chọn hợp lệ (400)
    poll = polls_table.get_item(Key={'pollId': poll_id}).get('Item')
    if not poll:
        return {
            'statusCode': 404,
            'headers': {'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({'error': 'Không tìm thấy cuộc bình chọn'})
        }
    if poll.get('status') == 'CLOSED':
        return {
            'statusCode': 403,
            'headers': {'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({'error': 'Cuộc bình chọn đã đóng'})
        }
    if option not in poll.get('counts', {}):
        return {
            'statusCode': 400,
            'headers': {'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({'error': 'Phương án không hợp lệ'})
        }

    # Ghi có điều kiện (Conditional Write) vào bảng Votes để chặn bỏ phiếu trùng (409)
    try:
        votes_table.put_item(
            Item={
                'pollId': poll_id,
                'voterId': voter_id,
                'option': option,
                'votedAt': datetime.now(timezone.utc).isoformat()
            },
            ConditionExpression='attribute_not_exists(pollId) AND attribute_not_exists(voterId)'
        )
    except ClientError as e:
        if e.response['Error']['Code'] == 'ConditionalCheckFailedException':
            return {
                'statusCode': 409,
                'headers': {'Access-Control-Allow-Origin': '*'},
                'body': json.dumps({'error': 'Bạn đã bỏ phiếu cho cuộc thăm dò này rồi!'})
            }
        raise

    # Cộng đếm nguyên tử (Atomic Counter) +1 phiếu vào bảng Polls và lấy counts mới nhất
    updated = polls_table.update_item(
        Key={'pollId': poll_id},
        UpdateExpression='ADD counts.#opt :inc',
        ExpressionAttributeNames={'#opt': option},
        ExpressionAttributeValues={':inc': 1},
        ReturnValues='ALL_NEW'
    )
    counts = {k: int(v) for k, v in updated['Attributes'].get('counts', {}).items()}
    return {
        'statusCode': 200,
        'headers': {'Access-Control-Allow-Origin': '*'},
        'body': json.dumps({'message': 'Bỏ phiếu thành công', 'pollId': poll_id, 'counts': counts})
    }

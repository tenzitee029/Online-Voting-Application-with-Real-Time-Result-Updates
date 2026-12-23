import time, boto3
from datetime import datetime, timezone

conn_table = boto3.resource('dynamodb').Table('Connections')

def lambda_handler(event, context):
    # Lấy connectionId và pollId (nếu chưa chọn poll thì gán 'unassigned')
    conn_id = event['requestContext']['connectionId']
    params = event.get('queryStringParameters') or {}
    poll_id = params.get('pollId', 'unassigned')
    # Lưu vào bảng Connections, đặt TTL tự xóa sau 24 giờ (86400 giây)
    conn_table.put_item(Item={
        'connectionId': conn_id,
        'pollId': poll_id,
        'connectedAt': datetime.now(timezone.utc).isoformat(),
        'ttl': int(time.time()) + 86400
    })
    return {'statusCode': 200}

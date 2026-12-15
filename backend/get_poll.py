import json, boto3
from decimal import Decimal

polls_table = boto3.resource('dynamodb').Table('Polls')

def _json_default(obj):
    if isinstance(obj, Decimal):
        return int(obj)
    return str(obj)

def lambda_handler(event, context):
    res = polls_table.scan()
    items = res.get('Items', [])
    return {
        'statusCode': 200,
        'headers': {'Access-Control-Allow-Origin': '*'},
        'body': json.dumps({'polls': items}, default=_json_default)
    }

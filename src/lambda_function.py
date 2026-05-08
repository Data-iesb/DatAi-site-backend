import json
import os
import boto3
import uuid
from datetime import datetime

dynamodb = boto3.resource('dynamodb')
sns = boto3.client('sns')
table = dynamodb.Table(os.environ['TABLE_NAME'])
TOPIC_ARN = os.environ['TOPIC_ARN']

def handler(event, context):
    if event.get('httpMethod') == 'OPTIONS':
        return {'statusCode': 200, 'headers': cors_headers(), 'body': ''}

    try:
        body = json.loads(event.get('body', '{}'))
        item = {
            'id': str(uuid.uuid4()),
            'nome': body.get('nome', ''),
            'email': body.get('email', ''),
            'telefone': body.get('telefone', ''),
            'mensagem': body.get('mensagem', ''),
            'createdAt': datetime.utcnow().isoformat()
        }

        table.put_item(Item=item)

        sns.publish(
            TopicArn=TOPIC_ARN,
            Subject=f"Novo contato DatAí: {item['nome']}",
            Message=f"Nome: {item['nome']}\nEmail: {item['email']}\nTelefone: {item['telefone']}\nMensagem: {item['mensagem']}"
        )

        return {
            'statusCode': 200,
            'headers': cors_headers(),
            'body': json.dumps({'message': 'Formulário enviado com sucesso'})
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': cors_headers(),
            'body': json.dumps({'error': str(e)})
        }

def cors_headers():
    return {
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Headers': 'Content-Type',
        'Access-Control-Allow-Methods': 'POST,OPTIONS',
        'Content-Type': 'application/json'
    }

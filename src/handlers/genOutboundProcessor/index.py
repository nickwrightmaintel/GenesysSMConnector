import json
import os
import boto3
from botocore.exceptions import ClientError

# AWS clients
sqs = boto3.client('sqs')
dynamodb = boto3.resource('dynamodb')

# Environment variables
OUTBOUND_QUEUE_URL = os.environ.get('OUTBOUND_QUEUE_URL')
DDB_TABLE_NAME = os.environ.get('DDB_TABLE_NAME')

if not OUTBOUND_QUEUE_URL:
    raise ValueError("Missing OUTBOUND_QUEUE_URL")

if not DDB_TABLE_NAME:
    raise ValueError("Missing DDB_TABLE_NAME")

table = dynamodb.Table(DDB_TABLE_NAME)

def validate_genesys_message(message):
    """
    Basic validation of Genesys message structure
    """
    required_fields = ["correlation_id", "status"]

    for field in required_fields:
        if field not in message:
            raise ValueError(f"Missing required field: {field}")

    return True

def get_original_message(correlation_id):
    """
    Retrieve original message from DynamoDB
    """
    try:
        response = table.get_item(
            Key={"correlation_id": correlation_id}
        )

        if "Item" not in response:
            raise ValueError(f"No record found for correlation_id: {correlation_id}")

        return response["Item"]

    except ClientError as e:
        print(f"DynamoDB error: {e}")
        raise

def handler(event, context):
    print("Received event:", json.dumps(event))

    try:
        # ✅ 1. Parse input (API Gateway style)
        body = event.get('body')

        if body:
            message = json.loads(body)
        else:
            message = event  # direct invocation fallback

        print("Parsed message:", message)

        # ✅ 2. Validate message
        validate_genesys_message(message)

        correlation_id = message["correlation_id"]

        # ✅ 3. Retrieve original message
        original_message = get_original_message(correlation_id)

        print("Original message:", original_message)

        # ✅ 4. Combine messages
        outbound_message = {
            "correlation_id": correlation_id,
            "original_message": original_message,
            "genesys_response": message
        }

        # ✅ 5. Send to SQS
        response = sqs.send_message(
            QueueUrl=OUTBOUND_QUEUE_URL,
            MessageBody=json.dumps(outbound_message)
        )

        print("Message sent to outbound queue:", response["MessageId"])

        return {
            "statusCode": 200,
            "body": json.dumps({
                "message": "Processed successfully",
                "messageId": response["MessageId"]
            })
        }

    except Exception as e:
        print("Error:", str(e))
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }
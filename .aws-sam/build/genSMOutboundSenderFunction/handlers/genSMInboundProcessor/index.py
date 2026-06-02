import json
import os
import boto3
import requests
from datetime import datetime, timedelta, timezone


dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(os.environ["DDB_TABLE_NAME"])

GENESYS_URL = os.environ["GENESYS_URL"]


def generate_ttl(days: int = 7) -> int:
    """Generate TTL timestamp (seconds since epoch)"""
    return int((datetime.now(timezone.utc) + timedelta(days=days)).timestamp())


def send_to_genesys(payload: dict):
    response = requests.post(
        GENESYS_URL,
        json=payload,
        timeout=10
    )

    if response.status_code >= 400:
        raise Exception(f"Genesys API error: {response.status_code} - {response.text}")

    return response.json()

def handler(event, context):
    print("Received event:", json.dumps(event, indent=2))

    for record in event['Records']:
        try:
            # ✅ Parse SQS message
            body = json.loads(record['body'])
            print("Processing message:", body)

            canonical = body.get("canonical", {})
            raw = body.get("raw", {})
            source = body.get("source")

            correlation_id = canonical.get("threadId") or body.get("correlation_id")

            if not correlation_id:
                raise ValueError("Missing correlation_id")

            print(f"Correlation ID: {correlation_id}")

            # ✅ 1. Store message (idempotent)
            try:
                table.put_item(
                    Item={
                        "correlation_id": correlation_id,
                        "source": source,
                        "canonical": canonical,
                        "raw": raw,
                        "createdAt": datetime.now(timezone.utc).isoformat(),
                        "ttl": generate_ttl(7)
                    },
                    ConditionExpression="attribute_not_exists(correlation_id)"
                )
                print("✅ Stored new message")

            except dynamodb.meta.client.exceptions.ConditionalCheckFailedException:
                print("ℹ️ Message already exists (idempotent skip)")

            # ✅ 2. Prevent duplicate sending
            try:
                table.update_item(
                    Key={"correlation_id": correlation_id},
                    UpdateExpression="SET processing = :p",
                    ConditionExpression="attribute_not_exists(processing)",
                    ExpressionAttributeValues={":p": True}
                )
                print("✅ Lock acquired for processing")

            except Exception:
                print("ℹ️ Already being processed or processed — skipping Genesys call")
                continue

            # ✅ 3. Send to Genesys
            genesys_payload = {
                "correlation_id": correlation_id,
                "message": canonical.get("messageText"),
                "source": source,
                "timestamp": canonical.get("createdAt")
            }

            response = send_to_genesys(genesys_payload)
            print("✅ Sent to Genesys:", response)

            # ✅ 4. Mark as processed
            table.update_item(
                Key={"correlation_id": correlation_id},
                UpdateExpression="SET processed = :p",
                ExpressionAttributeValues={":p": True}
            )

            print("✅ Marked as processed")

        except Exception as e:
            print("❌ Error processing message:", str(e))
            raise  # ✅ triggers retry + DLQ

    return {
        "statusCode": 200,
        "body": "Messages processed"
    }
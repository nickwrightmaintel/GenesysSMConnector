from dataclasses import asdict
import os
import json
import boto3
from .adapterFactory import get_adapters

sqs = boto3.client('sqs')


def handler(event, context):
    QUEUE_URL = os.environ['INBOUND_QUEUE_URL']

    adapters = get_adapters()

    results = []  # ✅ collect results

    for adapter in adapters:
        print(f"Processing adapter: {adapter.__class__.__name__}")

        raw_messages = adapter.fetch()

        for raw_message in raw_messages:
            onward_message = adapter.transform(raw_message)

            print(f"Transformed message: {onward_message}")

            try:
                response = sqs.send_message(
                    QueueUrl=QUEUE_URL,
                    MessageBody=json.dumps(asdict(onward_message))
                )

                results.append({
                    "adapter": adapter.__class__.__name__,
                    "messageId": response["MessageId"]
                })

            except Exception as e:
                print(f"Error sending message: {e}")

                results.append({
                    "adapter": adapter.__class__.__name__,
                    "error": str(e)
                })

    # ✅ return AFTER all processing
    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "Processing complete",
            "results": results
        })
    }


if __name__ == "__main__":
    test_event = {
        "httpMethod": "GET"
    }
    test_context = type('Context', (object,), {"aws_request_id": "test-request-id"})()

    handler(test_event, test_context)
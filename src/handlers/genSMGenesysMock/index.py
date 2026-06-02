import json
import os
import requests


OUTBOUND_CALLBACK_URL = os.environ["OUTBOUND_CALLBACK_URL"]


def handler(event, context):
    print("Received request:", json.dumps(event, indent=2))

    try:
        body = json.loads(event.get("body", "{}"))

        correlation_id = body.get("correlation_id")

        print(f"✅ Mock Genesys received: {correlation_id}")

        # ✅ Simulate processing delay (optional)
        # import time
        # time.sleep(2)

        # ✅ Build callback payload (Genesys → your system)
        callback_payload = {
            "correlation_id": correlation_id,
            "status": "DELIVERED",
            "timestamp": body.get("timestamp"),
            "original_message": body
        }

        print("➡️ Calling back to outbound API...")

        response = requests.post(
            OUTBOUND_CALLBACK_URL,
            json=callback_payload,
            timeout=10
        )

        print("✅ Callback response:", response.status_code, response.text)

        return {
            "statusCode": 200,
            "body": json.dumps({
                "message": "Mock Genesys processed and callback sent",
                "correlation_id": correlation_id
            })
        }

    except Exception as e:
        print("❌ Mock Genesys error:", str(e))

        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }
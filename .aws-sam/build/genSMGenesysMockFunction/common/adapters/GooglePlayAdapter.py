from .baseAdapter import BaseAdapter
from ..classes.CanonicalMessage import CanonicalMessage, GenesysCorrelation
from ..classes.InboundWrapper import InboundWrapper

from ..utils.datetime_utils import unix_to_iso
from ..utils.correlation_utils import build_external_thread_key


class GooglePlayAdapter(BaseAdapter):

    def fetch(self):
        print("Fetching data from Google Play...")

        raw_messages = [{
            "reviewId": "gp_review_123456",
            "userName": "John Doe",
            "comments": [
                {
                    "userComment": {
                        "text": "The app crashes every time I try to open it.",
                        "starRating": 2,
                        "language": "en",
                        "lastModified": {
                            "seconds": "1716034930"
                        },
                        "appVersionCode": "321"
                    }
                }
            ],
            "packageName": "com.example.myapp"
        }]

        return raw_messages

    def transform(self, raw_message) -> InboundWrapper:
        print("Transforming Google Play message...")

        # ✅ Safely extract comment block
        comments = raw_message.get("comments", [])
        if not comments:
            raise ValueError("No comments found in Google Play message")

        comment = comments[0].get("userComment", {})

        # ✅ Convert timestamp using shared utility
        timestamp = int(comment["lastModified"]["seconds"])
        created_at = unix_to_iso(timestamp)

        # Google Play doesn't distinguish created/modified clearly
        last_modified_at = created_at

        thread_id = raw_message["reviewId"]

        canonical = CanonicalMessage(
            source="GOOGLE_PLAY",
            appId=raw_message["packageName"],
            threadId=thread_id,
            author=raw_message.get("userName", "unknown"),
            rating=comment.get("starRating"),
            language=comment.get("language"),
            messageText=comment.get("text", ""),
            createdAt=created_at,
            lastModifiedAt=last_modified_at,
            metadata={
                "version": comment.get("appVersionCode")
            },
            genesysCorrelation=GenesysCorrelation(
                integrationId="gen-456",  # ideally from config
                toAddress="support@example.com",
                externalThreadKey=build_external_thread_key("google_play", thread_id)
            )
        )

        # ✅ Return envelope (raw + canonical)
        return InboundWrapper(
            source="GOOGLE_PLAY",
            raw=raw_message,
            canonical=canonical
        )
from .baseAdapter import BaseAdapter
from ..classes.CanonicalMessage import CanonicalMessage, GenesysCorrelation
from ..classes.InboundWrapper import InboundWrapper

from ..utils.datetime_utils import unix_to_iso
from ..utils.correlation_utils import build_external_thread_key

class RedditAdapter(BaseAdapter):

    def fetch(self):
        print("Fetching data from Reddit...")

        raw_messages = [{
            "kind": "t3",
            "data": {
                "id": "abcd1234",
                "title": "App feedback",
                "selftext": "The app is decent but could use improvements in performance.",
                "subreddit": "myapp",
                "author": "example_user",
                "created_utc": 1716034930,
                "edited": 1716035400,
                "ups": 42,
                "downs": 5,
                "permalink": "/r/myapp/comments/abcd1234/app_feedback/"
            }
        }]

        return raw_messages

    def transform(self, raw_message)-> InboundWrapper:
        print("Transforming Reddit message...")

        data = raw_message["data"]

        # ✅ Convert timestamps using shared utility
        created_at = unix_to_iso(data["created_utc"])
        last_modified_ts = data.get("edited") or data["created_utc"]
        last_modified_at = unix_to_iso(last_modified_ts)

        # ✅ Handle empty Reddit posts safely
        message_text = data.get("selftext") or data.get("title") or ""

        thread_id = f"t3_{data['id']}"

        canonical = CanonicalMessage(
            source="REDDIT",
            appId=f"r/{data['subreddit']}",
            threadId=thread_id,
            author=f"u/{data['author']}",
            rating=None,
            language=None,
            messageText=message_text,
            createdAt=created_at,
            lastModifiedAt=last_modified_at,
            metadata={
                "subreddit": data["subreddit"],
                "upvotes": data["ups"],
                "downvotes": data["downs"],
                "permalink": f"https://reddit.com{data['permalink']}"
            },
            genesysCorrelation=GenesysCorrelation(
                integrationId="gen-999",  # ideally from config
                toAddress="support@example.com",
                externalThreadKey=build_external_thread_key("reddit", thread_id)
            )
        )

        # ✅ Preserve FULL raw message (important)
        return InboundWrapper(
            source="REDDIT",
            raw=raw_message,
            canonical=canonical
        )
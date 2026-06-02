from common.adapters.RedditAdapter import RedditAdapter
from common.adapters.GooglePlayAdapter import GooglePlayAdapter

def get_adapters():
    return [
        RedditAdapter(),
        GooglePlayAdapter()
    ]
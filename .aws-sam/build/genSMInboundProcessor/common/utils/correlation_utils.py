def build_external_thread_key(source: str, thread_id: str) -> str:
    return f"{source.lower()}-{thread_id}"
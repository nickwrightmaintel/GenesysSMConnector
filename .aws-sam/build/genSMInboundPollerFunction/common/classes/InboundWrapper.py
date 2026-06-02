from dataclasses import dataclass
from .CanonicalMessage import CanonicalMessage

@dataclass
class InboundWrapper:
    source: str
    raw: dict
    canonical: CanonicalMessage 
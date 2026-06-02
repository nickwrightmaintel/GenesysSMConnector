from dataclasses import dataclass
from typing import Optional, Dict


@dataclass
class GenesysCorrelation:
    integrationId: str
    toAddress: str
    externalThreadKey: str


@dataclass
class CanonicalMessage:
    source: str
    appId: str
    threadId: str
    author: str
    rating: Optional[int]
    language: Optional[str]
    messageText: str
    createdAt: str
    lastModifiedAt: str
    metadata: Optional[Dict]
    genesysCorrelation: GenesysCorrelation
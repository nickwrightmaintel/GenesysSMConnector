from abc import ABC, abstractmethod
from ..classes.InboundWrapper import InboundWrapper


class BaseAdapter(ABC):

    @abstractmethod
    def fetch(self) -> list[dict]:
        """Fetch raw messages from the source"""
        pass

    @abstractmethod
    def transform(self, raw_message: dict) -> InboundWrapper:
        """Convert raw message to canonical format"""
        pass
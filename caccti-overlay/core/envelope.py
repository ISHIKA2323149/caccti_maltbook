from pydantic import BaseModel
from typing import Dict, Any
import uuid
import time


class CACCTIEnvelope(BaseModel):
    message_id: str
    sender: str
    receiver: str
    timestamp: float
    type: str
    payload: Dict[str, Any]

    @staticmethod
    def create(sender, receiver, msg_type, payload):
        return CACCTIEnvelope(
            message_id=str(uuid.uuid4()),
            sender=sender,
            receiver=receiver,
            timestamp=time.time(),
            type=msg_type,
            payload=payload
        )

    def serialize(self):
        return self.json()
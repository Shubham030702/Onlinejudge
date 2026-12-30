from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class CreateConversationRequest(BaseModel):
    title: str | None = None


class SaveMessageRequest(BaseModel):
    conversation_id: str
    content: str = Field(min_length=1)
    role: Literal["user", "assistant"]


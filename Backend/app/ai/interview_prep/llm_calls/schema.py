from pydantic import BaseModel, Field


class InterviewIntent(BaseModel):
    intent: str
    companies: list[str] = Field(default_factory=list)
    difficulties: list[str] = Field(default_factory=list)
    topics: list[str] = Field(default_factory=list)
from datetime import datetime

from sqlmodel import Field, SQLModel


class Story(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    category: str
    rank_score: float = 0.0
    neutral_headline: str = ""
    summary: str = ""
    why_it_matters: str = ""
    key_facts: str = ""             # JSON list stored as string
    sources_json: str = ""          # JSON list of {name, url}
    confidence_level: float = 0.0   # 0.0 – 1.0
    bias_warning: str | None = None
    sensitive_topic: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)


from sqlmodel import Field, SQLModel


class NewsSource(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    url: str
    source_type: str = "rss"        # rss | api | manual
    category: str                    # india | world | business | technology | sports
    reliability_score: float = 0.8  # 0.0 – 1.0
    is_active: bool = True

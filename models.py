# newsletter_app/models.py
from dataclasses import dataclass, field
from datetime import datetime
from typing import List


@dataclass
class User:
    id: int
    email: str
    name: str
    role: str
    industry: str
    topics: List[str]
    preferred_channel: str = "email"  # email, slack, audio, etc.


@dataclass
class Article:
    id: str
    title: str
    url: str
    source: str
    published_at: datetime
    content: str
    tags: List[str] = field(default_factory=list)


@dataclass
class NewsletterItem:
    article_id: str
    title: str
    url: str
    summary: str
    why_it_matters: str


@dataclass
class Newsletter:
    user: User
    generated_at: datetime
    items: List[NewsletterItem]

# newsletter_app/agents/summarization_agent.py
from typing import List, Tuple
from textwrap import shorten

from openai import OpenAI

from ..models import Article, User, NewsletterItem


class SummarizationAgent:
    """
    Uses an OpenAI model to summarize articles and explain
    why they matter for a specific user.

    This version uses client.chat.completions.create(), which works with
    older OpenAI Python SDKs that don't support client.responses.create().
    """

    def __init__(self, client: OpenAI, model: str = "gpt-4o-mini"):
        self.client = client
        self.model = model

    def summarize_articles(
        self, user: User, articles: List[Article]
    ) -> List[NewsletterItem]:
        items: List[NewsletterItem] = []

        for article in articles:
            summary, why = self._summarize_single(user, article)
            items.append(
                NewsletterItem(
                    article_id=article.id,
                    title=article.title,
                    url=article.url,
                    summary=summary,
                    why_it_matters=why,
                )
            )
        return items

    def _summarize_single(self, user: User, article: Article) -> Tuple[str, str]:
        """
        Call OpenAI once per article using chat.completions.
        """

        # Keep prompt length reasonable
        truncated_content = shorten(article.content, width=2000, placeholder="...")

        system_prompt = (
            "You are a writing assistant that creates concise, "
            "executive-friendly technical summaries for busy engineering managers."
        )

        user_prompt = f"""
You are preparing a newsletter item for this user:

- Role: {user.role}
- Industry: {user.industry}
- Topics of interest: {", ".join(user.topics)}

You are given the content of a technical article.

ARTICLE TITLE:
{article.title}

ARTICLE BODY:
{truncated_content}

TASKS:
1. Write a concise 2–3 sentence summary of the article in plain language.
2. Write exactly 1 sentence explaining WHY this article matters to the user,
   using their role, industry, and topics.

Return your answer in this JSON format ONLY (no extra text):

{{
  "summary": "<2-3 sentence summary>",
  "why_it_matters": "<1 sentence why it matters>"
}}
"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )

        text = response.choices[0].message.content or ""

        # Parse the JSON the model returns
        import json

        try:
            data = json.loads(text)
            summary = data.get("summary", "").strip()
            why = data.get("why_it_matters", "").strip()
        except Exception:
            # Fallback: if model didn't follow JSON format
            summary = text.strip()
            why = (
                f"As a {user.role} in {user.industry}, this article may be relevant "
                f"to your interests in {', '.join(article.tags)}."
            )

        return summary, why

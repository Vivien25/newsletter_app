
# newsletter_app/orchestrator.py
from datetime import datetime
from typing import List

from .models import User, Newsletter
from .agents.content_agent import ContentAgent
from .agents.summarization_agent import SummarizationAgent
from .agents.delivery_agent import DeliveryAgent


class Orchestrator:
    """
    High-level coordinator: for each user, ask agents to
    - fetch content
    - summarize
    - deliver
    """

    def __init__(
        self,
        content_agent: ContentAgent,
        summarization_agent: SummarizationAgent,
        delivery_agent: DeliveryAgent,
    ):
        self.content_agent = content_agent
        self.summarization_agent = summarization_agent
        self.delivery_agent = delivery_agent

    def run_daily_newsletters(self, users: List[User]) -> None:
        """
        Entry point: orchestrates newsletter generation for all users.
        In real production, this might be triggered by a cron job / Cloud Scheduler.
        """
        for user in users:
            print(f"=== Generating newsletter for user {user.email} ===")

            # 1. Content agent: get candidate articles
            articles = self.content_agent.get_recent_articles(user)
            if not articles:
                print(f"No relevant articles found for user {user.email}. Skipping.")
                continue

            # 2. Summarization agent: turn articles into newsletter items
            items = self.summarization_agent.summarize_articles(user, articles)

            # 3. Build Newsletter object
            newsletter = Newsletter(
                user=user,
                generated_at=datetime.utcnow(),
                items=items,
            )

            # 4. Delivery agent: send it
            self.delivery_agent.send_newsletter(newsletter)


# newsletter_app/agents/delivery_agent.py
from datetime import datetime

from ..models import Newsletter, User


class DeliveryAgent:
    """
    Responsible for formatting and delivering newsletters via the preferred channel.
    For MVP, we just print to console.
    """

    def send_newsletter(self, newsletter: Newsletter) -> None:
        user = newsletter.user

        if user.preferred_channel == "email":
            self._send_email(newsletter)
        else:
            # Other channels can be added later.
            self._send_email(newsletter)

    def _send_email(self, newsletter: Newsletter) -> None:
        user: User = newsletter.user
        print("=" * 80)
        print(f"Sending email to {user.email} ({user.name})")
        print(f"Generated at: {newsletter.generated_at.isoformat()}")
        print("-" * 80)

        print(f"Subject: Your personalized tech newsletter, {user.name}")
        print()
        for item in newsletter.items:
            print(f"• {item.title}")
            print(f"  Link: {item.url}")
            print(f"  Summary: {item.summary}")
            print(f"  Why it matters: {item.why_it_matters}")
            print()

        print("=" * 80)
        print()
        # In real life, here you would build an HTML body and call an email API.

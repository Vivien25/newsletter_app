# newsletter_app/agents/conversation_agent.py
from dataclasses import asdict
from typing import Optional

from openai import OpenAI

from ..models import User


class ConversationAgent:
    """
    Converts natural-language preferences from the user into structured
    newsletter settings (role, industry, topics, delivery preferences, etc.).

    This version uses client.chat.completions.create(), which works with
    older OpenAI Python SDKs that don't support client.responses.create().
    """

    def __init__(self, client: OpenAI, model: str = "gpt-4o-mini"):
        self.client = client
        self.model = model

    def parse_preferences(
        self,
        user_id: int,
        email: str,
        name: str,
        conversation_text: str,
        existing_user: Optional[User] = None,
    ) -> User:
        """
        Given free-form text describing who the user is and what they want,
        return a User object with inferred fields.
        """

        system_prompt = (
            "You are an assistant that extracts newsletter personalization settings "
            "from free-form user text. You MUST output JSON only."
        )

        user_prompt = f"""
The user wrote the following about themselves and their preferences:

\"\"\"{conversation_text}\"\"\"

Infer the following fields:

- role: short string (e.g., "Engineering Manager", "ML Manager", "CTO").
- industry: short string (e.g., "Healthcare", "FinTech", "E-commerce").
- topics: list of 3-10 short topic strings (e.g., ["MLOps", "GCP", "LLMs"]).
- preferred_channel: one of ["email", "slack", "teams", "whatsapp", "audio"].
  If unclear, default to "email".
- frequency: one of ["daily", "3x_per_week", "weekly"].
  If unclear, pick "weekly".

If the user already has some known values, you may keep them unless
the new text clearly overrides them.

Return ONLY a JSON object like this (no extra commentary):

{{
  "role": "...",
  "industry": "...",
  "topics": ["...", "..."],
  "preferred_channel": "...",
  "frequency": "..."
}}
"""

        if existing_user:
            user_prompt += f"""

CURRENT KNOWN VALUES (for context):
- role: {existing_user.role}
- industry: {existing_user.industry}
- topics: {", ".join(existing_user.topics)}
- preferred_channel: {existing_user.preferred_channel}
"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )

        raw = response.choices[0].message.content or ""

        import json

        try:
            data = json.loads(raw)
        except Exception:
            # Fallback defaults if parsing fails
            data = {}

        role = data.get("role") or (existing_user.role if existing_user else "Engineering Manager")
        industry = data.get("industry") or (existing_user.industry if existing_user else "Technology")
        topics = data.get("topics") or (existing_user.topics if existing_user else ["software"])
        preferred_channel = data.get("preferred_channel") or (
            existing_user.preferred_channel if existing_user else "email"
        )

        # We don't yet store frequency on the User model; you can extend it later
        frequency = data.get("frequency", "weekly")
        # If you want, you can print/log this or add it to the model later
        print(f"[ConversationAgent] Parsed frequency preference: {frequency}")

        user = User(
            id=user_id,
            email=email,
            name=name,
            role=role,
            industry=industry,
            topics=topics,
            preferred_channel=preferred_channel,
        )

        return user

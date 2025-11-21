# newsletter_app/main.py

from newsletter_app.models import User
from newsletter_app.agents.content_agent import ContentAgent
from newsletter_app.agents.summarization_agent import SummarizationAgent
from newsletter_app.agents.delivery_agent import DeliveryAgent
from newsletter_app.agents.conversation_agent import ConversationAgent
from newsletter_app.orchestrator import Orchestrator

from newsletter_app.config.openai_client import get_openai_client


def main():
    client = get_openai_client()

    # 1️⃣ Ask user for basic info
    print("Welcome to the personalized tech newsletter setup!\n")

    name = input("What's your name? (e.g., Leo): ").strip() or "Guest"
    email = input("What's your email? (for now just type anything like test@example.com): ").strip() or "test@example.com"

    print("\nCan you please describe your role and your needs?")
    print("For example: \"I'm an engineering manager in healthcare, my team focuses on MLOps and GCP, I want weekly email newsletter.\"")
    print("Type your description below. When you're done, press ENTER on an empty line.\n")

    # 2️⃣ Collect multi-line description
    lines = []
    while True:
        line = input("> ")
        if not line.strip():
            break
        lines.append(line)
    raw_description = "\n".join(lines)

    # 3️⃣ Use ConversationAgent to turn free text into a User
    conversation_agent = ConversationAgent(client=client)

    user1 = conversation_agent.parse_preferences(
        user_id=1,
        email=email,
        name=name,
        conversation_text=raw_description,
    )

    # 4️⃣ Show what the agent understood (optional but helpful)
    print("\n✅ Got your preferences:")
    print(f"  Name: {user1.name}")
    print(f"  Email: {user1.email}")
    print(f"  Role: {user1.role}")
    print(f"  Industry: {user1.industry}")
    print(f"  Topics: {', '.join(user1.topics)}")
    print(f"  Preferred channel: {user1.preferred_channel}")
    print("\nGenerating your newsletter...\n")

    users = [user1]

    # 5️⃣ Instantiate other agents
    content_agent = ContentAgent()
    summarization_agent = SummarizationAgent(client=client)
    delivery_agent = DeliveryAgent()

    # 6️⃣ Orchestrator
    orchestrator = Orchestrator(
        content_agent=content_agent,
        summarization_agent=summarization_agent,
        delivery_agent=delivery_agent,
    )

    # 7️⃣ Run the pipeline
    orchestrator.run_daily_newsletters(users)


if __name__ == "__main__":
    main()

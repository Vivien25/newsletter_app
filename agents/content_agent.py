# newsletter_app/agents/content_agent.py

from datetime import datetime, timedelta, timezone
from typing import List

import feedparser
from dateutil import parser as date_parser

from ..models import Article, User


class ContentAgent:
    """
    Fetches real articles from a small set of curated RSS feeds,
    then filters them based on the user's interests.
    """

    # RSS feeds from 5 top tech/engineering sources
    RSS_FEEDS = [
        # Google Cloud Blog
        "https://cloud.google.com/blog/topics/developers-practitioners/rss.xml",

        # AWS Architecture Blog
        "https://aws.amazon.com/blogs/architecture/feed/",

        # Netflix Tech Blog (Medium RSS)
        "https://netflixtechblog.com/feed",

        # Uber Engineering Blog
        "https://eng.uber.com/feed/",

        # InfoQ architecture
        "https://feed.infoq.com/architecture-design/",
    ]

    def __init__(self, lookback_hours: int = 72, max_articles: int = 20):
        """
        lookback_hours: Only consider articles from the last N hours.
        max_articles: Max number of candidate articles per source.
        """
        self.lookback_hours = lookback_hours
        self.max_articles = max_articles

    def get_recent_articles(self, user: User) -> List[Article]:
        """Fetch real articles and filter them by user interests."""
        print("[ContentAgent] Fetching real articles from RSS feeds...")

        all_articles: List[Article] = []
        now = datetime.utcnow()  # naive UTC
        cutoff = now - timedelta(hours=self.lookback_hours)

        for feed_url in self.RSS_FEEDS:
            try:
                parsed = feedparser.parse(feed_url)
            except Exception as e:
                print(f"[ContentAgent] Failed to parse feed {feed_url}: {e}")
                continue

            source_title = parsed.feed.get("title", "Unknown Source")

            for entry in parsed.entries[: self.max_articles]:
                title = entry.get("title", "Untitled")
                link = entry.get("link", "")
                published_at = self._parse_published(entry, default=now)

                # Skip if older than cutoff
                if published_at < cutoff:
                    continue

                # Summary or description
                summary = entry.get("summary", "") or entry.get("description", "")

                # Tags
                tags = []
                if "tags" in entry:
                    for t in entry.tags:
                        label = t.get("term") or t.get("label")
                        if label:
                            tags.append(label)

                article = Article(
                    id=link or title,
                    title=title,
                    url=link,
                    source=source_title,
                    published_at=published_at,
                    content=summary or title,
                    tags=tags,
                )
                all_articles.append(article)

        print(f"[ContentAgent] Fetched {len(all_articles)} candidate articles.")

        # Filter articles
        filtered = self._filter_by_user_topics(user, all_articles)

        if not filtered:
            print("[ContentAgent] No strong matches found, returning latest 5 articles.")
            all_articles_sorted = sorted(
                all_articles, key=lambda a: a.published_at, reverse=True
            )
            return all_articles_sorted[:5]

        return filtered

    def _parse_published(self, entry, default: datetime) -> datetime:
        """
        Parse RSS published date and always return naive UTC for safe comparison.
        """
        date_str = entry.get("published") or entry.get("updated")

        if not date_str:
            return default

        try:
            dt = date_parser.parse(date_str)

            # If timezone-aware, convert to UTC then remove tzinfo
            if dt.tzinfo is not None:
                dt = dt.astimezone(timezone.utc).replace(tzinfo=None)

            return dt
        except Exception:
            return default

    def _filter_by_user_topics(self, user: User, articles: List[Article]) -> List[Article]:
        """Filter articles based on user topics with simple keyword matching."""
        if not user.topics:
            return articles

        user_topics_lower = [t.lower() for t in user.topics]
        print(f"[ContentAgent] User topics: {user.topics}")

        def is_relevant(article: Article) -> bool:
            title_lower = article.title.lower()
            content_lower = article.content.lower()
            tag_lower = [t.lower() for t in article.tags]

            for topic in user_topics_lower:
                if topic in title_lower:
                    return True
                if topic in content_lower:
                    return True
                if any(topic in tag for tag in tag_lower):
                    return True
            return False

        filtered = [a for a in articles if is_relevant(a)]
        print(f"[ContentAgent] {len(filtered)} articles matched user topics.")
        return filtered[:10]

import json
import re
from urllib.parse import quote

from playwright.async_api import Page

from src.browser import human_delay_async
from src.config import OUTPUT_DIR, TWEET_SAMPLE_SIZE
from src.metrics import rank_tweets

TWEET_ARTICLE = 'article[data-testid="tweet"]'
TWEET_TEXT = '[data-testid="tweetText"]'
USER_NAME = '[data-testid="User-Name"]'
LIKE_BUTTON = '[data-testid="like"]'
RETWEET_BUTTON = '[data-testid="retweet"]'
MIN_TWEET_LENGTH = 20

FEED_LABELS = {
    "top": "Populares",
    "live": "Recentes",
}


async def search_tweets(
    page: Page,
    topic: str,
    *,
    mode: str = "both",
    limit: int | None = None,
) -> list[dict]:
    """Search for tweets about a topic (top, live, or both feeds)."""
    limit = limit or TWEET_SAMPLE_SIZE
    collected: list[dict] = []

    if mode in ("both", "top"):
        collected.extend(await _search_feed(page, topic, feed="top"))

    if mode in ("both", "live"):
        collected.extend(await _search_feed(page, topic, feed="live"))

    filtered = _filter_tweets(collected)
    ranked = rank_tweets(filtered, limit)

    snapshot = {
        "topic": topic,
        "mode": mode,
        "collected_count": len(ranked),
        "tweets": ranked,
    }
    snapshot_path = OUTPUT_DIR / "last_run.json"
    snapshot_path.write_text(
        json.dumps(snapshot, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    return ranked


async def _search_feed(page: Page, topic: str, feed: str) -> list[dict]:
    search_url = f"https://x.com/search?q={quote(topic)}&src=typed_query&f={feed}"
    await page.goto(search_url, wait_until="domcontentloaded")
    await human_delay_async()

    scroll_count = 5 if feed == "top" else 4
    for _ in range(scroll_count):
        await page.evaluate("window.scrollBy(0, window.innerHeight * 0.85)")
        await human_delay_async()

    tweets = await _collect_tweets(page, feed=feed)
    return tweets


async def _collect_tweets(page: Page, feed: str) -> list[dict]:
    """Extract tweet data from visible articles on the page."""
    articles = page.locator(TWEET_ARTICLE)
    count = await articles.count()
    tweets: list[dict] = []

    for i in range(count):
        article = articles.nth(i)
        text_el = article.locator(TWEET_TEXT)
        if await text_el.count() == 0:
            continue

        text = (await text_el.first.inner_text()).strip()
        author = await _extract_author(article)
        likes = await _extract_metric(article, LIKE_BUTTON)
        reposts = await _extract_metric(article, RETWEET_BUTTON)

        tweets.append(
            {
                "text": text,
                "author": author,
                "likes": likes,
                "reposts": reposts,
                "feed": feed,
                "feed_label": FEED_LABELS.get(feed, feed),
            }
        )

    return tweets


async def _extract_author(article) -> str:
    name_el = article.locator(USER_NAME)
    if await name_el.count() == 0:
        return "desconhecido"
    return (await name_el.first.inner_text()).strip().split("\n")[0]


async def _extract_metric(article, selector: str) -> str | None:
    el = article.locator(selector)
    if await el.count() == 0:
        return None
    return await el.first.get_attribute("aria-label")


def _filter_tweets(tweets: list[dict]) -> list[dict]:
    """Remove empty, duplicate, and very short tweets."""
    seen: set[str] = set()
    filtered: list[dict] = []

    for tweet in tweets:
        text = tweet.get("text", "").strip()
        if not text or len(text) < MIN_TWEET_LENGTH:
            continue

        normalized = " ".join(text.lower().split())
        if normalized in seen:
            continue

        seen.add(normalized)
        filtered.append(tweet)

    return filtered


def topic_slug(topic: str) -> str:
    slug = re.sub(r"[^\w\-]+", "_", topic.strip().lower())
    return slug.strip("_")[:60] or "tema"

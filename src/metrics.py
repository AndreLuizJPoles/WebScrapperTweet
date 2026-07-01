import re


def parse_count(label: str | None) -> int:
    """Parse X aria-label metrics like '51 Curtidas' or '4.000 reposts'."""
    if not label:
        return 0
    match = re.search(r"([\d,.]+)", label.replace(",", ""))
    if not match:
        return 0
    raw = match.group(1).replace(".", "")
    try:
        return int(raw)
    except ValueError:
        return 0


def enrich_tweet(tweet: dict) -> dict:
    likes = parse_count(tweet.get("likes"))
    reposts = parse_count(tweet.get("reposts"))
    return {
        **tweet,
        "likes_count": likes,
        "reposts_count": reposts,
        "score": likes + reposts * 2,
    }


def rank_tweets(tweets: list[dict], limit: int) -> list[dict]:
    """Deduplicate by text and sort by engagement score."""
    seen: set[str] = set()
    ranked: list[dict] = []

    for tweet in sorted(tweets, key=lambda t: enrich_tweet(t)["score"], reverse=True):
        text = tweet.get("text", "").strip()
        if not text:
            continue
        key = " ".join(text.lower().split())
        if key in seen:
            continue
        seen.add(key)
        ranked.append(enrich_tweet(tweet))
        if len(ranked) >= limit:
            break

    return ranked

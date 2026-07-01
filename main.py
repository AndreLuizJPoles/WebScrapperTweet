"""Bot de tendências do X.com — coleta, resume e publica tweets."""

import argparse
import asyncio
import sys

from src.browser import create_browser_context, ensure_logged_in
from src.config import HEADLESS, ensure_dirs
from src.generator import generate_tweet
from src.poster import post_tweet
from src.search import search_tweets
from src.trends import get_top_trend


async def run(dry_run: bool = False, manual_topic: str | None = None) -> None:
    ensure_dirs()

    context, playwright = await create_browser_context(headless=HEADLESS)
    page = context.pages[0] if context.pages else await context.new_page()

    try:
        await ensure_logged_in(page)

        if manual_topic:
            topic_name = manual_topic
            print(f"Usando tópico manual: {topic_name}")
        else:
            print("Buscando tópico em alta...")
            trend = await get_top_trend(page)
            topic_name = trend["name"]
            print(f"Tendência #1: {topic_name}")
            if trend.get("tweet_count"):
                print(f"  Volume: {trend['tweet_count']}")

        print(f"Coletando tweets sobre '{topic_name}'...")
        tweets = await search_tweets(page, topic_name)
        print(f"  {len(tweets)} tweets coletados")

        if len(tweets) < 3:
            print(
                "Aviso: menos de 3 tweets coletados. O resumo pode ser impreciso.",
                file=sys.stderr,
            )

        print("Gerando tweet com Groq...")
        summary = generate_tweet(topic_name, tweets)
        print(f"\nTweet gerado ({len(summary)} chars):\n{summary}\n")

        if dry_run:
            print("Modo dry-run: tweet NÃO foi publicado.")
            return

        print("Publicando tweet...")
        await post_tweet(page, summary)

    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
    finally:
        await context.close()
        await playwright.stop()


def main() -> None:
    parser = argparse.ArgumentParser(description="Bot de tendências do X.com")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Coleta e gera o tweet, mas não publica",
    )
    parser.add_argument(
        "--topic",
        type=str,
        default=None,
        help="Usar um tópico fixo em vez de buscar tendências",
    )
    args = parser.parse_args()
    asyncio.run(run(dry_run=args.dry_run, manual_topic=args.topic))


if __name__ == "__main__":
    main()

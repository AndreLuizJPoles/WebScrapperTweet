"""Pesquisa tweets famosos e recentes sobre um tema no X.com."""

import argparse
import asyncio
import json
import sys

from src.browser import create_browser_context, ensure_logged_in
from src.config import HEADLESS, OUTPUT_DIR, ensure_dirs
from src.search import search_tweets, topic_slug

MODE_MAP = {
    "ambos": "both",
    "both": "both",
    "top": "top",
    "populares": "top",
    "recentes": "live",
    "live": "live",
}


def _print_results(topic: str, tweets: list[dict], mode: str) -> None:
    mode_label = {
        "both": "populares + recentes",
        "top": "populares",
        "live": "recentes",
    }.get(mode, mode)

    print()
    print(f"=== Tweets sobre: {topic} ({mode_label}) ===")
    print(f"Encontrados: {len(tweets)}\n")

    for i, tweet in enumerate(tweets, 1):
        author = tweet.get("author", "desconhecido")
        likes = tweet.get("likes_count", 0)
        reposts = tweet.get("reposts_count", 0)
        feed = tweet.get("feed_label", tweet.get("feed", ""))
        text = tweet.get("text", "").replace("\n", " ")

        print(f"#{i}  @{author}  |  {likes} curtidas  |  {reposts} reposts  |  {feed}")
        print(f"    {text}\n")


def _save_search(topic: str, tweets: list[dict], mode: str) -> str:
    slug = topic_slug(topic)
    path = OUTPUT_DIR / f"search_{slug}.json"
    payload = {
        "topic": topic,
        "mode": mode,
        "count": len(tweets),
        "tweets": tweets,
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(path)


async def run(topic: str, limit: int, mode: str, headless: bool) -> None:
    ensure_dirs()

    context, playwright = await create_browser_context(headless=headless)
    page = context.pages[0] if context.pages else await context.new_page()

    try:
        await ensure_logged_in(page)
        print(f"Pesquisando '{topic}' no X...")
        tweets = await search_tweets(page, topic, mode=mode, limit=limit)

        if not tweets:
            print("Nenhum tweet encontrado. Tente outro tema ou verifique o login.", file=sys.stderr)
            sys.exit(1)

        _print_results(topic, tweets, mode)
        saved = _save_search(topic, tweets, mode)
        print(f"Resultado salvo em: {saved}")
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
    finally:
        await context.close()
        await playwright.stop()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Pesquisa tweets famosos e recentes sobre um tema no X.com",
        epilog='Exemplo: pesquisar.exe "Copa do Mundo" --limite 20',
    )
    parser.add_argument(
        "tema",
        nargs="?",
        help="Tema ou palavra-chave para pesquisar",
    )
    parser.add_argument(
        "--limite",
        type=int,
        default=15,
        help="Quantidade de tweets (padrão: 15)",
    )
    parser.add_argument(
        "--modo",
        choices=["ambos", "top", "recentes", "populares"],
        default="ambos",
        help="ambos = populares + recentes (padrão), top, recentes",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Rodar sem abrir janela do navegador",
    )
    args = parser.parse_args()

    if not args.tema:
        parser.print_help()
        print("\nErro: informe um tema.", file=sys.stderr)
        sys.exit(1)

    mode = MODE_MAP[args.modo]
    headless = args.headless or HEADLESS
    asyncio.run(run(args.tema, args.limite, mode, headless))


if __name__ == "__main__":
    main()

from openai import OpenAI

from src.config import GROQ_API_KEY, GROQ_BASE_URL, GROQ_MODEL
from src.metrics import parse_count

MAX_TWEET_LENGTH = 280

_SYSTEM_PROMPT = """\
Você é um brasileiro comum postando no X, não jornalista nem bot de resumo.

Escreva UM tweet reagindo à trend — tom de timeline, opinião leve, natural.
Evite: "Parece que", "Muita gente está", "Resumindo", "As pessoas estão", \
hashtag forçada, tom de curadoria ou manchete.
Pode usar gíria leve (né, po, kkk) se couber, sem exagero.
Máximo 280 caracteres. Sem aspas envolvendo o tweet.\
"""

_BAD_PATTERNS = (
    "parece que",
    "muita gente",
    "muitas pessoas",
    "resumindo",
    "as pessoas estão",
    "as pessoas estao",
    "o que as pessoas",
    "estão falando",
    "estao falando",
)


def _client() -> OpenAI:
    if not GROQ_API_KEY:
        raise RuntimeError(
            "GROQ_API_KEY não configurada. Crie uma chave gratuita em "
            "https://console.groq.com e defina no arquivo .env"
        )
    return OpenAI(api_key=GROQ_API_KEY, base_url=GROQ_BASE_URL)


def generate_tweet(topic: str, tweets: list[dict]) -> str:
    """Generate a natural Portuguese tweet using Groq (free tier)."""
    client = _client()
    samples = _format_samples(tweets)

    prompt = (
        f"Trend: {topic}\n\n"
        f"Alguns posts da timeline (ignore spam/bots):\n{samples}\n\n"
        f"Escreva como se VOCÊ estivesse comentando o assunto agora.\n"
        f"Ruim: 'Parece que muita gente está cansada de...'\n"
        f"Bom: 'cansei de gringo dando pitaco em copa, volta pro baseball logo'\n"
        f"Máximo {MAX_TWEET_LENGTH} caracteres."
    )

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": _SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        max_tokens=150,
        temperature=0.92,
    )

    tweet = _clean_tweet(response.choices[0].message.content.strip())

    if _sounds_robotic(tweet):
        tweet = _humanize(client, topic, tweet)

    if len(tweet) > MAX_TWEET_LENGTH:
        tweet = _retry_shorter(client, topic, tweet)

    if len(tweet) > MAX_TWEET_LENGTH:
        tweet = tweet[: MAX_TWEET_LENGTH - 3].rstrip() + "..."

    return tweet


def _rank_tweets(tweets: list[dict]) -> list[dict]:
    """Prefer engaged tweets; deprioritize all-caps spam."""

    def score(t: dict) -> tuple[int, int]:
        text = t.get("text", "")
        caps_ratio = sum(1 for c in text if c.isupper()) / max(len(text), 1)
        spam_penalty = 1 if caps_ratio > 0.55 and len(text) > 80 else 0
        likes = parse_count(t.get("likes"))
        return (likes, -spam_penalty)

    return sorted(tweets, key=score, reverse=True)


def _format_samples(tweets: list[dict]) -> str:
    """Format top collected tweets for the prompt."""
    ranked = _rank_tweets(tweets)[:8]
    lines = []
    for i, t in enumerate(ranked, 1):
        author = t.get("author", "desconhecido")
        text = t.get("text", "").replace("\n", " ")
        lines.append(f"{i}. @{author}: {text}")
    return "\n".join(lines) if lines else "(nenhum tweet coletado)"


def _clean_tweet(text: str) -> str:
    text = text.strip().strip('"').strip("'")
    if text.startswith("Tweet:"):
        text = text[6:].strip()
    return text


def _sounds_robotic(text: str) -> bool:
    lower = text.lower()
    return any(p in lower for p in _BAD_PATTERNS)


def _humanize(client: OpenAI, topic: str, original: str) -> str:
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": _SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"Reescreva este tweet sobre '{topic}' com tom mais humano de timeline. "
                    f"Menos formal, menos 'resumo'. Máximo {MAX_TWEET_LENGTH} chars:\n\n{original}"
                ),
            },
        ],
        max_tokens=150,
        temperature=0.95,
    )
    return _clean_tweet(response.choices[0].message.content.strip())


def _retry_shorter(client: OpenAI, topic: str, original: str) -> str:
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": "Você encurta tweets mantendo tom casual."},
            {
                "role": "user",
                "content": (
                    f"Encurte para no máximo {MAX_TWEET_LENGTH} caracteres, "
                    f"mantendo tom natural:\n\n{original}"
                ),
            },
        ],
        max_tokens=150,
        temperature=0.7,
    )
    return _clean_tweet(response.choices[0].message.content.strip())

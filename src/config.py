import os
import random
import sys
from pathlib import Path

from dotenv import load_dotenv


def _project_root() -> Path:
    env_root = os.getenv("WEBSCRAPPER_ROOT")
    if env_root:
        return Path(env_root).resolve()

    if getattr(sys, "frozen", False):
        exe_dir = Path(sys.executable).resolve().parent
        candidates: list[Path] = []
        current = exe_dir
        while True:
            candidates.append(current)
            if current.parent == current:
                break
            current = current.parent

        # Prefer project root (.env + session), not dist/pesquisar/session vazio
        for candidate in reversed(candidates):
            if (candidate / ".env").is_file() and (candidate / "session").is_dir():
                return candidate

        for candidate in reversed(candidates):
            if (candidate / "session").is_dir():
                return candidate

        return exe_dir

    return Path(__file__).resolve().parent.parent


PROJECT_ROOT = _project_root()
PLAYWRIGHT_BROWSERS_DIR = PROJECT_ROOT / ".playwright-browsers"
if PLAYWRIGHT_BROWSERS_DIR.is_dir():
    os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", str(PLAYWRIGHT_BROWSERS_DIR))

load_dotenv(PROJECT_ROOT / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
GROQ_BASE_URL = "https://api.groq.com/openai/v1"
TWEET_SAMPLE_SIZE = int(os.getenv("TWEET_SAMPLE_SIZE", "15"))
HEADLESS = os.getenv("HEADLESS", "false").lower() in ("true", "1", "yes")
LOCALE = os.getenv("LOCALE", "pt-BR")
# "chrome" = Google Chrome instalado (menos bloqueio no X). Vazio = Chromium do Playwright.
BROWSER_CHANNEL = os.getenv("BROWSER_CHANNEL", "chrome").strip() or None

SESSION_DIR = PROJECT_ROOT / "session"
OUTPUT_DIR = PROJECT_ROOT / "output"


def human_delay() -> float:
    """Return a random delay in seconds for human-like pacing."""
    return random.uniform(1.5, 3.0)


def thinking_delay() -> float:
    """Longer pause before important actions (compose, post)."""
    return random.uniform(2.0, 4.5)


def typing_delay_ms() -> int:
    """Per-character delay when typing a tweet."""
    return random.randint(35, 85)


def ensure_dirs() -> None:
    """Create session and output directories if they do not exist."""
    SESSION_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

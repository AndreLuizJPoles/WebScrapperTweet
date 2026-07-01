import asyncio
import shutil

from src.config import BROWSER_CHANNEL, LOCALE, SESSION_DIR, human_delay
from playwright.async_api import BrowserContext, Page, async_playwright

COMPOSE_BUTTON = '[data-testid="SideNav_NewTweet_Button"]'
HOME_URL = "https://x.com/home"

_STEALTH_INIT_SCRIPT = """
Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
"""


def _launch_kwargs(headless: bool) -> dict:
    return {
        "user_data_dir": str(SESSION_DIR),
        "headless": headless,
        "locale": LOCALE,
        "viewport": {"width": 1280, "height": 900},
        "args": ["--disable-blink-features=AutomationControlled"],
        "ignore_default_args": ["--enable-automation"],
    }


async def create_browser_context(headless: bool = False) -> tuple[BrowserContext, object]:
    """Launch Chromium with a persistent context for session reuse."""
    playwright = await async_playwright().start()
    kwargs = _launch_kwargs(headless)

    if BROWSER_CHANNEL:
        kwargs["channel"] = BROWSER_CHANNEL
        try:
            context = await playwright.chromium.launch_persistent_context(**kwargs)
        except Exception:
            kwargs.pop("channel", None)
            context = await playwright.chromium.launch_persistent_context(**kwargs)
    else:
        context = await playwright.chromium.launch_persistent_context(**kwargs)

    await context.add_init_script(_STEALTH_INIT_SCRIPT)
    return context, playwright


def clear_session() -> None:
    """Remove saved browser session (use after rate-limit or failed login)."""
    if SESSION_DIR.exists():
        shutil.rmtree(SESSION_DIR)
    SESSION_DIR.mkdir(parents=True, exist_ok=True)


async def human_delay_async() -> None:
    """Async wrapper around the human delay helper."""
    await asyncio.sleep(human_delay())


async def is_logged_in(page: Page) -> bool:
    """Check whether the user appears to be logged in."""
    if "x.com/home" in page.url or "twitter.com/home" in page.url:
        return True

    compose = page.locator(COMPOSE_BUTTON)
    try:
        return await compose.is_visible(timeout=3000)
    except Exception:
        return False


async def ensure_logged_in(page: Page) -> None:
    """Navigate to home and verify the session is still valid."""
    await page.goto(HOME_URL, wait_until="domcontentloaded")
    await human_delay_async()

    if not await is_logged_in(page):
        raise RuntimeError(
            "Sessão expirada ou não encontrada. Execute 'python login.py' para fazer login."
        )

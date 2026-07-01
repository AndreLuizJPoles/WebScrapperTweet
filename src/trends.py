import re

from playwright.async_api import Page

from src.browser import human_delay_async
from src.config import OUTPUT_DIR

TRENDING_URL = "https://x.com/explore/tabs/trending"
TREND_ITEM = '[data-testid="trend"]'
TREND_NAME = '[data-testid="trend"] span'
TREND_LINK = 'a[href*="/search?q="]'


async def get_top_trend(page: Page) -> dict:
    """Scrape the #1 trending topic from X.com explore page."""
    await page.goto(TRENDING_URL, wait_until="domcontentloaded")
    await human_delay_async()

    try:
        await page.wait_for_selector(TREND_ITEM, timeout=15000)
    except Exception:
        screenshot_path = OUTPUT_DIR / "error.png"
        await page.screenshot(path=str(screenshot_path))
        raise RuntimeError(
            f"Não foi possível carregar tendências. Screenshot salvo em {screenshot_path}"
        )

    trend = page.locator(TREND_ITEM).first
    name = await _extract_trend_name(trend)
    tweet_count = await _extract_tweet_count(trend)
    url = await _extract_trend_url(page, trend, name)

    return {"name": name, "tweet_count": tweet_count, "url": url}


async def _extract_trend_name(trend) -> str:
    """Extract the trending topic name with fallback selectors."""
    for selector in [
        'span:has-text("#")',
        "span",
        "div",
    ]:
        elements = trend.locator(selector)
        count = await elements.count()
        for i in range(count):
            text = (await elements.nth(i).inner_text()).strip()
            if text and not _looks_like_count(text):
                return text.lstrip("#").strip()

    text = (await trend.inner_text()).strip().split("\n")[0]
    return text.lstrip("#").strip()


async def _extract_tweet_count(trend) -> str | None:
    """Extract optional tweet count from trend element."""
    full_text = await trend.inner_text()
    match = re.search(r"([\d.,]+[KMB]?)\s*(Posts|Tweets|postagens|tweets)?", full_text, re.I)
    if match:
        return match.group(0).strip()
    return None


async def _extract_trend_url(page: Page, trend, name: str) -> str:
    """Build or extract the search URL for the trending topic."""
    link = trend.locator(TREND_LINK).first
    if await link.count() > 0:
        href = await link.get_attribute("href")
        if href:
            if href.startswith("http"):
                return href
            return f"https://x.com{href}"

    from urllib.parse import quote

    return f"https://x.com/search?q={quote(name)}&src=trend_click"


def _looks_like_count(text: str) -> bool:
    """Heuristic to skip tweet count labels."""
    return bool(re.match(r"^[\d.,]+[KMB]?\s*(Posts|Tweets|postagens)?$", text, re.I))

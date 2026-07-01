import asyncio
import random

from playwright.async_api import Locator, Page, expect

from src.browser import human_delay_async
from src.config import OUTPUT_DIR, thinking_delay, typing_delay_ms

COMPOSE_BUTTON = '[data-testid="SideNav_NewTweet_Button"]'
COMPOSE_DIALOG = '[role="dialog"][aria-modal="true"]'
TWEET_BUTTON = '[data-testid="tweetButton"]'
COMPOSER_EDITABLE = '[data-testid="tweetTextarea_0RichTextInputContainer"]'
HOME_URL = "https://x.com/home"


async def _thinking_pause() -> None:
    await asyncio.sleep(thinking_delay())


async def _composer_text(editable: Locator) -> str:
    return (await editable.inner_text()).strip()


async def _fill_composer(page: Page, editable: Locator, text: str) -> None:
    """Fill X's composer with human-like pacing."""
    await editable.scroll_into_view_if_needed()
    await editable.click()
    await human_delay_async()

    await editable.click()
    await editable.press_sequentially(text, delay=typing_delay_ms())
    await human_delay_async()

    if len(await _composer_text(editable)) >= 5:
        return

    await page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    await page.evaluate(
        "async (value) => { await navigator.clipboard.writeText(value); }",
        text,
    )
    await editable.click()
    await page.keyboard.press("Control+a")
    await page.keyboard.press("Control+v")
    await human_delay_async()

    if len(await _composer_text(editable)) >= 5:
        return

    await editable.evaluate(
        """
        (el, value) => {
            el.focus();
            el.textContent = value;
            el.dispatchEvent(
                new InputEvent("input", {
                    bubbles: true,
                    cancelable: true,
                    inputType: "insertText",
                    data: value,
                })
            );
        }
        """,
        text,
    )
    await human_delay_async()

    if len(await _composer_text(editable)) < 5:
        raise RuntimeError("Não foi possível inserir texto no composer do X")


async def _post_succeeded(page: Page, dialog: Locator, editable: Locator) -> bool:
    """Detect success even when X keeps an empty compose modal open."""
    for _ in range(24):
        await asyncio.sleep(0.5)

        if await page.locator('[data-testid="toast"]').count() > 0:
            return True

        if not await dialog.is_visible():
            return True

        if len(await _composer_text(editable)) < 3:
            return True

    return False


async def _close_compose_if_open(page: Page, dialog: Locator) -> None:
    if await dialog.is_visible():
        await page.keyboard.press("Escape")
        await human_delay_async()


async def post_tweet(page: Page, text: str) -> None:
    """Compose and publish a tweet via browser automation."""
    await page.goto(HOME_URL, wait_until="domcontentloaded")
    await human_delay_async()
    await _thinking_pause()

    dialog = page.locator(COMPOSE_DIALOG)
    editable = dialog.locator(COMPOSER_EDITABLE)

    try:
        await page.locator(COMPOSE_BUTTON).click()
        await human_delay_async()

        await dialog.wait_for(state="visible", timeout=10000)
        await editable.wait_for(state="visible", timeout=10000)
        await _fill_composer(page, editable, text)
        await _thinking_pause()

        post_btn = dialog.locator(TWEET_BUTTON)
        await expect(post_btn).to_be_enabled(timeout=15000)

        try:
            await post_btn.click(no_wait_after=True, timeout=5000)
        except Exception:
            pass

        if not await _post_succeeded(page, dialog, editable):
            raise RuntimeError("Tweet não confirmado após clicar em Postar")

        await _close_compose_if_open(page, dialog)
        print("Tweet publicado com sucesso!")
    except Exception as exc:
        if await _post_succeeded(page, dialog, editable):
            await _close_compose_if_open(page, dialog)
            print("Tweet publicado com sucesso!")
            return

        screenshot_path = OUTPUT_DIR / "error.png"
        await page.screenshot(path=str(screenshot_path))
        raise RuntimeError(
            f"Falha ao publicar tweet. Screenshot salvo em {screenshot_path}"
        ) from exc

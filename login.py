"""Script de login manual para X.com com sessão persistente."""

import argparse
import asyncio
import sys

from src.browser import clear_session, create_browser_context, is_logged_in
from src.config import BROWSER_CHANNEL, ensure_dirs

LOGIN_URL = "https://x.com"
RATE_LIMIT_HINT = (
    "Se aparecer 'Limitamos temporariamente seu acesso':\n"
    "  1. Feche o navegador e aguarde 15–30 minutos\n"
    "  2. Rode: .\\login.ps1 -Fresh\n"
    "  3. Tente logar pelo Chrome normal (x.com) no mesmo PC\n"
    "  4. Evite VPN; use a mesma rede de sempre"
)


async def main(fresh: bool) -> None:
    ensure_dirs()
    if fresh:
        print("Limpando sessão anterior em session/ ...")
        clear_session()

    browser_label = f"Google Chrome ({BROWSER_CHANNEL})" if BROWSER_CHANNEL else "Chromium"
    print(f"Abrindo X.com em {browser_label} para login manual...")
    print("Clique em 'Entrar' na página e faça login. Aguardando conclusão...")
    print()
    print(RATE_LIMIT_HINT)
    print()

    context, playwright = await create_browser_context(headless=False)
    page = context.pages[0] if context.pages else await context.new_page()

    await page.goto(LOGIN_URL, wait_until="domcontentloaded")

    max_wait_seconds = 600
    elapsed = 0
    poll_interval = 2

    while elapsed < max_wait_seconds:
        if await is_logged_in(page):
            print("Login realizado com sucesso! Sessão salva em session/.")
            await context.close()
            await playwright.stop()
            return

        await asyncio.sleep(poll_interval)
        elapsed += poll_interval

    print("Tempo esgotado aguardando login. Tente novamente.", file=sys.stderr)
    await context.close()
    await playwright.stop()
    sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Login manual no X.com")
    parser.add_argument(
        "--fresh",
        action="store_true",
        help="Apaga session/ antes de abrir (útil após bloqueio temporário)",
    )
    args = parser.parse_args()
    asyncio.run(main(fresh=args.fresh))

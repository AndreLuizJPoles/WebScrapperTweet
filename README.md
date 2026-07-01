# X.com Trend Tweet Bot

Bot em Python que monitora a tendência #1 do X.com, coleta tweets relacionados, gera um resumo com **Groq** (IA gratuita) e publica automaticamente.

## Requisitos

- Python 3.10+
- Conta no X.com
- Chave gratuita da [Groq](https://console.groq.com) (sem cartão de crédito)

## Instalação (ambiente isolado)

O projeto usa um **venv** em `.venv/` — as dependências ficam separadas do Python da máquina.

### Opção A — script automático (Windows)

```powershell
cd C:\Users\André\Documents\WebScrapperTweet
.\setup.ps1
```

### Opção B — manual

```powershell
cd C:\Users\André\Documents\WebScrapperTweet
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\playwright.exe install chromium
copy .env.example .env
```

> No Cursor/VS Code, o interpretador já aponta para `.venv` via `.vscode/settings.json`.

## Configuração

### 1. Chave gratuita da Groq

1. Acesse [console.groq.com](https://console.groq.com) e crie uma conta (Google ou e-mail).
2. Vá em **API Keys** → **Create API Key**.
3. Copie a chave (começa com `gsk_`).

O plano gratuito cobre uso pessoal deste bot sem custo.

### 2. Arquivo `.env`

```powershell
copy .env.example .env
notepad .env
```

| Variável | Descrição |
|---|---|
| `GROQ_API_KEY` | Sua chave da Groq (`gsk_...`) |
| `GROQ_MODEL` | Modelo a usar (padrão: `llama-3.3-70b-versatile`) |
| `TWEET_SAMPLE_SIZE` | Quantidade de tweets a coletar (padrão: 15) |
| `HEADLESS` | `true` para rodar sem janela, `false` para ver o navegador |
| `LOCALE` | Locale do navegador (padrão: `pt-BR`) |

Modelos gratuitos recomendados:

| Modelo | Uso |
|---|---|
| `llama-3.3-70b-versatile` | Melhor qualidade (padrão) |
| `llama-3.1-8b-instant` | Mais rápido, respostas mais curtas |

## Uso

Sempre use o Python do venv (scripts `.ps1` já fazem isso automaticamente).

### 1. Login (primeira vez)

O login é manual — o bot abre o navegador e aguarda você entrar na conta:

```powershell
.\login.ps1
# ou: .\.venv\Scripts\python.exe login.py
```

A sessão fica salva em `session/` para execuções futuras.

### 2. Teste sem publicar

```powershell
.\run.ps1 -DryRun
# ou: .\.venv\Scripts\python.exe main.py --dry-run
```

Isso busca a tendência #1, coleta tweets, gera o resumo e exibe no terminal **sem publicar**.

### 3. Executar de verdade

```powershell
.\run.ps1
# ou: .\.venv\Scripts\python.exe main.py
```

### Opções extras

```powershell
# Tópico fixo (pula tendências)
.\run.ps1 -Topic "Copa do Mundo" -DryRun
.\run.ps1 -Topic "Python"
```

## Estrutura do projeto

```
WebScrapperTweet/
├── login.py          # Login manual (primeira vez)
├── main.py           # Orquestrador principal
└── src/
    ├── config.py     # Configurações e variáveis de ambiente
    ├── browser.py    # Sessão persistente do Playwright
    ├── trends.py     # Scraping de tendências
    ├── search.py     # Coleta de tweets
    ├── generator.py  # Geração de resumo via Groq (grátis)
    └── poster.py     # Publicação do tweet
```

## Saídas

- `output/last_run.json` — snapshot dos tweets coletados na última execução
- `output/error.png` — screenshot em caso de falha no scraping ou publicação

## Sessão expirada

Se aparecer a mensagem *"Sessão expirada ou não encontrada"*, execute novamente:

```bash
python login.py
```

## Aviso legal

Este bot utiliza automação de navegador para interagir com o X.com. O uso de bots e scrapers pode violar os [Termos de Serviço do X](https://x.com/tos). Use por sua conta e risco, apenas para fins educacionais ou pessoais, e respeite os limites de uso da plataforma.

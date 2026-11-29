# Economic News and Filing Research Automation

[한국어](README.md)

A read-only project that produces **source-linked, time-bounded briefings** from news, market indicators, sector securities and corporate filings. A separate pipeline structures causal claims explicitly stated in documents and retains their source evidence.

**Experimental.** A matching quotation establishes neither factual truth nor economic causality. Semantic review can accept errors or reject valid claims. Automatic insertion of model-supported claims into the database is disabled by default.

## Current features

| Area | Implementation |
|---|---|
| US briefing | Previous US session and preceding 24 hours of news, with a 07:00 KST cutoff |
| Korean briefing | Korean market indicators and preceding 24 hours of news, with a 16:00 KST cutoff |
| Sectors | Semiconductors, biotechnology, robotics, cosmetics and secondary batteries |
| Comparison | Daily and five-trading-day returns for five ETFs and 20 selected representative stocks |
| Dynamic discovery | KIS rise rankings and collected-headline mentions nominate up to eight additional securities |
| Investor flows | Daily net purchases by individuals, foreigners and institutions for the selected stocks |
| DART | Receipt-time filtering and verbatim table extraction from up to five priority filings |
| Calendar | Upcoming US/Korean events over 14 days from Investing.com plus the official BEA calendar |
| Causal claims | Separate extraction and review of cause, effect, direction, scope, conditions, modality and channels |
| Audit trail | URLs, publication/receipt/collection timestamps, hashes, sentence/table-row IDs, raw responses and rejection reasons |

The initial surge threshold is **+10% or more** versus the previous regular-session close on the requested trading day. Representatives are a curated comparison set, not a market-cap ranking. Mention counts cover collected headlines only, not all media or social platforms. Flows do not represent the whole market.

## Data flow

```mermaid
flowchart TD
    A[RSS / market APIs / DART / release calendars] --> B[Python collection, time filtering, deduplication and raw snapshots]
    B --> C[Public article text and short excerpts]
    C --> D[Local LLM sentence selection and English translation]
    D --> E[Evidence, number, sign, period and company checks]
    B --> F[Sector returns, flows, calendars and disclosure rows]
    E --> G[Markdown briefing]
    F --> G
    C --> H[Separate causal extraction and semantic review]
    H --> I[Archive candidates and decisions; explicit database opt-in]
```

Python performs calculations and disclosure-table extraction. Local inference uses llama.cpp with Qwen3 4B and a Korean financial LoRA. English translation and review use the same base weights with the adapter disabled. There is no local training or paid LLM API call.

## Run

The example uses Python 3.11 and `uv`. Follow the [model guide](docs/local_krx_model.md) before inference.

```bash
uv sync --extra dev
cp .env.example .env
uv run python -m research_automation init-db
uv run python -m research_automation doctor
uv run pytest -q
uv run python -m scripts.daily_brief --session-date 2026-11-27 --region both --historical
uv run python -m scripts.install_brief_schedule
```

Configure your DART, Meritz and KIS credentials in `.env`. SEC access requires a `SEC_USER_AGENT` containing a real contact. Credentials, account identifiers, databases, weights and raw response archives are excluded from Git.

The Mac user's `launchd` runs jobs at 07:00 and 16:00 KST. The machine must be available: missed powered-off runs are not automatically backfilled at boot. Runs delayed until wake are labelled as late collection. Publication means a local file, not a GitHub upload, email or message.

## Observed execution

A historical reconstruction for the 2026-11-27 trading session produced the following. These are not overall accuracy or investment-performance metrics.

- Five ETFs, 20 representatives and eight dynamic candidates: 33 price series and flows for 28 stocks.
- Company-mention counts over 88 collected headlines.
- 115 DART filings assigned to the information window; 59 with unconfirmed receipt times retained separately as references.
- Five original filings yielded 58 retained table rows. Not all were displayed or independently validated.
- Report assembly used saved news-summary responses with zero additional model calls.
- 157 tests passed. The local scheduler environment and deployed imports were checked; sustained future on-time publication still requires observation.

[Korean-session example](reports/2026-11-27_kr_brief.md) · [US-session example](reports/2026-11-27_us_brief.md) · [Execution counts](reports/validation.json)

## Limitations

RSS and search offer partial coverage. Headline-only items are not presented as full-article analysis. Present-day historical news, prices and calendars do not guarantee their unrevised point-in-time state. Current rise rankings are separate from historical closing-time rankings.

Disclosure-row extraction does not interpret every narrative passage or predict stock-price effects. Review by the same local model is not independent validation. There is no independent labelled dataset supporting general Precision/Recall claims. Whole-market KRX flows, complete ECOS/FRED cross-checking of causal claims and a finished knowledge-graph browser are not included. There is no order execution or automated trading.

## Documentation

Each guide contains Korean and English explanations.

- [Architecture and module map](docs/ARCHITECTURE.md)
- [Briefing operations and replay](docs/news_briefing.md)
- [Data sources and coverage](docs/DATA_SOURCES.md)
- [Causal-claim review](docs/CLAIM_REVIEW.md)
- [Local model](docs/local_krx_model.md)
- [SEC access](docs/SEC_ACCESS.md)
- [Price and flow conventions](docs/PRICE_SESSIONS.md)

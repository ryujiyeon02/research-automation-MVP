# 경제 뉴스와 공시 리서치 자동화 / Economic News and Filing Research Automation

[브리핑 미리보기](#최근-브리핑) · [Briefing previews](#recent-briefings) · [데이터 흐름 / Data flow](#데이터-흐름--data-flow)

## 한국어

국내외 뉴스, 시장 지표, 수급, 경제 일정, 공시를 모아 **출처와 정보 마감 시각을 확인할 수 있는 일일 브리핑**을 만드는 프로젝트입니다. 문서에 서술된 인과 주장을 원문 근거와 함께 구조화하는 명령도 별도로 제공합니다.

### 최근 브리핑

<!-- brief-preview:ko:start -->

공개 저장된 미국·한국 최신호입니다. 괄호는 지표 관측일입니다.

| 시장 | 정보 마감 (KST) | 주요 지표 | 전체 보고서 |
|---|---|---|---|
| **미국** | 2026-11-29 07:00 | S&P 500 **+1.60%** (2026-11-27), 나스닥 종합 **+2.31%** (2026-11-27), 필라델피아 반도체 **+4.69%** (2026-11-27), 미국 10년물 **4.85%** (2026-11-25) · 당일 종가 자료 없음 | [자세히 보기](reports/2026-11-28_us_auto_brief.md) |
| **한국** | 2026-11-27 16:00 | 코스피 **+4.34%**, 코스닥 **+8.13%**, 원/달러 **+0.02%** (2026-11-26) · 사후 재현 | [자세히 보기](reports/2026-11-27_kr_brief.md) |

<!-- brief-preview:ko:end -->

### 모델과 사용 범위

**한국어 금융·경제 질의응답에 맞춰 파인튜닝된 `Qwen3-4B-KRX-Finance` 어댑터를 사용합니다.** 공개 모델 설명에 따르면 금리·채권·거시경제·금융 개념을 다루는 한국어 QA를 대상으로 SFT(지도 미세조정)와 DPO(선호도 최적화)를 적용했습니다. 프로젝트에서는 공개 어댑터를 Qwen3-4B-Instruct-2507 Q4_K_M에 붙여 llama.cpp로 로컬 실행합니다. 어댑터 학습은 공개 모델 제작자가 수행했습니다. [공개 모델 설명](https://huggingface.co/mjun/Qwen3-4B-KRX-Finance)

미국장 금리·채권 해설 주제 선택, 한국장 업종 해설, 뉴스 핵심 문장 선택에 금융 어댑터를 사용합니다. 영어 기사의 한국어 번역과 번역 검토는 같은 Qwen3 기본 모델에서 어댑터를 끄고 진행합니다. 별도의 인과 주장 추출 명령은 설정된 로컬 모델을 사용합니다.

| 항목 | 하는 일 |
|---|---|
| 미국 07:00 · 한국 16:00 KST | 정해진 마감 시각까지의 직전 24시간 뉴스와 시장 지표 정리 |
| 미국 시장 해설 | 지수 등락률과 금리 관측일을 구분하고, 동일 관측일 10년물과 3년물의 차이를 bp로 표시합니다. 금융 어댑터가 출처가 있는 한국어 해설을 골라 붙입니다. |
| 한국 관심 업종 | 반도체·바이오·로봇·화장품·이차전지 ETF 5개와 지정 대표주 20종목의 전일·5거래일 등락률 |
| 급등·언급 종목과 수급 | 한투 순위·기사 제목에서 최대 8종목 추가. 수집 후보에서 전일 종가 대비 +10% 이상 확인. 개인·외국인·기관 순매수 정리 |
| 업종 흐름 해설 | 모델이 대표주와 비교주를 고르고, 기사에서 시장 움직임을 설명한 표현과 공시에서 대조할 자료를 찾음. Python이 거래일·종목코드·근거 문구를 확인해 한 단락으로 조립 |
| DART·경제 일정 | 접수 시각을 대조하고 중요 공시 최대 5건의 원문 표 행 확보. Investing.com과 BEA에서 향후 14일 발표 일정 확인 |
| 인과 주장 | 문서의 원인·결과·방향·전달 경로와 근거 추출. 저장 옵션을 지정하면 SQLite에 문서별 노드와 근거가 연결된 간선 보존 |

### 실제 실행 예시

2026-11-27 한국장 자료를 사후 수집한 시험에서 ETF 5개, 주식 28종목의 가격과 수급을 확보했습니다. 기사 제목 88개에서 종목 언급을 집계했고 DART 공시 115건을 정보창에 포함했습니다. 접수 시각을 확인하지 못한 59건은 참고로 분리했으며, 공시 원문 5건에서 표 행 58개를 보존했습니다.

**로봇 업종 예시.** KODEX 로봇액티브는 전일 대비 **+6.21%**, 대표주 4개는 모두 상승했습니다. 모델은 **레인보우로보틱스 +13.92%**와 비교주 **로보티즈 +8.38%**를 골랐습니다. Python은 레인보우로보틱스의 외국인 **53.49억원**, 기관 **342.78억원** 순매수를 원자료에서 확인해 표시했습니다. 함께 고른 기사는 로봇 수요 확대 기대를 다뤘으며, 상승 원인 판단은 보류했습니다.

저장된 자료를 재사용한 해설 시험에서는 업종 5개를 다뤘습니다. 보고서 단락에는 ETF·종목의 종가 등락률, 수급, 매체의 설명, 확보된 경우 당일 공시 원문 행을 함께 표시합니다. 기사 본문과 공시 원문 행에서 공통 표현을 확인할 수 없으면 사건 연결을 보류합니다.

반도체 항목은 금감원의 반도체 펀더멘털 점검 보도와 SK하이닉스의 특수관계인 증여 공시를 함께 표시했습니다. 이 실행에서 모델이 제안한 공통 표현 5건은 원문 대조를 통과하지 못했습니다. 코드 테스트 161개가 통과했습니다.

### LLM 의미 검토 예시

인과 주장 추출에서는 LLM이 원인, 결과, 방향, 근거를 JSON으로 작성합니다. 검토 단계에서 Python 규칙으로 결론을 내릴 수 없는 경우 LLM이 원문을 다시 읽어 원인과 결과의 역할, 증가·감소, 실제·전망을 응답합니다. Python은 그 응답을 후보와 대조해 통과, 제외, 보류를 기록합니다. [검토 코드](research_automation/llm/review.py)

11월 29일, 규칙만으로 판정되지 않는 기존 합성 사례 3건을 두 모델 설정으로 로컬에서 다시 돌렸습니다. 별도로 진행한 한국어 ‘때문에’ 규칙 시험에서는 Python만으로 정상 후보 1건을 통과시키고 방향·실제/전망을 바꾼 2건을 제외했습니다.

| 원문과 검토 대상 | 금융 어댑터 활성 | Qwen3 기본 모델 |
|---|---|---|
| 운송비 하락으로 유럽 제조 부문의 영업이익률 상승. 같은 관계를 제시한 정상 후보 | 원인의 변화를 ‘상승’, 실제를 ‘전망’으로 읽어 오제외 | 하락과 실제를 읽어 통과 |
| 에너지 가격 상승 → 제조 비용 증가. 후보에서 원인과 결과를 뒤집음 | 제외했으나, 뒤집힌 역할을 맞다고 보고 실제를 전망으로 잘못 읽음 | 뒤집힌 역할을 찾아 제외 |
| 배터리 부문과 ESS 부문의 원인이 따로 제시됨. 후보에서 배터리 부문의 원인을 ESS에 연결 | 제외했으나, 잘못 연결한 원인을 맞다고 보고 실제를 전망으로 잘못 읽음 | 추가 전달 경로 검토에서 잘못 연결된 원인을 찾아 제외 |

금융 어댑터는 최종 라벨 **2/3**이 일치했고, 두 제외의 근거는 틀렸습니다. 기본 모델은 **3/3**이 일치했습니다. 세 사례 비교이며, 전체 Precision과 Recall은 독립된 문서 표본에서 측정해야 합니다. [운송비·ESS 사례](tests/fixtures/semantic_review_holdout.json) · [원인·결과 역전 사례](tests/fixtures/semantic_review_cases.json)

### 적용 범위와 한계

수급과 업종 등락률은 선택 표본을 설명합니다. 기사 언급 횟수는 수집한 제목을 기준으로 계산하며, 제목만 확보한 경우 그 사실을 표시합니다. 과거 재현은 현재 조회한 자료를 사용하므로 당시의 기사·순위·시세·일정을 완전히 복원하지 못합니다.

기본 실행은 후보와 판정 기록을 파일에 보존합니다. `--store-model-supported`를 지정하면 `reported_claim`과 함께 `claim_nodes`·`claim_edges`를 저장합니다. 같은 문서에서 각각 근거가 있는 두 관계가 동일한 중간 변수명을 쓰면 노드를 공유합니다. `claim-graph`로 노드·간선·근거·출처를 조회할 수 있습니다. 문서 간 변수 통합과 예전 주장 자동 소급은 지원 범위 밖입니다.

## English

This project creates **daily briefings with traceable sources and information cutoffs** from international and Korean news, market data, investor flows, economic calendars, and filings. A separate command structures causal claims stated in documents and retains source evidence.

### Recent briefings

<!-- brief-preview:en:start -->

Latest published issues by market. Dates in parentheses are observation dates.

| Market | Cutoff (KST) | Key indicators | Full issue |
|---|---|---|---|
| **US** | 2026-11-29 07:00 | S&P 500 **+1.60%** (2026-11-27), Nasdaq Composite **+2.31%** (2026-11-27), Philadelphia Semiconductor **+4.69%** (2026-11-27), US 10-year yield **4.85%** (2026-11-25) · No same-session closing data | [Read the full report in Korean](reports/2026-11-28_us_auto_brief.md) |
| **Korea** | 2026-11-27 16:00 | KOSPI **+4.34%**, KOSDAQ **+8.13%**, USD/KRW **+0.02%** (2026-11-26) · Historical reconstruction | [Read the full report in Korean](reports/2026-11-27_kr_brief.md) |

<!-- brief-preview:en:end -->

### Model and roles

**The project uses `Qwen3-4B-KRX-Finance`, a public adapter fine-tuned for Korean financial and economic question answering.** Its model card describes supervised fine-tuning (SFT) and direct preference optimization (DPO) for Korean QA about interest rates, bonds, macroeconomics, and financial concepts. The project loads the existing adapter onto Qwen3-4B-Instruct-2507 Q4_K_M and runs inference locally with llama.cpp. The adapter publisher performed the fine-tuning. [Model card](https://huggingface.co/mjun/Qwen3-4B-KRX-Finance)

The adapter selects source-linked explanations for US rates, drafts Korean sector commentary, and selects key news sentences. English-to-Korean translation and translation review use the same Qwen3 base model with the adapter disabled. The separate causal-claim command uses the configured local model.

| Area | What the project does |
|---|---|
| US 07:00 · Korea 16:00 KST | Summarizes market indicators and news from the 24 hours ending at each cutoff |
| US market context | Shows index returns and dated rate observations, computes same-date 10-year minus 3-year yields in basis points, and selects source-linked Korean explanations. |
| Korean sectors | Compares daily and five-session returns for five ETFs and 20 curated stocks across semiconductors, biotech, robotics, cosmetics, and batteries |
| Movers, mentions, and flows | Adds up to eight candidates from KIS rankings and headline mentions. Flags examined stocks up at least 10% versus the previous close and reports net buying by individuals, foreigners, and institutions |
| Sector commentary | The model selects a stock and peer and identifies an explanation in the news and a filing to compare. Python checks dates, stock codes, and evidence and assembles one paragraph |
| DART and calendars | Checks filing receipt times, retains source-table rows from up to five priority filings, and collects upcoming 14-day events from Investing.com and BEA |
| Causal claims | Extracts stated causal links with evidence and decision logs. Opt-in storage writes per-document nodes and evidence-linked edges to SQLite |

### Observed example

A reconstruction for the November 27, 2026 Korean session collected prices for five ETFs and 28 stocks, investor flows for those 28 stocks, and mention counts from 88 headlines. It included 115 DART filings, kept 59 with unconfirmed receipt times as references, and retained 58 table rows from five originals.

**Robotics example.** KODEX Robotics Active gained **6.21%** and all four selected stocks rose. The model selected **Rainbow Robotics (+13.92%)** and **ROBOTIS (+8.38%)** for comparison. Python verified Rainbow Robotics' net purchases of **KRW 5.349 billion** by foreign investors and **KRW 34.278 billion** by institutions. The accompanying article discussed expected demand growth. The briefing withheld judgment on what caused the move.

The saved-data test covered five sectors. Each paragraph combines ETF and stock returns, flows, the news outlet's explanation, and a source-table row where available. An event link is held unless its shared wording is anchored in both the article body and the filing row.

The semiconductor note paired coverage of a regulator's review of sector fundamentals with an SK hynix related-party donation filing for comparison. All five proposed shared phrases failed source validation in this run. The code test suite passed 161 tests.

### LLM semantic review examples

The LLM extracts the stated cause, effect, direction, and supporting text as JSON. When Python's rules leave a case unresolved, the LLM rereads the source to identify roles, increases or decreases, and actual versus forecast statements. Python compares those readings with the candidate and records whether it passes, is rejected, or is held. [Review code](research_automation/llm/review.py)

On November 29, three existing synthetic cases that reached the model fallback were run locally with both model settings. A separate Korean *때문에* (because) regression used only Python rules and retained one valid candidate while rejecting two changes to direction or modality.

| Source and candidate | Finance adapter active | Base Qwen3 model |
|---|---|---|
| Lower freight costs raised European manufacturing operating margin. The candidate preserved the relationship. | Wrongly rejected after reading a cost decrease as an increase and an observed result as a forecast | Read the decrease and observed result correctly and passed |
| Higher energy prices raised manufacturing costs. The candidate reversed the roles. | Rejected due to an incorrect forecast reading and treated the reversal as supported | Identified the role reversal and rejected it |
| A source gave distinct causes for changes in battery and ESS margins. The candidate assigned the battery cause to ESS. | Rejected due to an incorrect forecast reading and treated the link as supported | Identified the unsupported link in the separate transmission-channel check and rejected it |

Final labels matched in **2/3** cases with the finance adapter, with incorrect grounds for both rejections, and **3/3** with the base model. Overall precision and recall require an independent document sample. [Freight and ESS cases](tests/fixtures/semantic_review_holdout.json) · [Role reversal case](tests/fixtures/semantic_review_cases.json)

### Scope and limitations

Sector returns and investor flows cover the selected sample. Mention counts use collected headlines, and headline-only stories are labelled. Historical reconstruction uses records collected after the session, so it cannot fully recover what news, rankings, prices, and calendars showed at the original cutoff.

The default saves candidates and decisions as files. Opt-in `--store-model-supported` stores the unverified `reported_claim` and populates `claim_nodes` and `claim_edges`. Separately evidenced links share an intermediate node when its label matches within the same document. `claim-graph` returns nodes, edges, evidence, and source URLs. Cross-document entity resolution and automatic backfills of old claims are outside this scope.

## 데이터 흐름 / Data flow

노란색은 LLM 호출입니다. / Yellow marks LLM calls.

```mermaid
flowchart TD
    A["뉴스 RSS · 공개 기사 / News feeds and articles"] --> B["Python · 시각 검사, 중복 제거, 발췌 / Filter, deduplicate, excerpt"]
    B --> C["LLM · 핵심 문장 ID 선택 / Select source sentence IDs"]
    C -->|"영문 기사 / English articles"| D["LLM · 한국어 번역 및 검토 / Translate and review"]
    C -->|"한국어 기사 / Korean articles"| E["Python · 원문과 번역 규칙 검사 / Validate and render"]
    D --> E
    F["시세 · 수급 · DART · 일정 / Market, flows, filings, calendar"] --> G["Python · 수치 계산, 공시 표 추출 / Calculate and extract rows"]
    G --> H["LLM · 한국장 대표주, 비교주, 근거 ID 선택 / Select KR stocks, peers and source IDs"]
    B --> H
    H --> I["Python · 거래일, 종목코드, ID 대조 / Check dates, codes and IDs"]
    E --> J["Markdown 일일 브리핑 / Daily briefing"]
    G --> J
    I --> J
    K["별도 명령 · SQLite 원문 / Separate command, stored document"] --> L["LLM · 인과 주장 JSON 추출 / Extract claim JSON"]
    L --> M["Python · 형식, 원문 근거, 규칙 검사 / Check schema, evidence and rules"]
    M -->|"규칙으로 판단하기 어려운 경우 / Unresolved cases"| N["LLM · 원문의 의미 속성 읽기 / Read source attributes"]
    M --> O["Python · 후보, 제외, 보류 기록 / Archive candidates and decisions"]
    N --> O
    O -->|"옵션 지정 / Explicit opt-in"| P["SQLite · reported_claim"]
    P --> Q["SQLite · 문서별 노드와 간선 / Document-scoped nodes and edges"]
    classDef llm fill:#fef3c7,stroke:#b45309,color:#222;
    class C,D,H,L,N llm;
```

## 실행 / Run

Python 3.11과 `uv`로 환경을 준비합니다. `.env`에 DART·메리츠·한투 조회 키를 넣고, SEC 사용 시 실제 연락처를 넣은 `SEC_USER_AGENT`를 설정합니다. 키·계좌·DB·모델·원시 응답은 로컬에 보관합니다.

Set up Python 3.11 and `uv`. Fill in your DART, Meritz, and KIS read credentials in `.env`. For SEC, configure `SEC_USER_AGENT` with a real contact. Credentials, account details, databases, weights, and raw responses stay local.

```bash
uv sync --extra dev
cp -n .env.example .env
uv run python -m research_automation init-db
uv run python -m research_automation doctor
uv run pytest -q
```

macOS 모델 준비 명령입니다. 다운로드 경로와 SHA256은 `scripts/prepare_krx_model.py`에 고정돼 있습니다. / Model setup on macOS. Download revisions and SHA256 hashes are pinned in `scripts/prepare_krx_model.py`.

```bash
brew install llama.cpp
uv run python -m scripts.prepare_krx_model
git clone --filter=blob:none --no-checkout https://github.com/ggml-org/llama.cpp.git data/model_tools/llama.cpp
git -C data/model_tools/llama.cpp checkout 786da85942d22520a5384a7a8f447422a6b4994e
uv venv --python python3.11 data/model_tools/venv
uv pip install --python data/model_tools/venv/bin/python -r data/model_tools/llama.cpp/requirements/requirements-convert_lora_to_gguf.txt
data/model_tools/venv/bin/python data/model_tools/llama.cpp/convert_lora_to_gguf.py \
  data/models/krx-finance-4b/adapter --base-model-id Qwen/Qwen3-4B-Instruct-2507 \
  --outtype f16 --outfile data/models/krx-finance-4b/adapter.gguf
```

```bash
# 과거 장 브리핑 / Reconstruct a past session
uv run python -m scripts.daily_brief --session-date 2026-11-27 --region both --historical
# Mac 예약 / Install the Mac schedules
uv run python -m scripts.install_brief_schedule --publish-github
# 첫 터미널 / First terminal
uv run python -m scripts.local_krx
# 두 번째 터미널에서 저장된 문서 ID 지정 / In a second terminal, pass a stored document ID
uv run python -m research_automation extract-claims --document-id 1
# 명시적으로 저장한 주장 관계 조회 / View edges saved via --store-model-supported
uv run python -m research_automation claim-graph --document-id 1
```

Mac의 `launchd`가 보고서를 생성합니다. GitHub 업로드를 켜면 보고서 Markdown과 한·영 README 최신호 미리보기를 같은 커밋으로 올립니다. 전원이 꺼져 누락된 실행은 부팅 후 자동 보충하지 않습니다.

Mac `launchd` generates the reports. With GitHub publishing enabled, each upload updates its Markdown and the bilingual README previews in one commit. Runs missed while the machine is powered off are not backfilled at boot.

## 코드와 결과 / Code and results

| 역할 / Role | 파일 / Files |
|---|---|
| 브리핑 진입·예약 / Briefing entry and schedule | `scripts/daily_brief.py`, `scripts/install_brief_schedule.py` |
| 뉴스·번역 / News and translation | `collectors/news.py`, `collectors/articles.py`, `briefing.py` |
| 업종 비교·수급·해설 / Sector prices, flows, and commentary | `collectors/sector_board.py`, `collectors/flows.py`, `sector_commentary.py`, `sector_render.py` |
| 공시와 일정 / Filings and calendar | `collectors/dart.py`, `disclosure_facts.py`, `collectors/calendar.py` |
| 인과 검토와 SQLite / Claim review and SQLite | `cli.py`, `llm/review.py`, `llm/rules.py`, `db.py` |

모듈 경로는 `research_automation/` 기준입니다. 모델·검사 기록은 실행별 `data/` 아래에, 최종 Markdown은 `reports/`에 저장합니다. / Module paths are relative to `research_automation/`. Run-specific inference and validation logs live under `data/`; final Markdown is saved under `reports/`.

[한국장 예시 / Korean example](reports/2026-11-27_kr_brief.md) · [미국장 예시 / US example](reports/2026-11-27_us_brief.md) · [세부 실행 안내 / Operations](docs/news_briefing.md) · [인과 검토 / Claim review](docs/CLAIM_REVIEW.md)

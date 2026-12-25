# 경제 뉴스와 공시 리서치 자동화 / Economic News and Filing Research Automation

[브리핑 미리보기](#최근-브리핑) · [Briefing previews](#recent-briefings) · [주간 리서치 캘린더 / Weekly Calendar](https://ryujiyeon02.github.io/research-automation-MVP/research-calendar/) · [데이터 흐름 / Data flow](#데이터-흐름--data-flow) · [5거래일 경제지도 / 5-Session Map](https://ryujiyeon02.github.io/research-automation-MVP/research-map/)

## 한국어

국내외 뉴스, 시장 지표, 수급, 경제 일정, 공시를 모아 **출처와 정보 마감 시각을 확인할 수 있는 일일 브리핑**을 만드는 프로젝트입니다. 문서에 서술된 인과 주장을 원문 근거와 함께 구조화하는 명령도 별도로 제공합니다.

### 최근 브리핑

<!-- brief-preview:ko:start -->

공개 저장된 미국·한국 최신호입니다. 괄호는 지표 관측일입니다.

**미국** · 2026-12-26 07:00 KST

S&P 500 **+0.71%** (2026-12-24), 나스닥 종합 **+0.63%** (2026-12-24), 필라델피아 반도체 **-0.90%** (2026-12-24), 미국 10년물 **5.04%** (2026-12-24) · 성탄절 휴장

[미국 브리핑 자세히 보기](reports/2026-12-25_us_auto_brief.md)

**한국** · 2026-12-25 16:00 KST

코스피 **+0.44%** (2026-12-24), 코스닥 **-0.45%** (2026-12-24), 원/달러 **-0.01%** (2026-12-24) · 성탄절 휴장

[한국 브리핑 자세히 보기](reports/2026-12-25_kr_auto_brief.md)

<!-- brief-preview:ko:end -->

### 주간 리서치 캘린더

<a href="https://ryujiyeon02.github.io/research-automation-MVP/research-calendar/"><img src="docs/research-calendar/preview.png" width="450" alt="주간 경제지표와 기업 실적 일정 미리보기"></a>

[경제지표와 기업 실적 일정 열기](https://ryujiyeon02.github.io/research-automation-MVP/research-calendar/)

### 최근 5거래일 경제지도

![최근 5거래일 Graphify 전체 그래프 화면](docs/research-map/preview.png)

[조작 가능한 지도 열기](https://ryujiyeon02.github.io/research-automation-MVP/research-map/) · [Graphify 전체 지도](https://ryujiyeon02.github.io/research-automation-MVP/research-map/graphify-out/graph.html)

**경제지도 상세 화면**

![경제지도 상세 화면의 종목별 등락률과 기사·공시 목록](docs/research-map/dashboard-preview.png)

[경제지도 상세 화면](https://ryujiyeon02.github.io/research-automation-MVP/research-map/?view=details)

미국과 한국의 최근 5개 정규장 종가를 시장별로 표시합니다. 반도체·바이오·로봇·화장품·이차전지 탭에는 한국 브리핑과 같은 ETF와 대표주를 넣었습니다. 네오클라우드와 데이터센터 탭도 함께 볼 수 있습니다. 종목을 선택하면 그 종목이 언급된 기사와 공시가 표시됩니다.

기존 Mac 브리핑 실행에서 지도를 함께 갱신합니다. GitHub 게시를 켜면 같은 주소의 두 지도가 업데이트됩니다.

### 모델과 사용 범위

**한국어 금융·경제 질의응답에 맞춰 파인튜닝된 `Qwen3-4B-KRX-Finance` 어댑터를 사용합니다.** 공개 모델 설명에 따르면 금리·채권·거시경제·금융 개념을 다루는 한국어 QA를 대상으로 SFT(지도 미세조정)와 DPO(선호도 최적화)를 적용했습니다. 프로젝트에서는 공개 어댑터를 Qwen3-4B-Instruct-2507 Q4_K_M에 붙여 llama.cpp로 로컬 실행합니다. 어댑터 학습은 공개 모델 제작자가 수행했습니다. [공개 모델 설명](https://huggingface.co/mjun/Qwen3-4B-KRX-Finance)

**뉴스 선별·한국어 요약·원문 대조**에는 어댑터를 끈 Qwen3 기본 모델을 사용합니다. **금융 어댑터**는 07시 미국판에서 당일 지수·국채금리·경제지표를 읽고 해석과 확인할 점을 작성합니다. 16시 한국판에서는 대표주와 비교주, 관련 기사·공시를 고릅니다. 미국판 해설은 Python이 근거와 숫자를 검사하고, 기본 모델이 등락 방향과 근거 없는 해석을 한 번 더 확인합니다. 별도의 인과 주장 추출 명령은 설정된 로컬 모델을 사용합니다. [뉴스 코드](research_automation/briefing.py) · [미국판 해설](research_automation/macro_brief.py) · [한국판 해설](research_automation/sector_commentary.py)

| 항목 | 하는 일 |
|---|---|
| 미국 07:00 · 한국 16:00 KST | 마감 시각까지의 뉴스와 시장 지표 정리. 직전 24시간, 이전 주말판 미발행 시 월요일 미국판 최대 72시간 |
| 미국 시장 해설 | 관측일이 맞는 10년물·3년물 금리차를 계산합니다. 금융 어댑터는 당일 자산 흐름과 마감 전 최근 14일의 주요 GDP·물가 발표를 함께 읽고 조건부 영향과 확인할 지표를 씁니다. |
| 주요국 금리·신용시장 | 미국, 유로존, 영국, 호주, 일본, 한국의 실제 적용금리와 최근 결정·정책 방향, 연준 점도표 중간값·분포, 미국 IG/HY OAS 및 직전 관측 대비 변화. 공식 자료를 공유 캐시해 별도 LLM 호출 없이 갱신 |
| 한국 관심 업종 | 반도체·바이오·로봇·화장품·이차전지 ETF 5개와 지정 대표주 20종목의 전일·5거래일 등락률 |
| 급등·언급 종목과 수급 | 한투 순위·기사 제목에서 최대 8종목 추가. 수집 후보에서 전일 종가 대비 +10% 이상 확인. 개인·외국인·기관 순매수 정리 |
| 업종 흐름 해설 | 모델이 대표주와 비교주를 고르고, 기사에서 시장 움직임을 설명한 표현과 공시에서 대조할 자료를 찾음. Python이 거래일·종목코드·근거 문구를 확인해 한 단락으로 조립 |
| DART·경제 일정 | 접수 시각을 대조하고 중요 공시 최대 5건의 원문 표 행 확보. Investing.com에서 직전 24시간 주요 경제지표의 실제·예상·이전 값 수집. Investing.com과 BEA에서 향후 14일 발표 일정 확인 |
| 인과 주장 | 문서의 원인·결과·방향·전달 경로와 근거 추출. 저장 옵션을 지정하면 SQLite에 문서별 노드와 근거가 연결된 간선 보존 |

### 주요 뉴스 선별 기준

1. **유사 기사 통합 후 Qwen이 중요도를 평가합니다.** Python이 마감 시각과 원문 URL을 확인하고, 비슷한 제목을 묶어 원문 출처·RSS 요약 정보량·게시 시각으로 대표 기사를 고릅니다. 수치나 변화 방향이 다른 기사는 별도로 취급합니다. 종목 추천 홍보·순위 단신은 본문 후보에서 제외하고, 기사 원래 제목은 보존하되 국가 약어·기자명은 모델 입력에서 정리합니다. Qwen이 대표 기사 제목과 짧은 RSS 요약을 최대 40건씩 받아 중요도 0~4점과 경제 분야를 기사 ID와 하나의 JSON 행으로 반환합니다. 출력이 빠진 기사만 재요청합니다. 점수를 합쳐 최대 28건만 다시 비교하고(동점은 최근 게시 기사 우선), 실제 경제지표와 중요도 평가를 통과한 공식 자료는 최대 2건을 본문 확인 후보로 보완합니다. 모델이 중요하다고 평가한 기업 신용등급 조정과 실제 시장 급변의 배경은 기존 본문 요청 한도 안에서 검토하며, 헤드라인 모음은 제외합니다. 원문 요청에 실패한 대표 기사는 다른 매체를 한 번 대체 조회할 수 있습니다. 최대 12건을 조회하고, 공식 발표·공시와 확보된 기사 본문을 다시 비교해 최대 8건을 최종 편집 후보로 전달합니다. [중복 통합](research_automation/news_duplicates.py) · [초기 선별](research_automation/llm/news_priority.py)
2. **메인 기사 판정**은 Qwen 기본 모델이 맡습니다. 이전과 비교해 새로 바뀐 사실, 영향을 받는 기업·업종·시장, 다음에 확인할 수치를 보고 원문 근거와 함께 고릅니다. 업종 파급 근거가 약한 개별 지분 인수와 이미 합의한 통화스왑의 단순 연장은 짧은 소식 후보로 둡니다.
3. **요약과 검토**에서는 규모, 주체, 비교 기준, 계약·집행·개정안 같은 진행 상태를 원문과 대조합니다. 같은 데이터센터 공급망의 냉각·배전 수주는 한 이슈로 묶을 수 있습니다. 요약 근거가 부족하면 원문 링크로 표시합니다.

본문 요청과 편집 후보의 모델 비교 단계마다 기사별 모델 점수·분야, 최종 후보의 사건 묶음, 입력·선택 기사 ID를 각각 `body_priority_rounds.json`, `editorial_priority_rounds.json`에 남깁니다. 모델이 빠뜨린 기사만 한 번 다시 평가하며, 재시도도 실패한 기사에는 기존 Python 순위를 사용하고 실패 이유를 보존합니다. 최종 편집 후보별 **주요·단신·제외 사유**, 근거 문장, Python 검사 후 결과는 로컬 SQLite의 `news_editorial_decisions`에 저장합니다. Qwen이 최종 판정을 빠뜨린 기사만 한 번 다시 묻습니다.

한국판과 미국판은 시장·경제에 실제로 새 정보가 있는지를 같은 기준으로 비교합니다. 방문·행사, 단순 주가 움직임과 통상적인 계약은 영향 범위가 제한적이면 낮은 순위로 평가합니다. 원문이 확인된 정책 변화와 주요 기업 공시는 다시 비교합니다.

실적 기사는 시장 예상과의 차이, 가이던스 변경 또는 관심 업종의 수요·투자 변화를 보여주는 원문 근거가 있을 때 주요 이슈에 올립니다. 처음 고른 근거가 부족하고 같은 기사에 비교 근거가 있으면 모델이 한 번 더 고릅니다. 주요 이슈는 근거가 충분할 때 3~6문장으로 설명하고, 같은 사건의 다른 기사에서 마감 전 본문을 확보했다면 관련 보도로 보강할 수 있습니다.

한국판은 실제 발동한 사이드카·서킷브레이커를 주요 이슈 후보로 다룹니다. 개별 수주·인수·매각은 매출 대비 규모나 업종 수요 등 본문 근거를 보고 판단하며, 주요 이슈와 짧게 볼 소식에 각각 최대 한 건을 싣습니다. 같은 임상 승인이나 시장 조치를 다룬 보도는 한 사건으로 묶습니다.

미국판은 BLS 고용보고서와 SEC 제출 지연 공시도 조회하고, 미국 경제지표와 기업 주요 뉴스를 보도한 언론사 기사에서 본문을 보완합니다. 공시 전 제출 지연 가능성을 다룬 기사는 보도 단계로 표시합니다.

12월 2일 한국판 재현에서는 국민성장펀드 정책성 펀드 결성, AI 데이터센터 냉각·배전 수주, 코스닥 상장 기준 개정안이 주요 이슈에 올랐고, 한일 통화스왑 연장은 짧은 소식에 실렸습니다. [수집 및 재현 방법](docs/news_briefing.md)

### 실제 실행 예시

2026-11-27 한국장 자료를 사후 수집한 시험에서 ETF 5개, 주식 28종목의 가격과 수급을 확보했습니다. 기사 제목 88개에서 종목 언급을 집계했고 DART 공시 115건을 정보창에 포함했습니다. 접수 시각을 확인하지 못한 59건은 참고로 분리했으며, 공시 원문 5건에서 표 행 58개를 보존했습니다.

**로봇 업종 예시.** KODEX 로봇액티브는 전일 대비 **+6.21%**, 대표주 4개는 모두 상승했습니다. 모델은 **레인보우로보틱스 +13.92%**와 비교주 **로보티즈 +8.38%**를 골랐습니다. Python은 레인보우로보틱스의 외국인 **53.49억원**, 기관 **342.78억원** 순매수를 원자료에서 확인해 표시했습니다. 함께 고른 기사는 로봇 수요 확대 기대를 다뤘으며, 상승 원인 판단은 보류했습니다.

저장된 자료를 재사용한 해설 시험에서는 업종 5개를 다뤘습니다. 보고서 단락에는 ETF·종목의 종가 등락률, 수급, 매체의 설명, 확보된 경우 당일 공시 원문 행을 함께 표시합니다. 기사 본문과 공시 원문 행에서 공통 표현을 확인할 수 없으면 사건 연결을 보류합니다.

반도체 항목은 금감원의 반도체 펀더멘털 점검 보도와 SK하이닉스의 특수관계인 증여 공시를 함께 표시했습니다. 이 실행에서 모델이 제안한 공통 표현 5건은 원문 대조를 통과하지 못했습니다. 코드 테스트 161개가 통과했습니다.

### LLM 의미 검토와 1회 수정

인과 주장 추출에서 LLM은 원인, 결과, 변화 방향, 전달 경로, 원문 인용을 JSON으로 작성합니다. **기본 검토**에서는 명시적인 구문을 Python 규칙으로 판정하고, 규칙으로 결론을 내기 어려우면 LLM이 원문의 의미를 읽습니다. **선택형 재검토 `--semantic-feedback`**에서는 금융 어댑터를 끈 Qwen3 기본 모델이 아래 절차로 판단합니다. [기본 검토](research_automation/llm/review.py) · [피드백 하네스](research_automation/llm/feedback.py)

1. LLM이 후보를 보기 전에 근거 문장과 주변 문맥을 읽고, 원문에서 확인한 인과관계를 정리합니다.
2. LLM이 후보를 원문과 대조해 통과·제외·보류를 판단합니다. 근거가 있는 수정점이 있으면 틀린 항목을 지적하고, 수정안을 **한 번** 생성한 뒤 LLM이 다시 검토합니다.
3. Python은 문장 번호와 인용문, 원래 근거와의 연결, 모델 출력의 일관성을 검사합니다. 최초 후보·피드백·수정안·재검토 결과를 기록합니다.

**11월 29일 비교.** 동일 후보 6건을 사용했습니다. 기존 검토는 처음부터 맞았던 2건을 포함해 6건 모두 제외했습니다. 새 하네스로 로컬 모델 응답을 재생한 결과, 맞았던 후보 **1건은 통과, 1건은 보류**됐습니다. 틀린 후보 4건은 원래 형태로 통과하지 않았으며, **1건의 수정안**이 재검토를 통과했습니다.

| 사례 | 최초 판단과 재검토 |
|---|---|
| 운송비 하락 → 유럽 제조 부문 영업이익률 상승 | 원문을 보존한 정상 후보가 통과했습니다. |
| 에너지 가격과 제조 비용의 원인·결과를 뒤집은 후보 | 최초 후보를 제외했습니다. 수정안의 전달 경로도 여전히 뒤집혀 있었고, 모델이 오류를 지적하면서 통과로 응답해 하네스가 수정안을 보류했습니다. |
| 원자재 가격 상승을 ESS 부문 마진 상승에 연결한 후보 | 최초 후보를 제외했습니다. 원문에 있는 **원자재 가격 상승 → 배터리 부문 마진 하락**으로 고친 수정안이 통과했습니다. |
| 조건부 전망을 실제로 표시한 후보 | 모델은 원문을 조건부로 읽었지만 최종 라벨은 통과로 답했습니다. 하네스가 두 답의 충돌을 발견해 보류했습니다. |

금융 어댑터와 기본 모델을 비교한 앞선 3건 시험은 재검토에 사용할 모델을 선정하는 데 사용했습니다. 이번 6건에서 검토 관련 모델 호출은 기존 **5회**, 피드백 경로 기록상 **17회**였습니다. 이 결과에는 합성 사례와 과거 문서 발췌가 포함되어 있습니다. 전체 Precision과 Recall은 독립 문서 표본에서 확인해야 합니다. [사례 모음](tests/fixtures/semantic_review_cases.json) · [추가 사례](tests/fixtures/semantic_review_holdout.json)

### 적용 범위와 한계

수급과 업종 등락률은 선택 표본을 설명합니다. 기사 언급 횟수는 수집한 제목을 기준으로 계산하며, 제목만 확보한 경우 그 사실을 표시합니다. 과거 재현은 현재 조회한 자료를 사용하므로 당시의 기사·순위·시세·일정을 완전히 복원하지 못합니다.

기본 실행은 후보와 판정 기록을 파일에 보존합니다. `--store-model-supported`를 지정하면 `reported_claim`과 함께 `claim_nodes`·`claim_edges`를 저장합니다. 같은 문서에서 각각 근거가 있는 두 관계가 동일한 중간 변수명을 쓰면 노드를 공유합니다. `claim-graph`로 노드·간선·근거·출처를 조회할 수 있습니다. 문서 간 변수 통합과 예전 주장 자동 소급은 지원 범위 밖입니다.

## English

This project creates **daily briefings with traceable sources and information cutoffs** from international and Korean news, market data, investor flows, economic calendars, and filings. A separate command structures causal claims stated in documents and retains source evidence.

### Recent briefings

<!-- brief-preview:en:start -->

Latest published issues by market. Dates in parentheses are observation dates.

**US** · 2026-12-26 07:00 KST

S&P 500 **+0.71%** (2026-12-24), Nasdaq Composite **+0.63%** (2026-12-24), Philadelphia Semiconductor **-0.90%** (2026-12-24), US 10-year yield **5.04%** (2026-12-24) · Christmas market closure

[Read the US briefing (Korean)](reports/2026-12-25_us_auto_brief.md)

**Korea** · 2026-12-25 16:00 KST

KOSPI **+0.44%** (2026-12-24), KOSDAQ **-0.45%** (2026-12-24), USD/KRW **-0.01%** (2026-12-24) · Christmas market closure

[Read the Korea briefing (Korean)](reports/2026-12-25_kr_auto_brief.md)

<!-- brief-preview:en:end -->

### Weekly research calendar

<a href="https://ryujiyeon02.github.io/research-automation-MVP/research-calendar/"><img src="docs/research-calendar/preview.png" width="450" alt="Weekly preview of economic releases and company earnings"></a>

[Open the economic and earnings calendar](https://ryujiyeon02.github.io/research-automation-MVP/research-calendar/)

### Rolling five-session economic map

![Graphify view of the full five-session graph](docs/research-map/preview.png)

[Open the interactive map](https://ryujiyeon02.github.io/research-automation-MVP/research-map/) · [Explore the full Graphify graph](https://ryujiyeon02.github.io/research-automation-MVP/research-map/graphify-out/graph.html)

**Economic dashboard**

![Economic dashboard showing company returns, news, and filings](docs/research-map/dashboard-preview.png)

[Economic dashboard](https://ryujiyeon02.github.io/research-automation-MVP/research-map/?view=details)

The US and Korean windows use the five most recent completed regular sessions in each market. The dashboard has tabs for semiconductors, biotech, robotics, cosmetics, batteries, neoclouds, and data centers. The Korean sector tabs use the same ETFs and representative stocks as the daily briefing. Select a stock to see articles and filings that mention it. The Mac briefing jobs refresh both maps, and GitHub publishing updates them at the same URLs.

### Model and roles

**The project uses `Qwen3-4B-KRX-Finance`, a public adapter fine-tuned for Korean financial and economic question answering.** Its model card describes supervised fine-tuning (SFT) and direct preference optimization (DPO) for Korean QA about interest rates, bonds, macroeconomics, and financial concepts. The project loads the existing adapter onto Qwen3-4B-Instruct-2507 Q4_K_M and runs inference locally with llama.cpp. The adapter publisher performed the fine-tuning. [Model card](https://huggingface.co/mjun/Qwen3-4B-KRX-Finance)

**News selection, Korean summaries, and source review** use base Qwen3 with the adapter disabled. The **finance adapter** reads the day's market data alongside key GDP and inflation releases from the 14 days before the cutoff to write an interpretation and conditional watch points for the 07:00 US edition. It picks stocks, peers, articles, and filings for the 16:00 Korean sector commentary. For the US analysis, Python checks citations and numbers, and base Qwen3 reviews the direction of the observations and screens for unsupported interpretations. The separate causal-claim command uses the configured local model. [News code](research_automation/briefing.py) · [US macro analysis](research_automation/macro_brief.py) · [Korean sectors](research_automation/sector_commentary.py)

| Area | What the project does |
|---|---|
| US 07:00 · Korea 16:00 KST | Summarizes market indicators and news from the last 24 hours, extended to 72 hours for Monday US editions when the previous weekend issue was missing |
| US market context | Shows index returns and dated rate observations, computes same-date 10-year minus 3-year yields in basis points, and selects source-linked Korean explanations. |
| Global monetary policy and credit | Tracks effective policy rates and recent decisions for six central banks, policy guidance, Fed dot medians and distribution, and US investment-grade/high-yield OAS changes. Shared source cache; no additional LLM calls |
| Korean sectors | Compares daily and five-session returns for five ETFs and 20 curated stocks across semiconductors, biotech, robotics, cosmetics, and batteries |
| Movers, mentions, and flows | Adds up to eight candidates from KIS rankings and headline mentions. Flags examined stocks up at least 10% versus the previous close and reports net buying by individuals, foreigners, and institutions |
| Sector commentary | The model selects a stock and peer and identifies an explanation in the news and a filing to compare. Python checks dates, stock codes, and evidence and assembles one paragraph |
| DART and calendars | Checks filing receipt times, retains source-table rows from up to five priority filings, and uses Investing.com for actual, forecast, and previous values of key releases from the past 24 hours. Upcoming 14-day events come from Investing.com and BEA |
| Causal claims | Extracts stated causal links with evidence and decision logs. Opt-in storage writes per-document nodes and evidence-linked edges to SQLite |

### How the brief selects lead news

1. **Python groups near-identical headlines before base Qwen ranks them.** Cutoff and direct URLs are checked first. A representative is chosen using source type, informative RSS text and publication time. Different numeric facts or opposite developments remain separate. Explicit stock-promotion and mover-digest headlines stay in the collected archive; country abbreviations and bylines are normalized for model input. Qwen rates representative headlines and short excerpts in batches of up to 40, returning compact JSON rows with each article ID, score (0–4), and category together. Missing ratings are retried. The workflow merges ratings, breaking equal-score ties by publication time, and compares at most 28 finalists once, with up to two measured macro releases or relevant official reports, one high-scored corporate credit rating action, and up to two reports explaining distinct abnormal market moves reserved within the existing request budget. Headline digests are excluded. A failed body request may try one alternate publisher. The workflow attempts up to 12 article requests, then compares body-backed articles and official disclosures to nominate up to eight editorial candidates. [Deduplication](research_automation/news_duplicates.py) · [Initial ranking](research_automation/llm/news_priority.py)
2. **Base Qwen3 selects lead stories.** It looks for a concrete change, affected companies or markets, and a figure or development worth tracking. It returns supporting source references. Company-specific stake purchases with limited evidence of wider effects and routine renewals of already agreed swap terms can run as short items.
3. **Source review checks the summary.** The workflow checks amounts, actors, comparisons, and whether a development is proposed, signed, or implemented. Related developments, such as separate cooling and electrical distribution orders for data centers, can share one lead item. When evidence is insufficient for a summary, the brief shows a source link.

Each ranking round records model scores and categories, finalist event groups, input and selected article IDs in `body_priority_rounds.json` or `editorial_priority_rounds.json`. Omitted ratings receive one targeted retry. Items still missing a rating use the previous Python ranking, with the error recorded. For each final editorial candidate, the local SQLite table `news_editorial_decisions` stores Qwen’s verdict and reason, the cited sentence, and the outcome after Python checks. A targeted retry covers candidates omitted by the final editor.

Both editions compare the incremental economic and market information in each story. Routine visits, events, isolated price moves and ordinary contracts receive lower priority if their implications are limited. The model compares confirmed policy developments and material disclosures with other candidates.

Earnings can lead when the cited passage supports a surprise versus expectations, a guidance change, or a demand or investment shift in a tracked sector. If the first citation is insufficient and another passage contains relevant comparison evidence, the model gets one targeted retry. Lead stories get three to six sentences when the evidence supports them. A second article about the same event can add context when its text was available by the cutoff.

The Korean edition considers activated sidecars and circuit breakers for lead coverage. Company-specific contracts, acquisitions and sales are assessed using evidence such as scale relative to revenue or sector demand. Each of the lead and short-news sections can carry up to one transaction story. Reports of the same clinical approval or trading intervention are grouped together.

The U.S. edition checks BLS employment releases and SEC late-filing notices, alongside publisher coverage of U.S. economic releases and major corporate developments. It labels reports of a possible filing delay before official confirmation.

The December 2 Korean-session replay led with the formation of the National Growth Fund's policy funds, data center cooling and electrical distribution orders, and a proposed change to KOSDAQ listing rules. The Korea–Japan currency swap renewal ran as a short item. [Collection and replay guide](docs/news_briefing.md)

### Observed example

A reconstruction for the November 27, 2026 Korean session collected prices for five ETFs and 28 stocks, investor flows for those 28 stocks, and mention counts from 88 headlines. It included 115 DART filings, kept 59 with unconfirmed receipt times as references, and retained 58 table rows from five originals.

**Robotics example.** KODEX Robotics Active gained **6.21%** and all four selected stocks rose. The model selected **Rainbow Robotics (+13.92%)** and **ROBOTIS (+8.38%)** for comparison. Python verified Rainbow Robotics' net purchases of **KRW 5.349 billion** by foreign investors and **KRW 34.278 billion** by institutions. The accompanying article discussed expected demand growth. The briefing withheld judgment on what caused the move.

The saved-data test covered five sectors. Each paragraph combines ETF and stock returns, flows, the news outlet's explanation, and a source-table row where available. An event link is held unless its shared wording is anchored in both the article body and the filing row.

The semiconductor note paired coverage of a regulator's review of sector fundamentals with an SK hynix related-party donation filing for comparison. All five proposed shared phrases failed source validation in this run. The code test suite passed 161 tests.

### LLM semantic review and one-pass revision

The extraction model writes the cause, effect, direction, transmission channel, and source quote as JSON. In **standard review**, Python handles explicit constructions and an LLM reads cases the rules leave unresolved. The **optional `--semantic-feedback` review** uses base Qwen3 with the finance adapter disabled for the following review steps. [Standard review](research_automation/llm/review.py) · [Feedback harness](research_automation/llm/feedback.py)

1. The LLM reads the evidence and surrounding context before seeing the candidate and identifies causal links stated in the source.
2. The LLM compares the candidate with the source and decides whether to pass, reject, or hold it. For a grounded correction, it identifies the error, revises the candidate **once**, and reviews the revision.
3. Python checks sentence IDs, quotes, overlap with the original evidence, and consistency in the model output. It records the original, feedback, revision, and new verdict.

**November 29 comparison.** Standard review rejected all six candidates, including the two valid originals. Replaying local model responses through the final harness **passed one valid original and held the other**. All four incorrect originals stayed out of the accepted output in their original form, and **one revision** passed re-review.

| Case | Initial decision and re-review |
|---|---|
| Lower freight costs raised European manufacturing operating margin | The original candidate accurately preserved the source and passed. |
| A candidate reversed the roles of energy prices and manufacturing costs | The original was rejected. The revision still reversed the transmission channel. The LLM flagged the problem while reporting a pass, so the harness held the revision. |
| A candidate linked higher raw material prices to higher ESS margins | The original was rejected. The revision **higher raw material prices → lower battery-division margins** matched the source and passed. |
| A candidate treated an explicit conditional forecast as an observed outcome | The model read the source as conditional and reported a pass. The harness held the candidate because those outputs conflicted. |

The earlier three-case adapter comparison informed the choice of reviewer. In the six-case run, standard review made **5** review calls and the feedback-path replay used **17** recorded model responses. The sample includes synthetic cases and excerpts from earlier documents. Overall precision and recall require an independent document sample. [Review cases](tests/fixtures/semantic_review_cases.json) · [Additional cases](tests/fixtures/semantic_review_holdout.json)

### Scope and limitations

Sector returns and investor flows cover the selected sample. Mention counts use collected headlines, and headline-only stories are labelled. Historical reconstruction uses records collected after the session, so it cannot fully recover what news, rankings, prices, and calendars showed at the original cutoff.

The default saves candidates and decisions as files. Opt-in `--store-model-supported` stores the unverified `reported_claim` and populates `claim_nodes` and `claim_edges`. Separately evidenced links share an intermediate node when its label matches within the same document. `claim-graph` returns nodes, edges, evidence, and source URLs. Cross-document entity resolution and automatic backfills of old claims are outside this scope.

## 데이터 흐름 / Data flow

노란색은 LLM 호출입니다. / Yellow marks LLM calls.

```mermaid
flowchart TD
    A["뉴스 RSS · 공개 기사 / News feeds and articles"] --> B["Python · 시각 검사, 유사 제목 대표 선택 / Check time and group near duplicates"]
    B --> V["Qwen · 대표 제목 경량 점수 평가 / Score representative headlines"]
    V --> W["Python · 최대 12건 본문 요청 / Fetch up to 12 articles"]
    W --> X["Qwen · 본문 및 공식 자료 중요도 비교 / Rank source-backed candidates"]
    X --> C["LLM · 주요 이슈 및 근거 문장 ID 선택 / Select lead stories and source IDs"]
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
    L -->|"기본 검토 / Standard"| M["Python · 형식, 원문 근거, 규칙 검사 / Check schema, evidence and rules"]
    M -->|"규칙으로 판단하기 어려운 경우 / Unresolved cases"| N["LLM · 원문의 의미 속성 읽기 / Read source attributes"]
    M --> O["Python · 후보, 제외, 보류 기록 / Archive candidates and decisions"]
    N --> O
    L -->|"선택형 재검토 / Semantic feedback"| R["기본 Qwen3 · 후보 없이 원문 읽기 / Read source before seeing the claim"]
    R --> S["기본 Qwen3 · 후보 판단과 피드백 / Review and provide feedback"]
    S -->|"근거 있는 수정 / Grounded correction"| T["기본 Qwen3 · 한 번 수정 / Revise once"]
    T --> U["기본 Qwen3 · 재검토 / Re-review"]
    S --> O
    U --> O
    O -->|"옵션 지정 / Explicit opt-in"| P["SQLite · reported_claim"]
    P --> Q["SQLite · 문서별 노드와 간선 / Document-scoped nodes and edges"]
    classDef llm fill:#fef3c7,stroke:#b45309,color:#222;
    class C,D,H,L,N,R,S,T,U,V,X llm;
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
uv tool install graphifyy
uv run python -m scripts.install_brief_schedule --publish-github
# 첫 터미널 / First terminal
uv run python -m scripts.local_krx
# 두 번째 터미널에서 저장된 문서 ID 지정 / In a second terminal, pass a stored document ID
uv run python -m research_automation extract-claims --document-id 1
# LLM 재검토 / Run LLM feedback review
uv run python -m research_automation extract-claims --document-id 1 --semantic-feedback
# 명시적으로 저장한 주장 관계 조회 / View edges saved via --store-model-supported
uv run python -m research_automation claim-graph --document-id 1
```

Mac의 `launchd`가 보고서를 생성합니다. GitHub 업로드를 켜면 보고서 Markdown과 한·영 README 최신호 미리보기를 같은 커밋으로 올립니다. 발행 변경만 들어 있고 작업 폴더의 `main`을 충돌 없이 갱신할 수 있으면 새 보고서를 `reports/`에서 바로 볼 수 있습니다. GitHub 연결이 실패하거나 작업 폴더를 갱신할 수 없으면 `reports/local/`에 복사합니다. 전원이 꺼져 누락된 실행은 부팅 후 자동 보충하지 않습니다.

Mac `launchd` generates the reports. With GitHub publishing enabled, each upload updates its Markdown and the bilingual README previews in one commit. The working checkout fast-forwards publication-only updates on `main` so reports appear in `reports/`. If publishing or the local fast-forward is unavailable, the report is copied to `reports/local/`. Runs missed while the machine is powered off are not backfilled at boot.

## 코드와 결과 / Code and results

| 역할 / Role | 파일 / Files |
|---|---|
| 브리핑 진입·예약 / Briefing entry and schedule | `scripts/daily_brief.py`, `scripts/install_brief_schedule.py` |
| 뉴스·번역 / News and translation | `collectors/news.py`, `collectors/articles.py`, `briefing.py` |
| 업종 비교·수급·해설 / Sector prices, flows, and commentary | `collectors/sector_board.py`, `collectors/flows.py`, `sector_commentary.py`, `sector_render.py` |
| 공시와 일정 / Filings and calendar | `collectors/dart.py`, `disclosure_facts.py`, `collectors/calendar.py` |
| 인과 검토와 SQLite / Claim review and SQLite | `cli.py`, `llm/review.py`, `llm/rules.py`, [`llm/feedback.py`](research_automation/llm/feedback.py), `db.py` |

모듈 경로는 `research_automation/` 기준입니다. 모델·검사 기록은 실행별 `data/` 아래에, 최종 Markdown은 `reports/`에 저장합니다. / Module paths are relative to `research_automation/`. Run-specific inference and validation logs live under `data/`; final Markdown is saved under `reports/`.

[한국장 예시 / Korean example](reports/2026-11-27_kr_brief.md) · [미국장 예시 / US example](reports/2026-11-27_us_brief.md) · [세부 실행 안내 / Operations](docs/news_briefing.md) · [인과 검토 / Claim review](docs/CLAIM_REVIEW.md)

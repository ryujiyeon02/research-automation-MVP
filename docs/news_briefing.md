# 브리핑 실행 / Briefing operations

## 정보 마감 / Information cutoff

- 한국 거래일 D: D 16:00 KST 기준 직전 24시간. / Korea session D: the 24 hours ending D 16:00 KST.
- 미국 거래일 D: D+1 07:00 KST 기준 직전 24시간. 월요일 발행분은 이전 주말판의 발행 기록이 없을 때 주말을 포함해 72시간. / US session D: the 24 hours ending D+1 07:00 KST, extended to 72 hours for Monday issues when the previous weekend edition was missing.
- 시각 없는 기사·마감 이후 게시는 제외합니다. 게시·수정·수집 시각을 구분합니다. / Undated and post-cutoff news is excluded; publication, modification and collection timestamps are distinct.
- 과거 거래일은 `--historical`로 사후 수집임을 표시합니다. / Use `--historical` to label present-day collection for a past session.

```bash
uv run python -m scripts.daily_brief --session-date 2026-11-27 --region both --historical
uv run python -m scripts.daily_brief --session-date 2026-11-27 --region kr --historical --collect-only
```

직접 뉴스는 언론사 RSS, 연합뉴스 경제 기사 목록, 한국경제 뉴스 사이트맵에서 수집합니다. Google News 제목이 직접 자료와 일치하면 언론사 원문을 우선 사용합니다. 한국 수출입 동향은 산업통상부 첨부 자료와 관세청의 월중 잠정 수출입 RSS 보도시점을 검사합니다. 데이터센터 전력 관련 Vistra IR 공개 RSS도 확인합니다. 미국은 BEA, 연준, 일부 기업 IR을 별도로 확인합니다. SEC EDGAR는 지정 6개 기업의 공시 접수 시각을 조회합니다. 국내 DART는 이미 수집한 관련 공시의 원문 표 행을 사용합니다.

일반 실행과 예약 브리핑에서 기본 Qwen3는 본문을 요청하기 전에 직접 원문 URL이 있는 마감 전 기사를 Python이 유사 제목으로 먼저 묶습니다. 수치나 변화 방향이 다른 기사는 별도로 취급하고, 출처 유형·RSS 요약의 정보량·게시 시각을 기준으로 대표 기사를 선택합니다. Qwen은 대표 제목과 짧은 요약을 최대 40건씩 기사 ID·점수·분야를 하나의 JSON 행으로 반환합니다. 주제어로 분류되지 않은 기사도 비교에 포함합니다. 각 기사에 0~4점의 중요도와 경제 분야를 부여합니다. 최종 후보의 같은 사건을 모델이 따로 묶습니다. 각 묶음의 모델 점수를 합쳐(동점은 최근 게시 기사 우선) 최대 28건만 한 번 더 모델로 비교해 최대 24건의 요청 순서를 정하고, Python이 최대 12건의 본문을 조회합니다. 같은 사건의 다른 보고는 후순위로 배치하며, 원문 시각을 검증합니다. 공식 발표·공시와 확보된 본문을 다시 모델이 비교한 뒤 최대 8건을 최종 편집 단계에 전달합니다.

상단 ‘한눈에 보기’에 지수 종가와 주요 지표 수치를 모읍니다. Yahoo에서 한국 지수 당일 종가가 없으면 Naver Finance 일봉을 조회하고, 마감 시각 이전의 더 최신 종가만 사용합니다. 지수 급변일에는 수급과 업종 흐름을 설명하는 당일 보도를 주요 이슈로 검토합니다. 금융 어댑터를 끈 Qwen 기본 모델이 본문 근거가 있는 후보 최대 8건에서 새로 바뀐 사실, 영향 범위와 다음 확인 항목을 기준으로 주요 이슈와 짧은 소식을 고릅니다. 선택 결과와 근거는 `editorial_selection.json`에 보존합니다. 요약 문장은 Python의 수치·한정 표현 검사와 별도 모델 호출의 원문 대조를 거칩니다. 근거가 부족하면 인용 한도 안의 원문을 활용하거나 원문 링크를 표시합니다.

두 기사 요약이 출력 한도에 걸리면 기사별로 최대 세 문장씩 한 번 다시 요청합니다. `summaries.json`에 출력 중단과 재시도 결과를 남깁니다.

본문 후보 및 최종 편집 후보의 순위는 `news/body_selection.json`, `news/selection.json`에 기록합니다. 각 모델 호출의 기사별 중요도·분야, 최종 후보의 사건 묶음과 후보·선택 ID는 `news/body_priority_rounds.json`, `news/editorial_priority_rounds.json`에 보존하고, 모델 판정이 빠진 기사만 한 번 재시도한 뒤, 여전히 평가가 없는 기사에는 기존 Python 방식으로 순위를 정합니다. 입력 문맥 여유를 확보하기 위해 RSS 요약을 줄이고 출력 한도에 걸린 묶음은 반으로 나눠 재요청합니다. `--collect-only`는 모델 없이 수집 진단을 할 수 있도록 기존 후보 필터를 사용합니다. 원문 URL을 확보하지 못한 Google News 제목과 명시적인 종목 추천 홍보·순위 단신은 수집 기록에 남깁니다. 모델 입력에서 국가 약어 및 기자명은 정리하되 원문은 보존합니다. 실제 경제지표 또는 모델 중요도 2점 이상 공식 자료를 최대 2건 본문 확인 대상으로 보완합니다. 모델 중요도 4점의 기업 신용등급 조정 1건과 중요도 3점 이상의 서로 다른 시장 급변 배경 최대 2건을 기존 본문 요청 한도에서 보완합니다. 헤드라인 모음은 제외하고, 당일 발표한 소비자신뢰·고용·성장률 및 국제유가 기사는 매크로 이슈로 분류합니다. 미국 시장 해석에는 근거 검사에 통과한 당일 매크로 기사 내용을 최대 2건 포함합니다. 정기 실적발표 예고 등 점수가 낮은 일반 보도자료에는 별도 우선권을 주지 않습니다. 모델 점수는 원래대로 보존하고 검토 대상을 추가한 이유를 기록합니다.

Direct sources include publisher RSS, Yonhap’s economy archive, Hankyung’s news sitemap, official releases and selected issuer feeds. Normal and scheduled runs group high-confidence near-duplicate headlines with direct publisher URLs and choose representatives using source type, informative RSS text and publication time. Different numeric facts and opposite developments remain separate. Base Qwen3 rates the representatives in batches of up to 40 using one JSON row for each ID, score and category, regardless of keyword coverage. Qwen rates each article from 0 to 4 and assigns an economic category. It separately groups same-event coverage among finalists. The workflow merges the model scores, breaking ties by publication time, then asks Qwen to compare at most 28 finalists once and rank up to 24 retrieval candidates. Python attempts up to 12 body requests and checks source timestamps. Base Qwen compares available bodies and official material before advancing up to eight editorial candidates.

The report opens with a compact market and release snapshot. Base Qwen, with the finance adapter disabled, selects lead and short items from up to eight candidates with source text. It considers what changed, whom it affects, and what readers can track next. Decisions and evidence go to `editorial_selection.json`. Paraphrases pass numeric and qualifier checks and a second local model call for source review. Bounded Korean quotations can supplement the summary, and items with insufficient support appear as source links.

If a two-article summary hits the output limit, the workflow retries each article once with a three-sentence cap. The truncation and retry outcomes remain in `summaries.json`.

The run records final shortlist ranks in `news/body_selection.json` and `news/selection.json`, with scores, categories, finalist event groups, input and selected article IDs for each model round in `news/body_priority_rounds.json` and `news/editorial_priority_rounds.json`. For better context headroom, the ranking uses short RSS excerpts and splits a batch if generation reaches its output limit. The previous Python ranking is used for ratings missing after one targeted retry and for the model-free `--collect-only` diagnostic. Google News titles without direct publisher URLs and explicitly promotional stock or mover-digest headlines remain in the collection record. Headline country abbreviations and bylines are normalized for model input. Up to two primary releases or numeric macro reports are reserved for source review while their original model scores remain in the audit. A representative and its alternate share a retrieval group, so an alternate is requested only if the first body is unavailable.

미국판은 ADP 공식 발표와 세일즈포스·스노우플레이크 IR 피드를 별도로 조회합니다. `config/brief_watchlist.json`에 등록한 청문회는 현지 시작 시각을 KST로 변환해 표시합니다. 시작 전 기사나 결과 원문이 확보되지 않은 일정은 실제 결과로 요약하지 않습니다.

The US edition also checks ADP and the Salesforce and Snowflake investor-relations feeds. Tracked hearings use the official start time, shown in KST. Preview coverage stays separate from results supported by an article published after the event begins.

## 추가 항목 / Additional sections

`brief_context.py`가 업종 ETF·대표 종목·현재 상승률 후보·기사 언급·수급·DART·일정을 연결합니다. 수치와 공시 표 행은 LLM 없이 처리합니다. 공시 원문 최대 5건에서 최대 20개 행을 보존하고 긴 행은 숫자를 자르지 않고 기록으로만 남깁니다.

`brief_context.py` joins sector ETFs, representatives, current rise candidates, headline mentions, flows, DART and calendars. Numeric data and filing-table rows need no LLM. Up to five originals yield at most 20 retained rows each; overlong rows stay in the archive rather than being cut mid-value.

발표 시각이 지난 직전 24시간의 주요 지표는 Investing.com에서 실제·예상·이전 값을 가져와 ‘발표된 경제지표’에 표시합니다. 값은 조회 시점 기준이며 사후 수정값이 포함될 수 있습니다. 향후 14일 일정은 별도 표에 표시합니다.

The “발표된 경제지표” table shows the actual, forecast, and previous values available from Investing.com for key releases in the 24 hours ending at the cutoff. Values are snapshots at collection and may include revisions. The 14-day schedule stays in a separate table.

미국 고정만기 국채금리는 미 재무부 연도별 XML과 최신 공개 JSON을 사용합니다. 유효일과 공개 시각이 마감에 맞는 관측값을 고르고, 직전 관측값이 확인될 때 bp 변화를 계산합니다. 재무부 값을 확보하지 못하면 FRED를 사용합니다. 한국판 뉴스 종목 집계에서는 증권사가 다른 기업에 대한 의견 출처로만 등장한 경우 해당 증권사를 제외합니다.

US constant-maturity yields use the Treasury's annual XML archive and current publication JSON, with FRED as a fallback. The cutoff is checked against the observation and publication times. Korean stock mentions exclude clearly attributed broker commentary on another company.

[주간 리서치 캘린더 / Weekly Research Calendar](https://ryujiyeon02.github.io/research-automation-MVP/research-calendar/)는 일요일 시작 주간 시간표입니다. Nasdaq 추정 실적 일정은 미국 현지 날짜별 시가총액 상위 3개를 표시합니다. 한국은 OpenDART 결산실적공시 예고의 발표 예정일과 이미 공개된 영업실적 공시의 접수일을 표시합니다. 한국 브리핑의 발표된 실적 목록은 접수 시각이 정보창 안에 있는 원문 공시를 연결합니다. 07시·16시 예약 실행은 최신 일정과 발표값, README 미리보기를 갱신합니다.

Korean calendar entries distinguish issuer-announced dates from filing dates of released operating results. The Korean briefing links source filings with verified receipt times inside its cutoff window. Stock names mentioned at least once in collected headlines or available article bodies appear in bold in the news excerpts and stock tables.

캘린더의 ‘데일리’ 행은 MIFFY PDF와 미국·한국 브리핑을 한국시간 발행 기준일에 표시합니다. 예약 발행 작업이 두 저장소의 공개 자료를 확인해 링크를 갱신합니다. / The daily row links to MIFFY PDFs and US and Korea briefings by KST issue date. The scheduled publisher refreshes the links from the two public repositories.

국내 업종 해설은 `sector_commentary.py`에서 로컬 모델을 한 번 호출해 대표주, 비교주, 기사 설명의 인용문과 대조할 공시를 고릅니다. Python이 거래일·종목코드·시각·인용문을 대조하고, 원래 수치와 공시 원문 행을 붙여 단락을 조립합니다. 공통 사건 표현은 기사 본문과 공시 원문 행에 모두 있을 때만 후보로 표시합니다. 모델이 실패하거나 종목 선택이 유효하지 않으면 규칙으로 가격을 비교합니다. 선택과 제외 사유는 `sector_commentary.json`에 보존합니다.

Korean sector commentary uses one local call to select stocks, a news quotation, and a filing. Python checks dates, stock codes, timestamps, and quotations and assembles the paragraph with original values and filing rows. A shared event phrase requires matching wording in the article body and filing row. Rules provide a price comparison if inference or stock selection fails. Decisions and rejections are retained in `sector_commentary.json`.

## 주요국 통화정책과 신용시장 / Global monetary policy and credit

미국·유로존·영국·호주·일본·한국 공식 중앙은행 자료에서 최근 결정, 실제 적용일과 금리, 공개된 정책 방향을 수집합니다. 연준 SEP의 점 분포로 정확한 중간값을 계산하고 직전 SEP의 공표 중간값과 비교합니다. BOE 시장참가자 설문과 RBA 의사록의 시장 기대는 해당 시점이 마감 이전일 때 명시합니다. FRED의 ICE BofA 투자등급·하이일드 OAS는 관측일과 직전 관측 대비 bp를 표시합니다. 현재 공식 결정 조회 실패 시 마지막 확인본 또는 날짜가 명시된 BIS 자료를 사용하고 상태를 기록합니다. 별도 LLM 호출은 없습니다. `data/monetary_cache/`에서 짧은 조회 캐시와 동일 내용의 압축 원문을 공유하고 각 실행의 `market/monetary/monetary_policy.json`에 출처·점 분포·갱신 기록을 보존합니다.

The two daily editions include effective rates and recent decisions for six central banks, dated official policy guidance and available market expectations, the Fed's SEP dot distribution and median, and US investment-grade/high-yield option-adjusted credit spreads from FRED. Future effective dates and unavailable updates are marked explicitly. Source snapshots are compressed and shared across runs. No extra inference calls are required.

미국판은 동일한 PCE·GDP 발표와 미중 무역합의의 여러 보도를 사건별로 묶어 중복 후보를 줄입니다. 본문 확인 한도 안에서 통상 합의의 대체 원문을 검토합니다. 시장 해석에는 당일 BEA 발표의 확인 가능한 문장을 사용합니다. Yahoo의 직전 일봉 값이 비어 있으면 앞선 실행에 저장된 동일 날짜·동일 시계열의 종가로 등락률을 계산하고 사용한 정보 마감 시각을 보존합니다.

The US edition groups coverage of the same PCE/GDP release or US–China trade decision and can try a separate publisher within the existing body-fetch budget. It also passes the verified BEA release text to the market analysis. When Yahoo returns an empty comparison bar, a saved close for the same provider, symbol and date can restore the change, with the source snapshot cutoff recorded.

당일 지수 종가와 거래소 정규장 종료 시각이 확인되면 장 마감 보도 한 건을 기존 본문 조회 한도 안에서 우선 검토합니다. 중요도 4점을 받은 대규모 펀드 출자도 본문 확인 대상으로 보완합니다. 한국은행 통계 RSS의 소비자동향조사 결과는 발표 시각과 본문을 확인해 매크로 후보에 전달합니다.

공식 일정으로 확인한 성탄절에는 휴장 브리핑을 발행합니다. 지수는 마지막 거래일 관측일을 표시하고 국내 당일 업종·수급 조회는 생략합니다. 직전 국내장 마감 보도는 주요 이슈 후보에서 제외합니다.

## 저장과 재생 / Storage and replay

`data/daily_briefs/<session>/<run>/<region>/`에 RSS XML, 기사 HTML, 시장·추가 항목 JSON, 선택 결과와 모델 감사 기록을 보존합니다. `reports/`에는 발행 Markdown을 씁니다. 같은 이름이 있으면 시각을 붙여 덮어쓰지 않습니다.

RSS XML, article HTML, market/context JSON, selections and model audits are stored under `data/daily_briefs/<session>/<run>/<region>/`. Published Markdown goes to `reports/`; timestamp suffixes prevent overwrites.

`--from-run <run-directory> --reuse-articles`는 저장된 응답과 본문을 사용합니다. 이 옵션만으로 모델 응답까지 재생하는 것은 아니며 모델 호출은 계속될 수 있습니다. `--refresh-context`는 추가 항목을 새로 수집하고, `--refresh-rates`는 금리를 재조회합니다.

`--from-run <run-directory> --reuse-articles` reuses saved collection/body responses, but does not itself replay model outputs: inference may still run. `--refresh-context` collects new additional data; `--refresh-rates` re-fetches rates.

## 발행 검토와 정정 / Publication review and corrections

1. 최신호 링크와 공개 본문을 열고, 지수 관측일과 뉴스가 설명하는 거래일이 같은지 확인합니다. 미국판은 뉴욕 현지 거래일을 기준으로 장 마감 기사를 확인합니다.
2. 이상이 있으면 RSS와 원문, `news/body_selection.json`, `news/selection.json`, `editorial_selection.json`, 발행본을 순서대로 대조합니다. 정보 마감 시각까지 확인된 내용으로 정정하고, 코드가 원인이면 관련 단계도 고칩니다.
3. 저장된 자료를 다시 처리해 같은 문제가 발생하지 않는지 확인합니다. 정정본과 관련 코드 수정은 GitHub에 반영하고, README의 최신호 링크와 공개 본문을 다시 확인합니다.

미국판의 본문 요청과 주요 이슈 후보 선정에서는 이전 뉴욕 거래일의 장 마감 기사를 `prior_session_market_wrap`으로 기록하고 제외합니다. 이 검사는 장 마감 기사에 적용하므로 수집 기간에 들어온 별도 기업 뉴스는 일반 기준으로 평가합니다.

1. Open the latest issue and compare the observation date of its indexes with the trading session covered by its market news. Use the New York trading date for the US edition.
2. When something is off, trace it through the RSS and source article, body and editorial selection logs, and published issue. Correct the report with material available by the cutoff and fix the responsible code when applicable.
3. Reprocess the saved inputs to verify the correction, publish the corrected issue and related code changes to GitHub, and verify the README links and public report.

Both US shortlists record prior New York session market wraps as `prior_session_market_wrap` and exclude them. Separate company news within the collection window remains eligible under the usual criteria.

## Mac 예약 / Mac scheduling

```bash
uv run python -m scripts.install_brief_schedule
# 같은 예약에 GitHub 발행 추가 / Enable GitHub publishing on the same schedules
uv run python -m scripts.install_brief_schedule --publish-github
```

- 사용자 launchd: 미국 07:00·한국 16:00 KST. 시스템 시간대 KST를 확인합니다. / User launchd jobs at US 07:00 and Korea 16:00 KST; installation checks the system timezone.
- 실행 코드·모델·보고서: `~/Library/Application Support/research-automation/`. / Runtime code, model links and reports live outside iCloud under that support directory.
- 기존 07시·16시 작업은 실패한 경우에만 launchd가 최소 15분 간격으로 재시도합니다. 다음 날 같은 예약 시각 전 재시도는 직전 미발행 마감을 대상으로 합니다. 정상 게시 완료 기록이 있으면 다시 수집하거나 모델을 호출하지 않습니다. 완전한 네트워크 연결 실패는 모델 실행 전에 중단합니다. / Failed jobs retry with a 15-minute launchd throttle, including the previous due cutoff until the next scheduled time; delivered runs exit without collecting or loading the model.
- 설정: `~/Library/LaunchAgents/com.ryujiyeon.research-brief.{us,kr}.plist`. / Per-user LaunchAgent specifications.
- DART·메리츠·한투 키와 SEC 요청용 연락처 설정만 저장소 밖 `briefing-secrets.env`에 권한 0600으로 복사합니다. / The allowlisted DART, Meritz and KIS keys and SEC contact setting are copied into a private 0600 file.
- 단일 실행 잠금과 일자·지역별 완료 기록으로 동시·중복 실행을 막습니다. / Locks and date/region completion markers prevent concurrent/duplicate work.
- Mac이 꺼지면 실행할 수 없고 부팅 시 누락분 자동 보충은 없습니다. 잠자기 후 늦은 수집은 표시합니다. / Powered-off runs cannot execute and are not automatically backfilled at boot; wake-delayed collection is labelled.
- 코드 변경 후 설치기를 다시 실행해야 예약 실행본에 반영됩니다. / Re-run the installer after changing code to deploy the worker.

GitHub 발행을 켜면 예약 작업이 완성된 보고서 Markdown만 저장소에 추가하고, 각 시장의 최신호 링크와 주요 지표를 한국어·영어 README에 같은 커밋으로 반영합니다. 별도 임시 체크아웃과 Mac의 기존 Git 인증을 사용합니다. 업로드에 실패한 파일은 다음 예약 실행에서 다시 시도합니다. GitHub 게시가 완료된 보고서는 작업 폴더의 `reports/`에 직접 복사하며, 기존 로컬 파일은 덮어쓰지 않습니다. 수동으로 보고서를 추가할 때는 `python -m scripts.publish_briefs`로 README를 갱신할 수 있습니다.

With GitHub publishing enabled, the scheduler adds completed report Markdown and refreshes the latest issue for each market in both README languages in the same commit. It uses a temporary checkout and the Mac's existing Git credentials. A future scheduled run retries failed uploads. Published reports are copied directly into the workspace `reports/` if Git synchronization fails, preserving existing local files. For manually added reports, run `python -m scripts.publish_briefs` before committing them.

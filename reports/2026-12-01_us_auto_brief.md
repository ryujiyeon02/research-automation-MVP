# 2026-12-01 미국 장 마감 — 자동 브리핑

- 정보 마감: **2026-12-02 07:00 KST**
- 실제 수집·생성: 2026-12-02 09:58 KST
- 실행 성격: 이번 실행의 RSS·본문 스냅샷을 게시·수정 시각으로 필터링한 자동 브리핑입니다.
- 한국어는 원문 문장을 선택해 그대로 표시합니다. 영어 번역은 숫자·부호·비교기간 검사와 로컬 모델 재검토를 거칩니다. 보도의 사실성이나 인과관계를 입증한 것은 아닙니다.

> **2026-12-02 S&P 500 보완** 최초 수집에서 연결 오류로 빠진 12월 1일 미국 정규장 종가를 Yahoo Finance에서 재조회해 반영했습니다.

> **2026-12-02 추가 보강** 07시 마감 전 미국 10년물 시장 시세와 WTI 일봉을 재조회하고 실적 발표와 시장 반응을 대조했습니다.

## 미국 시장 한눈에 보기

- **세션 등락률 (2026-12-01)** S&P 500 +0.81%, 나스닥 종합 +1.31%, 다우존스 +0.22%, 필라델피아 반도체 +4.71%
- **미국 10년물 시장 시세** 5.054% (2026-12-01, 직전 관측 대비 +13.1bp). [Yahoo Finance](https://finance.yahoo.com/quote/%5ETNX/history/)
- **WTI 근월 연속선물** 86.41 USD/bbl (2026-12-01, 직전 관측 대비 +4.87%). [Yahoo Finance](https://finance.yahoo.com/quote/CL%3DF/history/)
- **연방기금 목표금리 상단** 4.00% (2026-12-01, 2026-11-30 대비 +0bp). [FRED](https://fred.stlouisfed.org/series/DFEDTARU)
- **미국 2년물** 4.84% (2026-12-01, 2026-11-30 대비 +10bp). [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv)
- **미국 3년물** 4.85% (2026-12-01, 2026-11-30 대비 +11bp). [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv)
- **미국 10년물** 5.06% (2026-12-01, 2026-11-30 대비 +13bp). [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv)
- **미국 30년물** 5.41% (2026-12-01, 2026-11-30 대비 +10bp). [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv)
- **10년물 − 3년물** +21bp (2026-12-01 동일 관측일).

### 지표 해설

금융 어댑터가 시장 지표와 함께 읽을 설명을 골랐습니다.

- **기준금리와 장기금리** 연준은 연방기금금리의 목표 범위를 정합니다. 장기금리에는 향후 통화정책과 경제에 대한 시장 기대가 반영되므로 두 금리는 같은 방향이나 폭으로 움직일 필요가 없습니다. [출처](https://www.federalreserve.gov/monetarypolicy/monetary-policy-what-are-its-goals-how-does-it-work.htm)
- **3년물과 10년물의 차이** 두 금리의 차이는 같은 날 만기별로 시장에서 형성된 금리 수준을 비교한 값입니다. 어느 쪽 금리가 움직였는지는 각각의 직전 관측치와 대조해야 알 수 있습니다. [출처](https://fred.stlouisfed.org/graph/?id=DGS10,DGS3)

> **12월 2일 국채금리 정정** 미 재무부 공개 자료로 2년·3년·10년·30년물의 12월 1일 관측값을 반영했습니다. 해당 자료는 12월 2일 05:46 KST에 공개됐습니다.

## 시장 데이터

수치는 Python으로 정리했습니다. 보조 제공자의 현재 역사 데이터이며 수정 전 자료·당시 이용 가능 시각을 보증하지 않습니다.

| 지표 | 관측일 | 값 | 직전 관측 대비 | 출처 |
|---|---|---:|---:|---|
| S&P 500 | 2026-12-01 | 7,404.20 points | +0.81% | [Yahoo Finance](https://finance.yahoo.com/quote/%5EGSPC/history/) |
| 나스닥 종합 | 2026-12-01 | 24,800.05 points | +1.31% | [Yahoo Finance](https://finance.yahoo.com/quote/%5EIXIC/history/) |
| 다우존스 | 2026-12-01 | 50,935.33 points | +0.22% | [Yahoo Finance](https://finance.yahoo.com/quote/%5EDJI/history/) |
| 필라델피아 반도체 | 2026-12-01 | 9,883.19 points | +4.71% | [Yahoo Finance](https://finance.yahoo.com/quote/%5ESOX/history/) |
| 달러인덱스 | 2026-11-30 | 104.39 points | +0.37% | [Yahoo Finance](https://finance.yahoo.com/quote/DX-Y.NYB/history/) |
| 원/달러 | 2026-11-30 | 1,331.47 KRW/USD | -0.90% | [Yahoo Finance](https://finance.yahoo.com/quote/KRW%3DX/history/) |
| 미국 10년물 시장 시세 | 2026-12-01 | 5.054 % | +13.1bp (2026-11-30) | [Yahoo Finance](https://finance.yahoo.com/quote/%5ETNX/history/) |
| WTI 근월 연속선물 | 2026-12-01 | 86.41 USD/bbl | +4.87% | [Yahoo Finance](https://finance.yahoo.com/quote/CL%3DF/history/) |
| 미국 10년물 | 2026-12-01 | 5.06 % | +13bp (2026-11-30) | [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv) |
| 미국 3년물 | 2026-12-01 | 4.85 % | +11bp (2026-11-30) | [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv) |
| 미국 2년물 | 2026-12-01 | 4.84 % | +10bp (2026-11-30) | [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv) |
| 미국 30년물 | 2026-12-01 | 5.41 % | +10bp (2026-11-30) | [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv) |
| 연방기금 목표금리 상단 | 2026-12-01 | 4.00 % | +0bp (2026-11-30) | [FRED](https://fred.stlouisfed.org/series/DFEDTARU) |

원/달러·달러인덱스는 마감시각 이후 값의 유입을 피하려고 완료된 UTC 일봉만 사용합니다. 관측일이 오래될 수 있습니다.
미 재무부·FRED 금리는 관측일과 원본 갱신 시각을 별도로 확인합니다. [참고만]은 페이지 갱신이 마감 이후라 당시 이용 가능성을 확인할 수 없는 값입니다.

시장 시세(^TNX)와 재무부·FRED 고정만기 금리는 관측 기준이 다릅니다. WTI는 공급자가 제공하는 근월 연속선물 일봉입니다.

- 미국 10년물 재무부 공개: 2026-12-02 05:46 KST
- 미국 3년물 재무부 공개: 2026-12-02 05:46 KST
- 미국 2년물 재무부 공개: 2026-12-02 05:46 KST
- 미국 30년물 재무부 공개: 2026-12-02 05:46 KST
- 연방기금 목표금리 상단 공식 페이지 갱신: 2026-12-01 22:01 KST


## 발표된 경제지표

직전 24시간의 주요 한국·미국 지표입니다. 시각은 캘린더 기준이며, 실제·예상·이전 값은 조회 당시 표시된 값입니다. 사후 수정값이 포함될 수 있습니다.

| 일정 시각(KST) | 국가 | 지표 | 실제 | 예상 | 이전 | 출처 |
|---|---|---|---:|---:|---:|---|
| 12-01 09:00 | 한국 | 한국 무역수지 (11월) | 48.61B | 48.03B | 42.65B | [Investing.com](https://kr.investing.com/economic-calendar/south-korean-trade-balance-470) |
| 12-01 23:45 | 미국 | 제조업 구매관리자지수 (11월) | 53.8 | 54.5 | 54.9 | [Investing.com](https://kr.investing.com/economic-calendar/manufacturing-pmi-829) |
| 12-02 00:00 | 미국 | ISM 제조업구매자지수 (11월) | 55.4 | 55.0 | 55.5 | [Investing.com](https://kr.investing.com/economic-calendar/ism-manufacturing-pmi-173) |
| 12-02 00:00 | 미국 | 미국 노동부 JOLTS (구인, 이직 보고서) (10월) | 7.739M | 7.440M | 7.525M | [Investing.com](https://kr.investing.com/economic-calendar/jolts-job-openings-1057) |
| 12-02 00:00 | 미국 | 건설지출 (MoM) (10월) | 1.7% | 0.7% | -1.2% | [Investing.com](https://kr.investing.com/economic-calendar/construction-spending-45) |
| 12-02 00:00 | 미국 | ISM 제조업고용지수 (11월) | 54.2 | — | 52.4 | [Investing.com](https://kr.investing.com/economic-calendar/ism-manufacturing-employment-1046) |
| 12-02 00:00 | 미국 | ISM 제조업물가지수 (11월) | 70.2 | 71.4 | 75.2 | [Investing.com](https://kr.investing.com/economic-calendar/ism-manufacturing-prices-174) |
| 12-02 01:30 | 미국 | 애틀랜타 연방준비은행의 GDPnow (4분기) | 3.1% | 2.9% | 2.9% | [Investing.com](https://kr.investing.com/economic-calendar/atlanta-fed-gdpnow-2260) |
| 12-02 06:30 | 미국 | 미국석유협회 주간 원유 재고 | -1.191M | -0.410M | 0.126M | [Investing.com](https://kr.investing.com/economic-calendar/api-weekly-crude-stock-656) |

**2026-12-02 11:05 KST 보완** 07시 정보 마감 기준으로 경제 캘린더를 다시 조회해 발표 결과 표를 추가했습니다. ISM 제조업 PMI는 공식 발표와도 대조했습니다. [ISM 11월 보고서](https://www.ismworld.org/globalassets/pub/research-and-surveys/rob/pmi/turk202611pmi.pdf)

## 뉴스

> **2026-12-02 뉴스 정정** 12월 1일 미국 장 마감과 당시 공개된 자료를 다시 확인해 주요 뉴스를 정리했습니다. 초기 목록의 은행 기사는 11월 27일 발생한 폐쇄 사건의 후속 보도였습니다. 자동 번역의 지명·은행명 오류도 확인했습니다. [미 통화감독청 폐쇄 발표](https://www.occ.gov/news-issuances/news-releases/2026/nr-occ-2026-106.html)

### 1. 미국 증시 상승 마감

S&P 500은 **+0.81%**, 나스닥 종합은 **+1.31%**, 다우존스는 **+0.22%**로 마감했습니다. AP는 엔비디아 등 AI 관련주 강세가 나스닥 상승을 이끌었다고 보도했습니다. [AP 마감 보도](https://apnews.com/article/75aba9fb5759b3e8046092cf4f69f3f3)

### 2. 사이버먼데이 미국 온라인 지출 156억 달러

Adobe Analytics에 따르면 11월 30일 사이버먼데이 온라인 지출은 **156억 달러**로 전년 대비 **9.5%** 늘었습니다. Adobe의 기존 전망치 **151억 달러**도 웃돌았습니다. [Adobe 집계](https://news.adobe.com/news/downloads/pdfs/2026/12/adobe-cyber-week-recap.pdf) · [CNBC 보도](https://www.cnbc.com/2026/12/01/black-friday-cyber-monday-spending.html)

### 3. 미국 10월 구인 건수 770만 건

미 노동통계국은 10월 구인 건수가 **770만 건**, 신규 채용은 **540만 건**이라고 발표했습니다. 두 수치 모두 전월과 큰 변화가 없었다고 설명했습니다. [미 노동통계국 JOLTS](https://www.bls.gov/news.release/archives/jolts_12012026.htm)

### 4. 마벨, 분기 매출 31.55억 달러 발표

마벨의 2027회계연도 3분기 매출은 **31억 5,500만 달러**로 전년 동기 대비 **52%** 늘었습니다. 희석 EPS는 **0.75달러(GAAP)**, **1.11달러(비GAAP)**였습니다. [마벨 실적 발표](https://investor.marvell.com/news-events/press-releases/detail/1045/marvell-technology-inc-reports-third-quarter-of-fiscal-year-2027-financial-results-and-provides-update-on-lumentum-transaction)

MarketWatch에 따르면 마벨 주가는 실적 발표 뒤 시간외 거래에서 약 **4% 하락**했습니다. 매체는 루멘텀 인수에 대한 시장의 우려를 함께 짚었습니다. [시간외 보도](https://www.marketwatch.com/story/marvells-stock-falls-as-pending-lumentum-deal-clouds-over-upbeat-earnings-88fb1948)

### 5. 엔비디아 청문회와 수출 규제

젠슨 황 CEO는 하원 증언을 앞두고 공개한 발언문에서 엔비디아가 수출통제 법규를 준수했고, 자신이 아는 한 메가스피드의 대중국 우회 공급은 없었다고 밝혔습니다. 앞서 엔비디아는 최고준법감시인 신설 등 준법 체계 확대를 발표했습니다. 반도체 관련 규제 3건의 국방수권법 편입은 앞선 보도에서 논의 단계로 다뤘습니다. [경북매일](https://kbmaeil.com/article/20261202500019) · [뉴시스](https://www.newsis.com/view/NISX20261201_0003889683) · [뉴스핌](https://www.newspim.com/news/view/20261130001404)

### 6. 미국 10년물 5% 재돌파, WTI 급등

연합인포맥스는 현지 오후 3시 10년물 금리가 **5.054%**였다고 보도했습니다. 같은 날 WTI 1월물은 **86.41달러(+4.87%)**에 마감했습니다. 연합인포맥스는 예상치를 웃돈 경제지표와 유가 상승 등을 채권 약세의 배경으로 거론했습니다. [연합인포맥스](https://kbthink.com/news-list/view.html?newsId=20261202053537669) · [이투데이](https://www.etoday.co.kr/news/view/2655516)

## 앞으로의 경제 발표 일정

향후 14일 미국·한국 일정입니다. 모두 한국 시간(KST)이며 발표된 실제 수치는 이 표에 사용하지 않습니다.
Investing.com 일정과 BEA 공식 일정을 함께 확인합니다. 별점 2~3 일정 및 BEA를 우선 표시합니다.
현재 조회한 일정이므로 과거 정보 마감 당시의 예정일과 일치한다고 보증할 수 없습니다.

| 예정 시각(KST) | 국가 | 발표 | 출처 |
|---|---|---|---|
| 12-02 08:00 | 한국 | 한국 소비자물가지수 (YoY)  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/south-korean-cpi-467) |
| 12-02 08:00 | 한국 | 한국 소비자물가지수 (MoM)  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/south-korean-cpi-744) |
| 12-02 22:15 | 미국 | ADP 비농업부문 고용 변화  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/adp-nonfarm-employment-change-1) |
| 12-02 22:30 | 미국 | GDP by County and Personal Income by County, 2025 | [BEA 공식 일정](https://www.bea.gov/news/schedule) |
| 12-03 00:30 | 미국 | 원유재고 | [Investing.com](https://kr.investing.com/economic-calendar/eia-crude-oil-inventories-75) |
| 12-03 00:30 | 미국 | 쿠싱 원유 재고 | [Investing.com](https://kr.investing.com/economic-calendar/eia-weekly-cushing-oil-inventories-1657) |
| 12-03 22:30 | 미국 | 신규 실업수당청구건수 | [Investing.com](https://kr.investing.com/economic-calendar/initial-jobless-claims-294) |
| 12-03 22:30 | 미국 | 연속 실업수당청구건수 | [Investing.com](https://kr.investing.com/economic-calendar/continuing-jobless-claims-522) |
| 12-03 23:45 | 미국 | 서비스 구매관리자지수  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/services-pmi-1062) |
| 12-03 23:45 | 미국 | 마킷 종합 구매관리자지수  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/s-p-global-composite-pmi-1492) |
| 12-04 00:00 | 미국 | ISM 비제조업구매자지수  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/ism-non-manufacturing-pmi-176) |
| 12-04 00:00 | 미국 | 공장수주 (MoM)  (10월) | [Investing.com](https://kr.investing.com/economic-calendar/factory-orders-100) |
| 12-04 00:00 | 미국 | ISM 비제조업고용지수  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/ism-non-manufacturing-employment-1048) |
| 12-04 00:00 | 미국 | ISM 비제조업물가지수  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/ism-non-manufacturing-prices-1049) |
| 12-04 22:30 | 미국 | 미국 평균 시간당 임금 (MoM)  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/average-hourly-earnings-8) |
| 12-04 22:30 | 미국 | 비농업고용지수  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/nonfarm-payrolls-227) |
| 12-04 22:30 | 미국 | 실업률  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/unemployment-rate-300) |
| 12-08 22:30 | 미국 | U.S. International Trade in Goods and Services, October 2026 | [BEA 공식 일정](https://www.bea.gov/news/schedule) |
| 12-09 08:00 | 한국 | 한국 GDP (QoQ)  (3분기) | [Investing.com](https://kr.investing.com/economic-calendar/south-korean-gdp-471) |
| 12-09 08:00 | 한국 | 한국 GDP (YoY)  (3분기) | [Investing.com](https://kr.investing.com/economic-calendar/south-korean-gdp-745) |
| 12-10 00:00 | 미국 | 기존주택판매  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/existing-home-sales-99) |
| 12-10 04:00 | 미국 | 연방공개시장위원회 성명서 | [Investing.com](https://kr.investing.com/economic-calendar/fomc-statement-398) |
| 12-10 04:00 | 미국 | 금리결정 | [Investing.com](https://kr.investing.com/economic-calendar/interest-rate-decision-168) |
| 12-10 04:30 | 미국 | FOMC 기자 회견 | [Investing.com](https://kr.investing.com/economic-calendar/fomc-press-conference-1692) |
| 12-10 22:30 | 미국 | 근원 소비자물가지수 (MoM)  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/core-cpi-56) |
| 12-10 22:30 | 미국 | 소비자물가지수 (MoM)  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/cpi-69) |
| 12-10 22:30 | 미국 | 소비자물가지수 (YoY)  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/cpi-733) |
| 12-10 22:30 | 미국 | 신규 실업수당청구건수 | [Investing.com](https://kr.investing.com/economic-calendar/initial-jobless-claims-294) |
| 12-10 22:30 | 미국 | Real Personal Consumption Expenditures by State and Real Personal Income by State, 2025 | [BEA 공식 일정](https://www.bea.gov/news/schedule) |
| 12-15 22:30 | 미국 | 생산자물가지수 (MoM)  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/ppi-238) |

총 140건 확보 · 시간대 교차검사 True · 실패 출처 0개 · 수집 제한 도달 False.
일정은 변경될 수 있으며 공식기관 전체 일정을 모두 수집한 것은 아닙니다.

일정 조회 시각: 2026-12-02 07:34 KST. 표에는 최대 30건을 표시하고 전체 응답은 별도로 보존합니다.

### 기업 실적 발표 예정 (Upcoming Earnings)

Nasdaq의 추정 일정입니다. 오늘부터 14일 뒤까지 미국 동부시간(ET) 기준입니다. 하루 최대 2개 종목을 시가총액 순으로 표시합니다. EPS는 발표 전 시장 예상치입니다.

| 예정일(ET) | 종목 | 발표 구분(ET) | 예상 EPS | 출처 |
|---|---|---|---:|---|
| 2026-12-04 | KT Corporation (KT) | 미정 | — | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-04 | KNOT Offshore Partners LP (KNOP) | 장 시작 전 | $0.06 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-07 | Toll Brothers, Inc. (TOL) | 장 마감 후 | $4.88 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-07 | Oil-Dri Corporation Of America (ODC) | 장 마감 후 | — | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-08 | Synopsys, Inc. (SNPS) | 장 마감 후 | $3.09 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-08 | AutoZone, Inc. (AZO) | 장 시작 전 | $36.04 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-09 | Broadcom Inc. (AVGO) | 장 마감 후 | $3.45 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-09 | Adobe Inc. (ADBE) | 장 마감 후 | $5.11 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-10 | Costco Wholesale Corporation (COST) | 장 마감 후 | $4.89 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-10 | Ciena Corporation (CIEN) | 장 시작 전 | $1.77 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-11 | Johnson Outdoors Inc. (JOUT) | 장 시작 전 | ($0.74) | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-11 | Mesabi Trust (MSB) | 미정 | — | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-14 | Oracle Corporation (ORCL) | 장 마감 후 | $1.56 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-14 | Abivax SA (ABVX) | 장 마감 후 | ($1.27) | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-15 | Lennar Corporation (LEN) | 미정 | $1.44 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-15 | Lennar Corporation (LEN.B) | 미정 | — | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |

일정 128건 확보 · 표에 16건 표시.
일부 자료만 수집했습니다. 실패 3건 · 수집 제한 도달 False.

일정 조회 시각 2026-12-02 07:34 KST. 당일 일정은 이미 발표됐을 수 있습니다.

## 그밖의 주요 이슈 탐색

시간창 안의 RSS 제목을 주제별로 최대 2건씩 표시합니다. 제목 분류이며 본문 검증·인과 판단은 아닙니다.

**중앙은행·물가·고용**
- 12-02 06:52 [Americans Hold a Record 48% of Their Financial Assets in Stocks, Fed Data Show. A 68-Year-Old Who Split $500,000 60/40 in 2016 and Never Rebalanced Is at 83% - 24/7 Wall St.](https://news.google.com/rss/articles/CBMioAJBVV95cUxPeUNHV2lhX1ZGb3hLd0xyNEZ2NkFsLXRLNFhEcmxYeEJWZXVXSHJESnRDYUxDTHhENHJncG5zZHlqM0p6S0VvN0hwekFIQ1NEQmo5ZGIwaFJNTzdEYXd2ZjE2TG9mbndIYTgyM3RqTEs0UVA0Y0xRcjRleVdJOVJLSE4tV0gzZFVqajdQVm5BenlyY2l5OVpfbzNKeWYxdGEzMi1lRHN0dExvcVdMTFFlZk9IVmZUcUlRWWl6VE95UkQ4XzZSNU81dHZjOTZHMTNjQzlwbnV1RENnWTRlNVpxcTRKODRIRzJJX0RIRmwwQ29sZTFYdlU3Ym9VbG5xazQ0QXBFV01pdzJNV2RDcm1HQnlYZkI3enR0VEdjM3ZzMUE?oc=5) (24/7 Wall St.)
- 12-02 06:47 [RBA’s Bullock Says Biggest Worry is People Believing Inflation Here to Stay - Bloomberg.com](https://news.google.com/rss/articles/CBMixwFBVV95cUxQM0FzWkxhUXA1QzZEWVJLT0UyNEdENU1Tb01SM1UyNzNKWGpvak92TnpPNGZjcGRuQlVPdW5kZ1NYUGJDM2NqWnFDVjdMTXBJSTZMZGlTZHlvWTFMYVYxamhBaFJra1NaN2JtWkpDMWVneHh1T25GbmtrOHluR2RUbW9mWnRaZUs2RGk0UjhIV082eHVVNXZ4X1JDU1c5VzN6WW1RMlJQSXFKbERvWEJRbThqVU5qcl9ad2tReC1RWWdpM1l1NTVr?oc=5) (Bloomberg.com)

**정책·관세**
- 12-02 06:44 [Vance Defends Tariffs, Links American Industrial Revival to Upward Mobility - Coalition For A Prosperous America](https://news.google.com/rss/articles/CBMiqAFBVV95cUxNejBGVWdsc1FaWG5neGRfeEpBTVRxN0U3a2t2SDE2VjNOLTIxcjNyNkdRV1lxOGtFR205WGVUX2VkYXc0azlYbWlaVFVKOUZ4NVlsWjhnSjk0eWxkNm03RkstVU5QUFUxME1VR25jQk1KRkhRZzUyTklCOHo3d29raTR5WksteE9KcmlKcWpIclVOZ0U4SDBwTDhGWGc2SlZSVVppUS1XVEc?oc=5) (Coalition For A Prosperous America)
- 12-02 06:09 [US Dairy Output Rises as Industry Warns Against New Tariffs - www.czapp.com](https://news.google.com/rss/articles/CBMioAFBVV95cUxNTXR0LXlIT0pPeTdTZ1FSWUxldWpaeW82TWViQjhvZ1ZVa25WZ3B6SkdMZjZLcGd0Z25QVXpIZFdvVWxhUkR5S01PWUdiLUVVOVBaRXhxQ1gzWHhmaTBYazlSdmZBTW5sOFFFMVVlX0JNS1RaUk1EMnhfcUVPanVmN21mZ3pCTzB6TlBfUW1wZ1Z0ZEIxZHNDQ2gzbEtsUjVH?oc=5) (www.czapp.com)

**주요 기업 실적·AI**
- 12-02 06:58 [ONE Gas expects earnings growth and more system investments in 2027 - Oklahoma Energy Today](https://news.google.com/rss/articles/CBMipAFBVV95cUxQUUNWVGd4SGs2dTZlTGVVaTFnVjF0WEx5eXpYQWpEY01qVGFkbDJ4eHhBMmpZNnR6MnBvTEczb1VWWFpsQmFOWDJRemlIQVYyQW9ybGdfdmc0X3kxNVE0UTBtX1JaSUx3a3VkYUlETF9DVHBKU1QtVzhyOWRfVXdRX2F6dHI0Xzk2ZUxKbWZsa01ma3JtRnNPMTJLWXkycUFtMmJuUQ?oc=5) (Oklahoma Energy Today)
- 12-02 06:55 [It's a new era for Nvidia as Jensen Huang testifies during the chipmaker's splashy conference](https://www.cnbc.com/investingclub/2026/12/01/its-a-new-era-for-nvidia-as-jensen-huang-testifies-during-the-chipmakers-splashy-conference.html) (www.cnbc.com)

**반도체**
- 12-02 06:55 [It's a new era for Nvidia as Jensen Huang testifies during the chipmaker's splashy conference](https://www.cnbc.com/investingclub/2026/12/01/its-a-new-era-for-nvidia-as-jensen-huang-testifies-during-the-chipmakers-splashy-conference.html) (www.cnbc.com)
- 12-02 06:28 [Stocks Climb Buoyed By AI Trade as Nvidia Gains on Report of Trump Admin Considering a Stake in the Company - Yahoo Finance](https://news.google.com/rss/articles/CBMimAFBVV95cUxQMTFQbWhEUWJrbHJJTGZrRWZhY1k4d0M5ZlpKcnVsRGJWaVg5UEJ1Q2kxeGlqekI2b1c3eW1PbldfV092TVJNdEhUclRXMUlxdEpNaDg2R19DdHMzUVA2bTlwS1JONVAwUWxjSG1MVU10X0p6bEFxQWVOOElTQ3VXX1JqOVhmOGtQekQzSjVGNmRpLURXY0dJYQ?oc=5) (Yahoo Finance)

**바이오**
- 12-01 14:52 [임상시험도 안 했는데 기업가치 500억달러…AI 신약 거품론](https://www.hankyung.com/article/202612011933i) (www.hankyung.com)

**로봇**
- 해당 키워드로 확보한 기사가 없습니다.

**화장품**
- 12-01 11:04 ['K뷰티 랠리' 소외됐던 LG생활건강…내년 실적 개선 기대](https://www.hankyung.com/article/202612011321i) (www.hankyung.com)

**이차전지**
- 해당 키워드로 확보한 기사가 없습니다.

**지정학·원자재**
- 12-02 06:45 [Asia Seaborne Crude Oil Imports Hit Record High, but Fuel Remains Tight: Russell - EnergyNow.com](https://news.google.com/rss/articles/CBMirgFBVV95cUxPdkpMVHhMMXk4cjVSTVZMbFRZQjZqdHJwX2d1aXFWbjZHcDlSLVJuMFdQeDlXNTdVTEdwMEFBdXlBZGllNU1ZMGt2UDFuVzMzanJYbUpIX1Vtc1hfVW9Bc0FQWExPVVhucnpjZTdBOGVjNXQ2UGtqa1VFVE1JdkkyQ0FKU0V1THF5dGhmaXpDSnNhUUl3V0JZMnA4UVROS3JCQXd6TlVZNWRaUE5JNVE?oc=5) (EnergyNow.com)
- 12-02 06:24 [Tuberville taps former Shell Oil president to lead ALDOT - WSFA](https://news.google.com/rss/articles/CBMijwFBVV95cUxPU2FnTndhQ3JGeXE3ZkVReXhNMWFBeXBrekVxSWFnU0hybUJrVXJZeHZ5d2JNMHUzU1dNY0dCUDRGdEthWE5pWVFYU2hzYWtjVUtqYTRHYXYxdzBEQl9qMUJaTlc0OG5NRmduNWVZeDQwd0tyd0NrVEtpODc2ZnVaajktVDVua0JqVjdha0loQQ?oc=5) (WSFA)

**금융 불안**
- 12-02 00:05 [Google has an AI problem Wall Street can't ignore: Rising credit risk and falling profit estimates - Yahoo Finance](https://news.google.com/rss/articles/CBMi8gFBVV95cUxQdEJ2WnVJSmFzbDZZN3hpcl9uY3dGamgyVFBqYlJaRGZybFFnTmdjZ2VTQmVqYmdKRWtFVm12TUNwQl9KNUVrQ0xyaE1tb1d0T1lsZWFQa2pYZnZMVEM3Wjh1eFVOMExfUmgtaXF6SGs0VDNRZjlFVnBpWTVFXzl6MEVXbkxMZms4QlFmVC1PdTM2NmNnUGp0djJRM0N6Qk9PWXNHb19yOHk0RksxY1RBSjNWaFphMThxZHBQNjhTNEd1VkEtc3RpVGJoM1dkUENaR0JadGJMTkhDMTJMR3BvOUF1TjhEVEZ1TDlLN0JHWkNXZw?oc=5) (Yahoo Finance)
- 12-01 22:32 [Bidding for commercial real estate weakens, despite ample credit. Here's why](https://www.cnbc.com/2026/12/01/bidding-for-commercial-real-estate-weakens-despite-ample-credit.html) (www.cnbc.com)

**소비·유통**
- 12-02 06:36 [Pizza Stocks Are Getting Crushed. Black Friday Weekend Spending Was Weak, Too. - Barron's](https://news.google.com/rss/articles/CBMioAFBVV95cUxQdjNack9oYXR5TDAwWm40YmdNTmgwWU8wTktVYW5yLVpaRnRnd3dKOGZvMlpaY1V5eWp0Nmo1SGlkQXNfMURBWGFjcnJFN3Z4ZmZIUkZhaUJTLUlRN0I5T0l0OEd1RDhaaGZCajNSS0N1aGtkckFDVHV3OHVqS2lCNlNnMTFyM1lVYVdyRWpDTFhBbjQ2ekNudnBUVDVVaDJU?oc=5) (Barron's)

**미 의회·규제**
- 12-02 00:35 [[포토] 美 하원 청문회 출석한 젠슨 황](https://www.hankyung.com/article/2026120130531) (www.hankyung.com)

**지수 마감**
- 12-02 06:47 [Marvell’s stock falls as pending Lumentum deal clouds over upbeat earnings - MarketWatch](https://news.google.com/rss/articles/CBMitwFBVV95cUxOUUJrU1dfQ25femZiZWlfUGZYaklmRVFwVmEtLThNa1VFQi1lWXVJZXI1N20xQXQtZWw2NFA4RG1XV1dLYmpsQ1U4eENFVzlqSG5fUlZ4NzV5VENfb2tuczlXRHVmQ1dOdHNfOEJIU0RVMFgtd0xFZ2w2UnZ6SUxVYWtMWGVrMTJ5UGUzRUZfWVY4a2FJZEV1ZnczMzluTmJsQnJlblRaYk1DUnllNUU0SmZTS195RHc?oc=5) (MarketWatch)

**미국 국채금리**
- 12-02 05:54 [Bitcoin Price Holds Near $60,500 as Treasury Yields Top 5% - Bitcoin Magazine](https://news.google.com/rss/articles/CBMie0FVX3lxTE5TYmp0N21LMUZWWU9selk3bGo4MHR4MTNaZ3NlVDNoMDVWRnF1UEtxZVpOYmdjQl9mNmw0R0o4VmpuZ3BIWHNQV0VoLVZIblBoN0EtQ1p0V3NrRnlsTzB4TmRvTFJ2LVNHcWZnTXVXb1lQRDZXaVlHYTMxYw?oc=5) (Bitcoin Magazine)

**은행 건전성**
- 12-02 05:51 [Paraguay Bank Failure - Washington Times](https://news.google.com/rss/articles/CBMiiwFBVV95cUxQZUNKZFp2TV9fTFZYSUxuY3hUUDAtYVVJaHlieFFYMUNJZl9wQVpIMzhrNTNlU2JsaFdfTnBrckJDUTNKbUh3TDNzNExhR3JiMEdMX3ZjNWtqNERaQlNlYnU3a2dLd1BjZ3pXZ3NqRTV5a0V5V1dqRnhWd2dNR0hkX3FvSGlJNTJhSllR?oc=5) (Washington Times)

- 변동 점검: [필라델피아 반도체](https://finance.yahoo.com/quote/%5ESOX/history/) 2026-12-01 +4.71% (초기 알림 기준 ±2%). 원인 설명을 자동으로 붙이지 않았습니다.

## 최초 자동 실행의 수집 범위와 누락

- 24시간 창 안의 중복 제거 기사: 320개. 키워드로 선택한 기사: 4개.
- 시간창 밖에서 제외한 RSS 항목: 125개. 수집 실패 피드: 2개.
- 원문 문장 표시: 1개. 자동 번역 검토 통과: 3개. 번역 보류: 0개. 선택·번역 검사 제외 기록: 0개.
- 선택 기사 중 본문 확보: 2개.
- RSS는 최신 일부 기사만 제공합니다. Google News 검색 결과도 전체 기사를 보장하지 않습니다.
- 제목만 확보한 기사는 제목으로 표시합니다. 지금 다시 조회한 기사는 당시 마감 시각 뒤에 수정됐거나, 검색 서비스가 마감 뒤에야 목록에 반영했을 수 있습니다.
- 추가 자료는 위 항목별 수집 상태와 시간 확인 여부를 따릅니다.

실패 피드: https://news.google.com/rss/search, https://news.google.com/rss/search

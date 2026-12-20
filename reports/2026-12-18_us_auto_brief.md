# 2026-12-18 미국 장 마감 — 사후 재현 보완본

- 정보 마감: **2026-12-19 07:00 KST**
- 실제 수집·생성: 2026-12-20 12:58 KST
- 실행 성격: 현재 조회한 과거 기사를 게시 시각으로 거른 **사후 재현**. 당시 저장된 원본으로 재생한 결과가 아닙니다.
- 원래 예약 실행이 네트워크 연결 실패로 자료를 확보하지 못해 사후 재수집했습니다. 자료 수집·시세 계산은 Python, 이슈 선정과 요약은 Codex가 저장된 원문과 대조해 작성한 보완본입니다(로컬 모델 재실행 없음).

## 한눈에 보기

- **증시** S&P 500 **7,301.33** (+1.46%) · 나스닥 종합 **24,888.18** (+1.92%) · 다우존스 **49,574.63** (+1.23%) · 필라델피아 반도체 **10,194.41** (+0.14%)
- **경제지표** CFTC 원유 투기적 순포지션 **28.8K** · CFTC 금 투기적 순포지션 **168.6K** · CFTC 나스닥 100 투기적 순포지션 **22.3K**

## 주요 이슈

### 증시 이슈

#### 1. 기술주 반등에 뉴욕증시 사흘 연속 상승

18일 뉴욕증시는 다우 +1.23%, S&P 500 +1.46%, 나스닥 +1.92%로 마감했다. 연합뉴스는 미중 반도체 협의 관련 불확실성 완화와 소비심리 지표 호조를 투자심리 개선 배경으로 전했다. 반도체지수는 시장 데이터 기준 +0.14%에 그쳐 나스닥 상승폭과 차이가 있었다. [www.yna.co.kr](https://www.yna.co.kr/view/AKR20261219008900072)

#### 2. 미 상무부, 수출통제 명단에 47개 기관·기업 추가

미 상무부 산업안보국(BIS)은 18일 메가스피드 인도네시아 법인 등 47개 기관·기업을 Entity List에 추가했다. 한국·대만·싱가포르 등도 명단에 포함됐다. 상무부는 첨단 컴퓨팅 품목이 통제 대상 최종 사용자에게 우회 공급될 위험을 이유로 제시했다. 기존 메가스피드 관련 제재에 이은 후속 조치다. [미 연방관보 원문](https://www.federalregister.gov/public-inspection/2026-26009/additions-and-revisions-to-the-entity-list) [www.yna.co.kr](https://www.yna.co.kr/view/AKR20261219004951071)

#### 3. 뉴욕 연은 총재, AI 투자발 물가 압력에 금리 인상 가능성 언급

존 윌리엄스 뉴욕 연은 총재는 18일 CNBC에서 AI 관련 투자와 지출이 수요를 늘려 소비자·기업 가격에 상승 압력을 가하고 있다고 평가했다. 향후 물가 압력에 더 높은 금리가 필요할 수 있다는 견해를 밝혔다. 이는 개별 정책위원의 판단이며 다음 FOMC 결정은 예정된 지표를 확인해야 한다. [www.cnbc.com](https://www.cnbc.com/2026/12/18/fed-williams-ai-inflation-interest-rates.html)

#### 짧게 볼 소식

- [Nike misses earnings and revenue estimates as sales drop in all key markets](https://www.cnbc.com/2026/12/17/nike-nke-q2-2027-earnings.html)

### 매크로 이슈

#### 1. 미국 3분기 경상수지 적자 확대

BEA는 3분기 경상수지 적자를 3,614억 달러로 발표했다. 2분기 수정치 2,600억 달러에서 1,014억 달러 확대됐다. 명목 GDP 대비 적자 비율은 3.2%에서 4.4%로 높아졌다. BEA는 상품수지 적자 확대가 주요 배경이라고 설명했다. [BEA](https://www.bea.gov/news/2026/us-international-transactions-and-investment-position-3rd-quarter-2026)

### 시장 해석과 확인할 점

- **시장 해석** 지수가 동반 상승했지만 SOX 상승폭은 +0.14%로 상대적으로 제한적이었다. AI 관련 수요 기대와 수출규제 강화라는 두 변수를 반도체 실적 추정과 함께 확인할 필요가 있다.
- **확인할 점** 미 재무부 기준 3년물 4.82%, 10년물 4.98%로 16bp 차이다. 경상수지 적자 확대와 연은의 수요·물가 평가를 각각 확인하고, 23일 예정된 GDP 수정치 및 개인소득·지출 발표에서 성장·물가 평가가 달라지는지 살핀다.

## 시장 데이터

수치는 Python으로 정리했습니다. 보조 제공자의 현재 역사 데이터이며 수정 전 자료·당시 이용 가능 시각을 보증하지 않습니다.

| 지표 | 관측일 | 값 | 직전 관측 대비 | 출처 |
|---|---|---:|---:|---|
| S&P 500 | 2026-12-18 | 7,301.33 points | +1.46% | [Yahoo Finance](https://finance.yahoo.com/quote/%5EGSPC/history/) |
| 나스닥 종합 | 2026-12-18 | 24,888.18 points | +1.92% | [Yahoo Finance](https://finance.yahoo.com/quote/%5EIXIC/history/) |
| 다우존스 | 2026-12-18 | 49,574.63 points | +1.23% | [Yahoo Finance](https://finance.yahoo.com/quote/%5EDJI/history/) |
| 필라델피아 반도체 | 2026-12-18 | 10,194.41 points | +0.14% | [Yahoo Finance](https://finance.yahoo.com/quote/%5ESOX/history/) |
| 달러인덱스 | 2026-12-17 | 106.05 points | -0.53% | [Yahoo Finance](https://finance.yahoo.com/quote/DX-Y.NYB/history/) |
| 원/달러 | 2026-12-17 | 1,353.20 KRW/USD | +0.92% | [Yahoo Finance](https://finance.yahoo.com/quote/KRW%3DX/history/) |
| 미국 10년물 시장 시세 | 2026-12-18 | 4.979 % | +0.8bp (2026-12-17) | [Yahoo Finance](https://finance.yahoo.com/quote/%5ETNX/history/) |
| WTI 근월 연속선물 | 2026-12-18 | 81.25 USD/bbl | -0.32% | [Yahoo Finance](https://finance.yahoo.com/quote/CL%3DF/history/) |
| 미국 10년물 | 2026-12-18 | 4.98 % | -1bp (2026-12-17) | [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv) |
| 미국 3년물 | 2026-12-18 | 4.82 % | +1bp (2026-12-17) | [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv) |
| 미국 2년물 | 2026-12-18 | 4.81 % | +0bp (2026-12-17) | [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv) |
| 미국 5년물 | 2026-12-18 | 4.82 % | +0bp (2026-12-17) | [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv) |
| 미국 30년물 | 2026-12-18 | 5.37 % | -1bp (2026-12-17) | [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv) |
| 연방기금 목표금리 상단 **[참고만]** | 2026-12-18 | 4.25 % | +0bp (2026-12-17) | [FRED](https://fred.stlouisfed.org/series/DFEDTARU) |

- **5년물−2년물** +1bp (2026-12-18). [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv)
- **10년물−2년물** +17bp (2026-12-18). [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv)


원/달러·달러인덱스는 마감시각 이후 값의 유입을 피하려고 완료된 UTC 일봉만 사용합니다. 관측일이 오래될 수 있습니다.
미 재무부·FRED 금리는 관측일과 원본 갱신 시각을 별도로 확인합니다. [참고만]은 페이지 갱신이 마감 이후라 당시 이용 가능성을 확인할 수 없는 값입니다.

10년물 시장 시세(^TNX)와 재무부·FRED 고정만기 금리는 관측 기준이 다릅니다. WTI는 공급자가 제공하는 근월 연속선물 일봉입니다.

- 미국 10년물 공식 페이지 갱신: 2026-12-19 05:50 KST
- 미국 3년물 공식 페이지 갱신: 2026-12-19 05:50 KST
- 미국 2년물 공식 페이지 갱신: 2026-12-19 05:50 KST
- 미국 5년물 공식 페이지 갱신: 2026-12-19 05:50 KST
- 미국 30년물 공식 페이지 갱신: 2026-12-19 05:50 KST
- 연방기금 목표금리 상단 공식 페이지 갱신: 2026-12-19 22:01 KST

## 발표된 경제지표

직전 24시간의 주요 한국·미국 지표입니다. 시각은 캘린더 기준이며, 실제·예상·이전 값은 조회 당시 표시된 값입니다. 사후 수정값이 포함될 수 있습니다.

| 일정 시각(KST) | 국가 | 지표 | 실제 | 예상 | 이전 | 출처 |
|---|---|---|---:|---:|---:|---|
| 12-18 22:30 | 미국 | 경상수지 (3분기) | -361.4B | -328.0B | -260.0B | [Investing.com](https://kr.investing.com/economic-calendar/current-account-81) |
| 12-19 00:00 | 미국 | 미국 미시간대 인플레이션 기대치 (12월) | 3.5% | 3.5% | 3.7% | [Investing.com](https://kr.investing.com/economic-calendar/michigan-1-year-inflation-expectations-389) |
| 12-19 00:00 | 미국 | 미시간 5년 인플레이션 예상 (12월) | 3.2% | 3.2% | 3.3% | [Investing.com](https://kr.investing.com/economic-calendar/michigan-5-year-inflation-expectations-1568) |
| 12-19 00:00 | 미국 | 미시간대 소비자기대지수 (12월) | 58.7 | 58.8 | 58.8 | [Investing.com](https://kr.investing.com/economic-calendar/michigan-consumer-expectations-900) |
| 12-19 00:00 | 미국 | 미시간대 소비자심리지수 (12월) | 56.4 | 55.7 | 51.5 | [Investing.com](https://kr.investing.com/economic-calendar/michigan-consumer-sentiment-320) |
| 12-19 00:00 | 미국 | 미국 선행지수 (MoM) (11월) | -0.5% | -0.1% | -0.2% | [Investing.com](https://kr.investing.com/economic-calendar/us-leading-index-1968) |
| 12-19 03:00 | 미국 | 베이커 휴즈 굴착장비수 | 476 | 471 | 472 | [Investing.com](https://kr.investing.com/economic-calendar/baker-hughes-u.s.-rig-count-1652) |
| 12-19 03:00 | 미국 | 미국 베이커 휴즈 총 원유시추수 | 612 | — | 608 | [Investing.com](https://kr.investing.com/economic-calendar/u.s.-baker-hughes-total-rig-count-1810) |
| 12-19 05:30 | 미국 | CFTC 원유 투기적 순포지션 | 28.8K | — | 41.9K | [Investing.com](https://kr.investing.com/economic-calendar/cftc-crude-oil-speculative-positions-1653) |
| 12-19 05:30 | 미국 | CFTC 금 투기적 순포지션 | 168.6K | — | 160.3K | [Investing.com](https://kr.investing.com/economic-calendar/cftc-gold-speculative-positions-1618) |
| 12-19 05:30 | 미국 | CFTC 나스닥 100 투기적 순포지션 | 22.3K | — | 27.9K | [Investing.com](https://kr.investing.com/economic-calendar/cftc-nasdaq-100-speculative-positions-1959) |
| 12-19 05:30 | 미국 | CFTC S&P 500 투기적 순포지션 | -46.2K | — | -68.5K | [Investing.com](https://kr.investing.com/economic-calendar/cftc-s-p-500-speculative-positions-1619) |

## 앞으로의 경제 발표 일정

향후 14일 미국·한국 일정입니다. 모두 한국 시간(KST)이며 발표된 실제 수치는 이 표에 사용하지 않습니다.
Investing.com 일정과 BEA 공식 일정을 함께 확인합니다. 별점 2~3 일정 및 BEA를 우선 표시합니다.
현재 조회한 일정이므로 과거 정보 마감 당시의 예정일과 일치한다고 보증할 수 없습니다.

| 예정 시각(KST) | 국가 | 발표 | 출처 |
|---|---|---|---|
| 12-22 06:00 | 한국 | 한국 생산자물가지수 (MoM)  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/south-korean-ppi-648) |
| 12-22 22:15 | 미국 | ADP 주간 고용변화 보고서 | [Investing.com](https://kr.investing.com/economic-calendar/adp-employment-change-weekly-2295) |
| 12-23 00:00 | 미국 | CB 소비자신뢰지수  (12월) | [Investing.com](https://kr.investing.com/economic-calendar/cb-consumer-confidence-48) |
| 12-23 06:30 | 미국 | 미국석유협회 주간 원유 재고 | [Investing.com](https://kr.investing.com/economic-calendar/api-weekly-crude-stock-656) |
| 12-23 22:00 | 미국 | 건축승인건수  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/building-permits-25) |
| 12-23 22:30 | 미국 | 근원 소비지출물가지수 (MoM)  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/core-pce-price-index-61) |
| 12-23 22:30 | 미국 | 근원 개인소비지출 물가지수 (YoY)  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/core-pce-price-index-905) |
| 12-23 22:30 | 미국 | GDP (QoQ)  (3분기) | [Investing.com](https://kr.investing.com/economic-calendar/gdp-375) |
| 12-23 22:30 | 미국 | 신규 실업수당청구건수 | [Investing.com](https://kr.investing.com/economic-calendar/initial-jobless-claims-294) |
| 12-23 22:30 | 미국 | GDP (Third Estimate), Industries, Corporate Profits, State GDP, and State Personal Income, 3rd Quarter 2026 | [BEA 공식 일정](https://www.bea.gov/news/schedule) |
| 12-23 22:30 | 미국 | Personal Income and Outlays, November 2026 | [BEA 공식 일정](https://www.bea.gov/news/schedule) |
| 12-23 22:30 | 미국 | 연속 실업수당청구건수 | [Investing.com](https://kr.investing.com/economic-calendar/continuing-jobless-claims-522) |
| 12-23 22:30 | 미국 | 근원 내구재수주 (MoM)  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/core-durable-goods-orders-59) |
| 12-23 22:30 | 미국 | 근원 개인소비지출물가  (3분기) | [Investing.com](https://kr.investing.com/economic-calendar/core-pce-prices-1548) |
| 12-23 22:30 | 미국 | 내구재 수주 (MoM)  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/durable-goods-orders-86) |
| 12-23 22:30 | 미국 | GDP 물가지수 (QoQ)  (3분기) | [Investing.com](https://kr.investing.com/economic-calendar/gdp-price-index-343) |
| 12-23 22:30 | 미국 | 개인소비지출 물가지수 (MoM)  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/pce-price-index-904) |
| 12-23 22:30 | 미국 | 개인소비지출 물가 지수 (YoY)  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/pce-price-index-906) |
| 12-23 22:30 | 미국 | 개인지출 (MoM)  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/personal-spending-235) |
| 12-24 00:00 | 미국 | 신규 주택판매  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/new-home-sales-222) |
| 12-24 00:00 | 미국 | 신규 주택판매 (MoM)  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/new-home-sales-896) |
| 12-24 00:30 | 미국 | 원유재고 | [Investing.com](https://kr.investing.com/economic-calendar/eia-crude-oil-inventories-75) |
| 12-24 00:30 | 미국 | 쿠싱 원유 재고 | [Investing.com](https://kr.investing.com/economic-calendar/eia-weekly-cushing-oil-inventories-1657) |
| 12-24 01:30 | 미국 | 애틀랜타 연방준비은행의 GDPnow  (4분기) | [Investing.com](https://kr.investing.com/economic-calendar/atlanta-fed-gdpnow-2260) |
| 12-24 03:00 | 미국 | 5년물 TIPS 국채 입찰 | [Investing.com](https://kr.investing.com/economic-calendar/5-year-tip-auction-1037) |
| 12-24 03:00 | 미국 | 베이커 휴즈 굴착장비수 | [Investing.com](https://kr.investing.com/economic-calendar/baker-hughes-u.s.-rig-count-1652) |
| 12-24 22:30 | 미국 | 신규 실업수당청구건수 | [Investing.com](https://kr.investing.com/economic-calendar/initial-jobless-claims-294) |
| 12-30 08:00 | 한국 | 한국 소매판매 (MoM)  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/south-korean-retail-sales-474) |
| 12-31 08:00 | 한국 | 한국 소비자물가지수 (YoY)  (12월) | [Investing.com](https://kr.investing.com/economic-calendar/south-korean-cpi-467) |
| 12-31 08:00 | 한국 | 한국 소비자물가지수 (MoM)  (12월) | [Investing.com](https://kr.investing.com/economic-calendar/south-korean-cpi-744) |

총 102건 확보 · 시간대 교차검사 True · 실패 출처 0개 · 수집 제한 도달 False.
일정은 변경될 수 있으며 공식기관 전체 일정을 모두 수집한 것은 아닙니다.

일정 조회 시각: 2026-12-20 12:53 KST. 표에는 최대 30건을 표시하고 전체 응답은 별도로 보존합니다.

### 기업 실적 발표 예정 (Upcoming Earnings)

Nasdaq의 추정 일정입니다. 오늘부터 14일 뒤까지 미국 동부시간(ET) 기준입니다. 하루 최대 2개 종목을 시가총액 순으로 표시합니다. EPS는 발표 전 시장 예상치입니다.

| 예정일(ET) | 종목 | 발표 구분(ET) | 예상 EPS | 출처 |
|---|---|---|---:|---|
| 2026-12-18 | Carnival Corporation Ltd. (CCL) | 미정 | $0.23 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-18 | Darden Restaurants, Inc. (DRI) | 미정 | $2.26 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-21 | High Templar Tech Limited (HTT) | 미정 | — | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-21 | Apartment Investment and Management Company (AIV) | 미정 | — | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-22 | BHP Group Limited (BHP) | 미정 | — | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-22 | Paychex, Inc. (PAYX) | 장 시작 전 | $1.29 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-23 | newcleo plc (NWCL) | 미정 | — | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-23 | CN Healthy Food Tech Group Corp. (UCFI) | 미정 | — | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-24 | Hub Group, Inc. (HUBG) | 미정 | $0.26 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-24 | Achieve Life Sciences, Inc. (QUIT) | 미정 | ($0.17) | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-28 | Ennis, Inc. (EBF) | 미정 | — | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-28 | enGene Therapeutics Inc. (ENGN) | 미정 | ($0.48) | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-30 | Taylor Devices, Inc. (TAYD) | 미정 | $0.88 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-30 | North European Oil Royality Trust (NRT) | 미정 | — | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |

일정 74건 확보 · 표에 14건 표시.

일정 조회 시각 2026-12-20 12:53 KST. 당일 일정은 이미 발표됐을 수 있습니다.

## 그밖의 주요 이슈 탐색

시간창 안의 RSS 제목을 주제별로 최대 2건씩 표시합니다. 제목 분류이며 본문 검증·인과 판단은 아닙니다.

**수출통제·입법**
- 12-19 02:03 [엔비디아, AI 클라우드 하위 고객까지 심사 요구…수출통제 강화](https://www.yna.co.kr/view/AKR20261219001500072) (연합뉴스)
- 12-19 01:17 [Nvidia asks neocloud providers to report export control violations - Cryptonews.net](https://news.google.com/rss/articles/CBMiWEFVX3lxTE9oTFkzbzFoWHdHSjlUTHJSMzNicHNnZE5YTkxUQ3QydWFUUTB3QnV4QXB6MDZfVlc0NEtHaXJiSGJWaUNKdk5iN3h6TXRHVE5BV0JXaWE1dXg?oc=5) (Cryptonews.net)

**실적·주가 반응**
- 12-18 18:40 [Micron posts record quarterly earnings, but shares tumble in after-hours trading - 헤럴드경제](https://news.google.com/rss/articles/CBMiV0FVX3lxTE1pZC12eVROUjZja3NZLWU1dXNsNWNxb0xiUnZCWkRob0hxSnZNbS11bmp1aUduX3g0VWg2UWlCVFh0YWdfaEdKMlR6N0E5MUN0MnFudmZFQQ?oc=5) (헤럴드경제)
- 12-18 13:15 [Micron Earnings Beat Estimates, Shares Fall 8% After Hours - Gotrade](https://news.google.com/rss/articles/CBMilAFBVV95cUxOMEFfdFFEVnVCUHkxTXQwWC1nZXJhZlV3aVdETlYtUG1CQXpENkw2ellKUTg2Mk1PQkFlUlRkVDlOOE12VzRQcTZVcVdDRktmb1B1VXlkRXczMXUzRzY3aUtlM1I4UGpyX0FYOUUxanNiN1NRQko1cUdKR1pBTDNzanRvVndIZVZicnFidUtwczJNTVBl?oc=5) (Gotrade)

**AI 투자·신용 위험**
- 12-19 00:28 [Meta earnings live updates: AI spending, ad revenue and s... - London School of Business and Research (LSBR)](https://news.google.com/rss/articles/CBMimAFBVV95cUxORmlzQXV0b0UwTjZzbzR6WHlsRldnT1RIMmNITWNXTm0zZjNhQlNSUHhBTzB1RXV0NUtIZFdlZ3EtYTljeW1aS1pnT3FOdW5rUW4wbjdTNVItaXppX1ZkMkVuYmJleXp3SXdjcDZFQjJPMy0xM00xSWJlMTdIZG9VNm1hYTFSVGpBRUd0cGdCNnhXcEVtWkx1dw?oc=5) (London School of Business and Research (LSBR))
- 12-18 22:48 [Accenture Reveals Surprising Shift in Corporate AI Spending - TradingView](https://news.google.com/rss/articles/CBMiuwFBVV95cUxQNjNKTmNacnpUVUVVaWdrNTNaaHdiLUlEbkxHMVdaY0dmVXU1VGg2eUg0UFE1c0RGcEFJbmIzcjNYbDdudDZDamg3cVNYR0RoeUJFWWgtU1p3SDF4c2F2NkJQMlZHc3lWWEVNZmFhdXVDVUhtSi1zNS1hOURZa3c4Q2djckMzS1VlTVFsLXJldnIyOXFSSHFYbW9Hd3pCeFhmQVEyVWxiVjU0aGRMUUZWR29nV0VlaHNkYkJR?oc=5) (TradingView)

**미국 국채 시황**
- 12-19 06:34 [U.S. Treasury Yields Little Changed, European Bond Yields Fall - WSJ](https://news.google.com/rss/articles/CBMiqwFBVV95cUxOeXZyY1k5YnZLQkNYX0dsU0hkbTg4amlWQTFGbWtrSm1SeTlKbzF2T2FvNThHVFk1RVZOb045ZC16RFkxVGd4UmswaDcxQUZYdHliQUtQenRGYzU0SXQzX1dQN1phSUtwallSVHV2Y2NCQlplVlB5VVdHeTJ0ZUtwX0p0N3kteW5VRXMzS0gtZnZsanlqMV9rTllwMVBBeFNjVG1mRUY4VG9ucTA?oc=5) (WSJ)
- 12-18 21:09 [U.S. Treasury Yields Little Changed, 10-Year Yield Holds Below 5% - TradingView](https://news.google.com/rss/articles/CBMiwwFBVV95cUxNTWpyVS0zVDhFc1JndG8wcm1Qa2dvLWI0cFNoLU9XX2xoZFJsUGhvNjVKOWVkeG5Wc1JmV28ybXdzNVpjeTdqU3hLN25WQ2dvRjhENzBQS0VoZW9ZdzVaTU9Yem4yRUVYZW96dFpaTlZTdG5PMG05bUYyWUI4OHY5ZGkxWGhBd195UjZ6WjMzWlBOcXpVMmJ1S0tKdWZpX3FOZ2M4QzBHbFBtTWZZN1BTM3RZTXJtVUZ0OXlhcmg3MlYtck0?oc=5) (TradingView)

**국제유가 마감**
- 12-19 06:30 [국제유가, 이틀간 급등 뒤 혼조 마감…브렌트유 0.40%↑·WTI 0.32%↓ - 뉴스1](https://news.google.com/rss/articles/CBMiZ0FVX3lxTE5NcVFlNXh1TmprdTdmd1RCYXp3WWpBWXdsbFhubzVtNG1TVkRERTBEZlR1MktUdlNldGlRdDhGakR3VnlNLUNBWHd1Wk90VUl6ZXV4OGpxbndOUkxyVEZDb0l1Sk9WZm8?oc=5) (뉴스1)
- 12-19 05:51 [국제유가, 이틀간 급등세 진정되며 혼조…브렌트유 90달러](https://www.yna.co.kr/view/AKR20261219007200072) (연합뉴스)

**중앙은행·물가·고용**
- 12-19 05:49 [Fed Vote on Bank Rules Shows Trump’s Influence](https://www.nytimes.com/2026/12/18/business/fed-bank-rules-trump-influence.html) (www.nytimes.com)
- 12-19 04:54 [New York Fed President Williams says AI-driven inflation likely will require higher interest rates](https://www.cnbc.com/2026/12/18/fed-williams-ai-inflation-interest-rates.html) (www.cnbc.com)

**정책·관세**
- 12-19 06:37 [Democrats’ First 100-Hour To-Do List: Medicaid, Iran and Tariffs - The New York Times](https://news.google.com/rss/articles/CBMigwFBVV95cUxPYmVvdkROczNYaW45dDJmNkd1Q3dsT3BTTGJQTnNQY3l1MDVudG5JcHMyT1NBVTVxYjh5amNEN2h5bkFXUEtRc1ViMlU2NDcxNks2NG9hRnBQNk01TVFtaDEyM1BTWE5kRnF4QmJ1blROZTRYc1RSTmFheDNvbGluM19pQQ?oc=5) (The New York Times)
- 12-19 06:11 [Supreme Court invalidates most of Trump's tariffs - ABC News - Breaking News, Latest News and Videos](https://news.google.com/rss/articles/CBMikgFBVV95cUxNTTZyamI3Uks3N20wbnpWemxhQTh5NG9UODJyVHFXUE5KTGFmMWlYSVZpUW9Eb2JnUmFjU1RJMWYzOW5pX0l3UXlPdWpaaEJqOUNmU1pQa2dNQUtvUjhwQVdweno2bU9kbTVNams1SmhqY1FrZklQU3BTTnF1S0VJd2RMNTZ1VmJVamt0SUdYem9JZ9IBlwFBVV95cUxNa0dWUktjN181VDcyUThKWGIzLTU1VnBsdlhOb3p6NmJMWHpodDh0c2M1WHA2SHZKdTRSQmhNbUxXZW13RllnbS01cktCOWhYY19MZXJtR2w2WnVfZjBYVGRDQ2pnM2NLTGwtZnZOZGlpc3FNM3ZQSWdETHNMQzg3a3hWMTdnV25FQzkyMDlOVkoyR3l6SkZF?oc=5) (ABC News - Breaking News, Latest News and Videos)

**주요 기업 실적·AI**
- 12-19 06:25 [마이크론, 사상 최대 실적에도 장중 11%↓…메모리주 약세](https://www.yna.co.kr/view/AKR20261219010300009) (www.yna.co.kr)
- 12-19 06:05 [Nvidia's New Compliance Rules Require AI Cloud Providers to Trace "Customers' Customers," Some Chip Shipments May Be Delayed - BigGo Finance](https://news.google.com/rss/articles/CBMidkFVX3lxTFB0dnJXcjlkdGpWTlhIRUVqNUdneUhZWHEwQnRzOXFSMVl5a1p4aS16UWw3UWsyaXo0WXNFakw2dThRVHlVdl82aTNBMlRUTlZZdE1hSFV6ZzdwZ1J5aE1BS1RsaTNNUUd3cGJ6NE9qeEZEb1JQLVE?oc=5) (BigGo Finance)

**반도체**
- 12-19 06:05 [Nvidia's New Compliance Rules Require AI Cloud Providers to Trace "Customers' Customers," Some Chip Shipments May Be Delayed - BigGo Finance](https://news.google.com/rss/articles/CBMidkFVX3lxTFB0dnJXcjlkdGpWTlhIRUVqNUdneUhZWHEwQnRzOXFSMVl5a1p4aS16UWw3UWsyaXo0WXNFakw2dThRVHlVdl82aTNBMlRUTlZZdE1hSFV6ZzdwZ1J5aE1BS1RsaTNNUUd3cGJ6NE9qeEZEb1JQLVE?oc=5) (BigGo Finance)
- 12-19 03:08 [Nvidia reportedly takes ‘know your customer’ a customer further - Digg](https://news.google.com/rss/articles/CBMiREFVX3lxTE5ySXozcTFfU3BYRVQyRUZtWHNGYXBKN1JTNENvRTVHOGNiUFI1MFBuNHpWakJfanpycUJqalBWMkljRUND?oc=5) (Digg)

**바이오**
- 12-18 16:32 [[마감시황] 힘빠진 반도체에 코스피 약보합...조선·건설·바이오 강세 마감](https://www.hankyung.com/article/202612189220i) (www.hankyung.com)
- 12-18 16:00 [[특징주] 비만치료제 기술이전 기대감?…관련 제약·바이오주 강세 마감(종합)](https://www.yna.co.kr/view/AKR20261218074951008) (www.yna.co.kr)

**로봇**
- 12-18 19:38 [DI동일 "계열사 디아이로보틱스 주식 27억원에 추가취득"](https://www.yna.co.kr/view/AKR20261218164800008) (www.yna.co.kr)
- 12-18 17:28 [로봇주 된 현대모비스, 기아 시총 턱밑 추격](https://www.hankyung.com/article/2026121894701) (www.hankyung.com)

**화장품**
- 12-18 10:53 [오른 반도체 팔고, 내린 로봇·화장품 샀다…초고수의 역발상 투자](https://www.hankyung.com/article/202612188355i) (www.hankyung.com)

**이차전지**
- 12-19 05:06 [North Dakota approves battery storage, wind farm, grid upgrade for data center - North Dakota Monitor](https://news.google.com/rss/articles/CBMiuwFBVV95cUxOdVJ0QmhGb2F3N2ZXMGtjd1BucExxMWNVNkFRZHZpN0xnNERvVjQwLTY0YldXUjJoVHJsM2hGc0pYTTRVU21JQXFKMTVzRHRwSVp6OUg3SUZ2MzdEMEdvMzBKdjJFZ1A1eWhsS2p6MjJtN2wwZzRtRUdjc0oxWEVyMXRUYi1Ec0c5Q21ZT295S040N1lqY2t5OWJSbU0tdHY1WlhhbHRzRWtkXzZvT3J0ZDhXSUUyUHZCOUtR?oc=5) (North Dakota Monitor)

**지정학·원자재**
- 12-19 06:30 [국제유가, 이틀간 급등 뒤 혼조 마감…브렌트유 0.40%↑·WTI 0.32%↓ - 뉴스1](https://news.google.com/rss/articles/CBMiZ0FVX3lxTE5NcVFlNXh1TmprdTdmd1RCYXp3WWpBWXdsbFhubzVtNG1TVkRERTBEZlR1MktUdlNldGlRdDhGakR3VnlNLUNBWHd1Wk90VUl6ZXV4OGpxbndOUkxyVEZDb0l1Sk9WZm8?oc=5) (뉴스1)
- 12-19 06:26 [The Tug of War Between A.I. and Interest Rates in Your 401(k)](https://www.nytimes.com/2026/12/18/business/ai-interest-rates-stock-market-2027.html) (www.nytimes.com)

**금융 불안**
- 12-19 06:05 [Rising Prices for Computing Power and Creditor Losses: The NYT Assesses the Risks Posed by CoreWeave's Problems - Oninvest](https://news.google.com/rss/articles/CBMi2gFBVV95cUxNTFY1UFJnY0xJdlhTZU1sRklyUEJnR1Z4MXh0QVVOUTMzVFVjSWkxR1R5MnhBTXZJNHB0SG1pd250c2Mxai1rVXhsOEd1dzZBZjgyZTFYZG94N084ZEV0NnBoaUdEc3Y1YnBHc1NmUE0zNDF1Ylhub3ZVVjY2eThrS3BOVGhuZlBvUTJFcTU5ZGpmMWlObmxlLVg1M3BVbVNxdkdNMUZyZUo2VW9FYUJYZ1ltbFdXN1NCTmEyNGp1VEdUZ0pOcjgwUURnUFMzQkVQR25Ua0ZCdW9HUQ?oc=5) (Oninvest)
- 12-19 05:04 [Members Keep Swiping: 6.2% Credit, 7.1% Debit Growth in November - CUTimes](https://news.google.com/rss/articles/CBMilAFBVV95cUxPejVkdGNycFZ6U3lxanZKR0NtbTE0LUNZeDhYSVlVam81REs3ZWJqVUlkdE1ZTnFxVnMwakpzbmVFRmVpdUk5eDQwUzdqTGs5cWtKcmU3VXd3T1FlcnJlZGd1STBxbFlPX3lMODM0N2MxN0FIU01qbS1JdVJGTUxNZnBSWGFHaHlZVUxIcWtuLVdUcE4x?oc=5) (CUTimes)

**지수 마감**
- 12-19 06:31 [Stocks Gain To Close out the Week \| Markets P.M. for Dec. 18 - WSJ](https://news.google.com/rss/articles/CBMigwFBVV95cUxNSHY5ZEI3UGdVTm9HWnJrY3NnZE5ldmxHdUV0UWx3aWQtdW1XX1VrNDVNcWdMcEd4UllOVzJYdkgxYkN3OUtUcy1IX2Z2bmM5aEJaVUVDRHJMbDhybXhHa1F6WGV0M3VfR0QtNXhsNkZuQWxCRkEtYWoxMlI0UUE3LUpXMA?oc=5) (WSJ)

**기업 실적**
- 12-18 13:15 [Micron Earnings Beat Estimates, Shares Fall 8% After Hours - Gotrade](https://news.google.com/rss/articles/CBMilAFBVV95cUxOMEFfdFFEVnVCUHkxTXQwWC1nZXJhZlV3aVdETlYtUG1CQXpENkw2ellKUTg2Mk1PQkFlUlRkVDlOOE12VzRQcTZVcVdDRktmb1B1VXlkRXczMXUzRzY3aUtlM1I4UGpyX0FYOUUxanNiN1NRQko1cUdKR1pBTDNzanRvVndIZVZicnFidUtwczJNTVBl?oc=5) (Gotrade)

**소비·유통**
- 12-19 06:40 [East Texas lawmaker speaks on bill to allow retail sales of raw milk products - KLTV.com](https://news.google.com/rss/articles/CBMinAFBVV95cUxPR2s2a0Q0SU1OQ0NCOUxROG5Lb0JXTzBmdGQybENRb296SW5xNGllQ1RrQl81VWhtZEY3MEJjd0lFN1VYalBuQnAzWDJyUGxBN1pRZEd6bjRyOWxwUEtUUFEtVWc3bnl4ZEdadjdhb2VpaGMzQ2c4dFY3T09TMEY0WFhyQTU4NXJ3U2lXdnRPcWtLejBzUFFGamhRLUzSAbABQVVfeXFMT2lNQ0c2bDN4WWNWSlQ4eVVJYnFybEJOWW5iRS0wNjJEclNjZDl0UVBmVmZkNjRNT21DMHVNdkxWZHRvdzl3dHVhRW5vbzNMRlhFY1pXMl9FRF9KOWVUdEtUd2h0R2VaNXJSdmR2YUdKaFVtampsc2E1aTFrNFRXVTBRWjZFX0htMm1uR0dWT01KY2tfM2t1XzgzSzNwVHJtS2NlUUQ2YjBYYjNGRE9PWks?oc=5) (KLTV.com)

**미국 국채금리**
- 12-19 06:38 [US Equity Indexes Jump as Big-Tech Software Helps Outweigh Higher Treasury Yields, Stronger Dollar - marketscreener.com](https://news.google.com/rss/articles/CBMi5AFBVV95cUxOTi0yTnF2OE5Tekg5OS1tNU9rSDlfNV9JQjh2M3hoNTFJUkhlRC1LaHd2amwwRGF4ZlV1MTBORjd1OGI2bXZ5NkM0NmdWTTdJX3FST3FIVzQ1RE16R2htYmtPazFhLU1FejA5dnZ0SU5RVldTbUZ1N3dmSDVCakJ4bTJEN3RQMmg5N09NbkhVaUZZczZFcW5WRms4Qy1QODd3Tjh4aEVyNUE0VHRPdTNQcGsyNVlacjlWQmx6eXJDRkpfdy0zMUh0UWdjMGlNYzNac3VIdjBGYzhObGxfZWI5WFp0UGg?oc=5) (marketscreener.com)

**기업 인수·합병**
- 12-19 02:51 [MNBS Acquisition (MNBS US) — Earnings Calls, Decks & Events - Smartkarma](https://news.google.com/rss/articles/CBMigwFBVV95cUxQQ0tFNno1UHBqRGtscEtXbWUtM2VHelJIZ0taY3AyaE05cGppdy03akJXRXZxVGdZa3JxRVBzUlRFRjZfN1dpdWM1RjR2OHJYOXFWeXB6bFFjMnB1VEJSOWl3MXRObnpQcGpZemhBWlhmMm5UMFNRb3RFUVVZMmFRR2dfUQ?oc=5) (Smartkarma)

**은행 건전성**
- 12-18 23:50 [Franklin National Bank’s Rise From Banking Pioneer to America’s Biggest Bank Failure - NewsBreak: Local News & Alerts](https://news.google.com/rss/articles/CBMi3gFBVV95cUxNWDYwTGk3bndOdEVxUWc0elRBUFJGeEFhSDRVQ3NYdWE2bERQMjgwX09LanNrcGo2MXVyZ3AtODZ4ZkpiSXFMRG5McE9sU1RGeG5JcDdTZmpzNmQyRkJwcVNxeS1tQWxETGJPOXdkQ05EdERray1iTXNNbFJwQ3NZaTJCS3FaMXlSZjRTWkl2NTRsNzdEd1NtUjJ5VUExTlVRcXlwZGFkblRyWEtJTGpYUlkzdzRVNDlWcTFhNkNQNjgtOUFoQkxXeFdqRHJVaWY3MlU0MmwwUHl2dmxHQUE?oc=5) (NewsBreak: Local News & Alerts)


## 수집 범위와 누락

- 24시간 창 안의 기사·공식 발표 후보: 502개. 주요 이슈 후보 4건, 짧게 볼 소식 후보 1건.
- 시간창 밖에서 제외한 RSS 항목: 837개. 수집 실패 피드: 0개.
- 원문 근거를 대조한 주요 이슈 요약: 4건. 근거 검사 제외 기록: 0개.
- 원문 대조로 보완한 주요 이슈: 4건.
- 선택 기사 중 본문 확보: 5개.
- RSS는 최신 일부 기사만 제공합니다. Google News 검색 결과도 전체 기사를 보장하지 않습니다.
- 제목만 확보한 기사는 제목으로 표시합니다. 지금 다시 조회한 기사는 당시 마감 시각 뒤에 수정됐거나, 검색 서비스가 마감 뒤에야 목록에 반영했을 수 있습니다.
- 추가 자료는 위 항목별 수집 상태와 시간 확인 여부를 따릅니다.

- SEC EDGAR 제출 목록 조회: HTTP 403.

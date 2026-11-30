# 2026-11-29 미국 시장 점검(당일 종가 자료 없음) — 자동 브리핑

- 정보 마감: **2026-11-30 07:00 KST**
- 실제 수집·생성: 2026-11-30 07:00 KST
- 실행 성격: 이번 실행의 RSS·본문 스냅샷을 게시·수정 시각으로 필터링한 자동 브리핑입니다.
- 한국어는 원문 문장을 선택해 그대로 표시합니다. 영어 번역은 숫자·부호·비교기간 검사와 로컬 모델 재검토를 거칩니다. 보도의 사실성이나 인과관계를 입증한 것은 아닙니다.

> **2026-11-30 국채금리 정정** 최초 발행본의 11월 25일 FRED 관측치를 11월 27일 미 재무부 관측치로 교체했습니다. 재무부 원본의 갱신 시각은 11월 29일 10:01 KST로 이 호의 정보 마감 전입니다.

## 미국 시장 한눈에 보기

- **직전 확인 세션 등락률 (2026-11-27)** S&P 500 +1.60%, 나스닥 종합 +2.31%, 다우존스 +1.18%, 필라델피아 반도체 +4.69%
- **연방기금 목표금리 상단** 4.00% (2026-11-29, 2026-11-28 대비 +0bp). [FRED](https://fred.stlouisfed.org/series/DFEDTARU)
- **미국 3년물** 4.72% (2026-11-27, 2026-11-25 대비 +8bp). [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve&field_tdr_date_value_month=202611)
- **미국 10년물** 4.94% (2026-11-27, 2026-11-25 대비 +9bp). [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve&field_tdr_date_value_month=202611)
- **10년물 − 3년물** +22bp (2026-11-27 동일 관측일).

### 지표 해설

금융 어댑터가 시장 지표와 함께 읽을 설명을 골랐습니다.

- **기준금리와 장기금리** 연준은 연방기금금리의 목표 범위를 정합니다. 장기금리에는 향후 통화정책과 경제에 대한 시장 기대가 반영되므로 두 금리는 같은 방향이나 폭으로 움직일 필요가 없습니다. [출처](https://www.federalreserve.gov/monetarypolicy/monetary-policy-what-are-its-goals-how-does-it-work.htm)
- **3년물과 10년물의 차이** 두 금리의 차이는 같은 날 만기별로 시장에서 형성된 금리 수준을 비교한 값입니다. 어느 쪽 금리가 움직였는지는 각각의 직전 관측치와 대조해야 알 수 있습니다. [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve&field_tdr_date_value_month=202611)

## 시장 데이터

수치는 Python으로 정리했습니다. 보조 제공자의 현재 역사 데이터이며 수정 전 자료·당시 이용 가능 시각을 보증하지 않습니다.

| 지표 | 관측일 | 값 | 직전 관측 대비 | 출처 |
|---|---|---:|---:|---|
| S&P 500 | 2026-11-27 | 7,297.49 points | +1.60% | [Yahoo Finance](https://finance.yahoo.com/quote/%5EGSPC/history/) |
| 나스닥 종합 | 2026-11-27 | 24,129.50 points | +2.31% | [Yahoo Finance](https://finance.yahoo.com/quote/%5EIXIC/history/) |
| 다우존스 | 2026-11-27 | 50,774.94 points | +1.18% | [Yahoo Finance](https://finance.yahoo.com/quote/%5EDJI/history/) |
| 필라델피아 반도체 | 2026-11-27 | 9,186.71 points | +4.69% | [Yahoo Finance](https://finance.yahoo.com/quote/%5ESOX/history/) |
| 달러인덱스 | 2026-11-27 | 104.01 points | +0.33% | [Yahoo Finance](https://finance.yahoo.com/quote/DX-Y.NYB/history/) |
| 원/달러 | 2026-11-27 | 1,343.53 KRW/USD | +0.04% | [Yahoo Finance](https://finance.yahoo.com/quote/KRW%3DX/history/) |
| 미국 2년물 | 2026-11-27 | 4.69 % | +8bp (2026-11-25) | [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve&field_tdr_date_value_month=202611) |
| 미국 3년물 | 2026-11-27 | 4.72 % | +8bp (2026-11-25) | [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve&field_tdr_date_value_month=202611) |
| 미국 10년물 | 2026-11-27 | 4.94 % | +9bp (2026-11-25) | [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve&field_tdr_date_value_month=202611) |
| 미국 30년물 | 2026-11-27 | 5.33 % | +9bp (2026-11-25) | [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve&field_tdr_date_value_month=202611) |
| 연방기금 목표금리 상단 | 2026-11-29 | 4.00 % | +0bp (2026-11-28) | [FRED](https://fred.stlouisfed.org/series/DFEDTARU) |

원/달러·달러인덱스는 마감시각 이후 값의 유입을 피하려고 완료된 UTC 일봉만 사용합니다. 관측일이 오래될 수 있습니다.
미 재무부와 FRED의 금리는 관측일과 원본 갱신 시각을 별도로 확인합니다. [참고만]은 페이지 갱신이 마감 이후라 당시 이용 가능성을 확인할 수 없는 값입니다.

- 미 재무부 국채금리 원본 갱신: 2026-11-29 10:01 KST
- 연방기금 목표금리 상단 공식 페이지 갱신: 2026-11-29 22:01 KST
## 뉴스

### 1. [경제 뉴스 — news.sbs.co.kr](https://news.sbs.co.kr/news/endPage.do?news_id=N1008869017&plink=RSSLINK&cooper=RSSREADER)

news.sbs.co.kr · 게시 11-30 06:26 KST · 기사 본문 수집·문장 발췌

본문 수정: 11-30 06:26 KST

**원문에서 선택한 문장:** 엿새 전 경영 일선에 깜짝 복귀한 젠슨 황 엔비디아 최고경영자가 이번 주 미국 의회 검증대에 잇따라 오릅니다.

### 2. [경제 뉴스 — news.sbs.co.kr](https://news.sbs.co.kr/news/endPage.do?news_id=N1008868627&plink=RSSLINK&cooper=RSSREADER)

news.sbs.co.kr · 게시 11-29 12:15 KST · 기사 본문 수집·문장 발췌

본문 수정: 11-29 12:15 KST

**원문에서 선택한 문장:** 미국 연방의회가 이번 주 젠슨 황 엔비디아 최고경영자(CEO)를 불러 청문회를 엽니다.

## 앞으로의 경제 발표 일정

향후 14일 미국·한국 일정입니다. 모두 한국 시간(KST)이며 발표된 실제 수치는 이 표에 사용하지 않습니다.
Investing.com 일정과 BEA 공식 일정을 함께 확인합니다. 별점 2~3 일정 및 BEA를 우선 표시합니다.
현재 조회한 일정이므로 과거 정보 마감 당시의 예정일과 일치한다고 보증할 수 없습니다.

| 예정 시각(KST) | 국가 | 발표 | 출처 |
|---|---|---|---|
| 11-30 08:00 | 한국 | 한국 소매판매 (MoM)  (10월) | [Investing.com](https://kr.investing.com/economic-calendar/south-korean-retail-sales-474) |
| 11-30 08:00 | 한국 | 한국 산업생산 (YoY)  (10월) | [Investing.com](https://kr.investing.com/economic-calendar/south-korean-industrial-production-472) |
| 11-30 08:00 | 한국 | 한국 산업생산 (MoM)  (10월) | [Investing.com](https://kr.investing.com/economic-calendar/south-korean-industrial-production-746) |
| 11-30 23:45 | 미국 | 시카고 구매관리자지수  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/chicago-pmi-38) |
| 12-01 05:30 | 미국 | CFTC 원유 투기적 순포지션 | [Investing.com](https://kr.investing.com/economic-calendar/cftc-crude-oil-speculative-positions-1653) |
| 12-01 23:45 | 미국 | 제조업 구매관리자지수  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/manufacturing-pmi-829) |
| 12-02 00:00 | 미국 | ISM 제조업구매자지수  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/ism-manufacturing-pmi-173) |
| 12-02 00:00 | 미국 | 미국 노동부 JOLTS (구인, 이직 보고서)  (10월) | [Investing.com](https://kr.investing.com/economic-calendar/jolts-job-openings-1057) |
| 12-02 08:00 | 한국 | 한국 소비자물가지수 (YoY)  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/south-korean-cpi-467) |
| 12-02 08:00 | 한국 | 한국 소비자물가지수 (MoM)  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/south-korean-cpi-744) |
| 12-02 22:15 | 미국 | ADP 비농업부문 고용 변화  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/adp-nonfarm-employment-change-1) |
| 12-02 22:30 | 미국 | GDP by County and Personal Income by County, 2025 | [BEA 공식 일정](https://www.bea.gov/news/schedule) |
| 12-03 00:30 | 미국 | 원유재고 | [Investing.com](https://kr.investing.com/economic-calendar/eia-crude-oil-inventories-75) |
| 12-03 22:30 | 미국 | 신규 실업수당청구건수 | [Investing.com](https://kr.investing.com/economic-calendar/initial-jobless-claims-294) |
| 12-03 23:45 | 미국 | 서비스 구매관리자지수  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/services-pmi-1062) |
| 12-04 00:00 | 미국 | ISM 비제조업구매자지수  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/ism-non-manufacturing-pmi-176) |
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
| 12-10 22:30 | 미국 | Real Personal Consumption Expenditures by State and Real Personal Income by State, 2025 | [BEA 공식 일정](https://www.bea.gov/news/schedule) |

총 132건 확보 · 시간대 교차검사 True · 실패 출처 0개 · 수집 제한 도달 False.
일정은 변경될 수 있으며 공식기관 전체 일정을 모두 수집한 것은 아닙니다.

일정 조회 시각: 2026-11-30 07:00 KST. 표에는 최대 30건을 표시하고 전체 응답은 별도로 보존합니다.

### 기업 실적 발표 예정 (Upcoming Earnings)

Nasdaq의 추정 일정입니다. 오늘부터 14일 뒤까지 미국 동부시간(ET) 기준입니다. 하루 최대 2개 종목을 시가총액 순으로 표시합니다. EPS는 발표 전 시장 예상치입니다.

| 예정일(ET) | 종목 | 발표 구분(ET) | 예상 EPS | 출처 |
|---|---|---|---:|---|
| 2026-11-30 | Rubrik, Inc. (RBRK) | 장 마감 후 | ($0.38) | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-11-30 | Chagee Holdings Limited (CHA) | 장 시작 전 | $0.33 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-01 | BHP Group Limited (BHP) | 미정 | — | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-01 | Marvell Technology, Inc. (MRVL) | 장 마감 후 | $0.79 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-02 | Salesforce, Inc. (CRM) | 장 마감 후 | $2.41 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-02 | Bank Of Montreal (BMO) | 장 시작 전 | $2.69 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-03 | Royal Bank Of Canada (RY) | 장 시작 전 | $2.94 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-03 | Toronto Dominion Bank (The) (TD) | 장 시작 전 | $1.76 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-04 | KNOT Offshore Partners LP (KNOP) | 장 시작 전 | $0.06 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-04 | Toro Corp. (TORO) | 미정 | — | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-07 | Toll Brothers, Inc. (TOL) | 장 마감 후 | $4.89 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-07 | Oil-Dri Corporation Of America (ODC) | 장 마감 후 | — | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-08 | Synopsys, Inc. (SNPS) | 장 마감 후 | $3.09 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-08 | AutoZone, Inc. (AZO) | 장 시작 전 | $35.98 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-09 | Broadcom Inc. (AVGO) | 장 마감 후 | $3.45 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-09 | Adobe Inc. (ADBE) | 장 마감 후 | $5.11 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-10 | Costco Wholesale Corporation (COST) | 장 마감 후 | $4.89 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-10 | Ciena Corporation (CIEN) | 장 시작 전 | $1.77 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-11 | Johnson Outdoors Inc. (JOUT) | 장 시작 전 | ($0.74) | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-11 | Perma-Pipe International Holdings, Inc. (PPIH) | 미정 | — | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |

일정 242건 확보 · 표에 20건 표시.

일정 조회 시각 2026-11-30 07:00 KST. 당일 일정은 이미 발표됐을 수 있습니다.

## 그밖의 주요 이슈 탐색

시간창 안의 RSS 제목을 주제별로 최대 2건씩 표시합니다. 제목 분류이며 본문 검증·인과 판단은 아닙니다.

**중앙은행·물가·고용**
- 11-30 05:46 [Inflation has eased, but tariffs continue to impact everyday goods, expert weighs in - WUSA9](https://news.google.com/rss/articles/CBMi7AFBVV95cUxNOWlCU0FnLW9nWGVlMkJTcnUwUFRadnR0N3Zwbl9ZbnZGbkRsRDR0Z2szRFgtcEVUWTBhRFl6Y2g3c1Y5Nk1vdEd3TDhuZWFWb0JacEtPbEdfaDhQWVd0SmxjQWtveEJ2SEcxQ3JzeFhoeWl0M3pfUVlJWnM0dHRad1BnX2dyYkxjWFg2MWFEQnRPZWxoTzc1QTNyN2VrYjN0NjhBUWstT3JXaUpsd05maGxTejBuelZjd1h3MjBuMmRuWFlaeWZMR0JrdTRJR2taTk10TGhnWEdlLXkxaWk3WGNNTVotY2F0V1hjdw?oc=5) (WUSA9)
- 11-30 05:38 [HOLIDAY RUSH: RETAIL SALES UP DESPITE INFLATION (430pET) - Local 3 News](https://news.google.com/rss/articles/CBMi3wFBVV95cUxNd3Y2Z19IUWVhWGRpd3E1Y0lGYWNtVWowc3pHc2ZtZjlXc0Z5ZlZ2Y1pNRXFjblRBbU9KRmVteEpnTW1zaFJWNlVhMjRwN014TFNkZ3lQSGZpNlJobEVJV3RHUm9LOUp3OFphdXp5VDhQN1Q0WEFTanhPa3h1M1hwRHZhSTNGZDVMbDZMMmFmUVJ5WU82Tko1SFRELXAwQy1YVmMyNk56ME42NmdMeFhKd1c2ZE5TNm1XOWR6LXY0UWE3NnhsLUQ1eHJLRVBwajhzbzMzTFZtcEpGdWNxbkJB?oc=5) (Local 3 News)

**정책·관세**
- 11-30 05:46 [Inflation has eased, but tariffs continue to impact everyday goods, expert weighs in - WUSA9](https://news.google.com/rss/articles/CBMi7AFBVV95cUxNOWlCU0FnLW9nWGVlMkJTcnUwUFRadnR0N3Zwbl9ZbnZGbkRsRDR0Z2szRFgtcEVUWTBhRFl6Y2g3c1Y5Nk1vdEd3TDhuZWFWb0JacEtPbEdfaDhQWVd0SmxjQWtveEJ2SEcxQ3JzeFhoeWl0M3pfUVlJWnM0dHRad1BnX2dyYkxjWFg2MWFEQnRPZWxoTzc1QTNyN2VrYjN0NjhBUWstT3JXaUpsd05maGxTejBuelZjd1h3MjBuMmRuWFlaeWZMR0JrdTRJR2taTk10TGhnWEdlLXkxaWk3WGNNTVotY2F0V1hjdw?oc=5) (WUSA9)
- 11-30 05:39 [Can the Tariffs, Not the Competition - Substack](https://news.google.com/rss/articles/CBMihgFBVV95cUxORjR2NU0xYXcxa1NlX1hHUHB3TEF3OHVJdk5qcXpEblBxUmtFTjB1RGJiLTF1TzQwU3hMZjh2RkZVTE5jY0E5TzdWQTFyY3ZmOTBKenJsX1ZmNE42WG9TVnh6UTljVDlyRkhqeHI3bFdmUHpETVU4OGl6V096OExwSno4Mm1WQQ?oc=5) (Substack)

**주요 기업 실적·AI**
- 11-30 06:37 [Why Friday's market rally, which even lifted Nvidia, looks like a turning point](https://www.cnbc.com/investingclub/2026/11/29/jim-cramer-why-fridays-market-rally-which-even-lifted-nvidia-looks-like-a-turning-point.html) (www.cnbc.com)
- 11-30 06:25 [NIO Stock Climbs Ahead of Earnings: Will Results Support the Move? - Benzinga](https://news.google.com/rss/articles/CBMivgFBVV95cUxNbU1uNXU0SU1WWFRoaFZwWVZWckNkY3JqTS0xYnp0V3IxYkRjY3VZOUZ4UUpLdDBjZTA1ODhrcWxrRUhZQVd4WlR5NGxTazV5UlBpRlZUME5ZQXhVV0Z5aTVDU1ExMWRWbjRkT3pzZXViZm10VVBwM1dONTRFamxsSWNXMDZuZk9PVkluZFQxc0dPcFZ5ZnlsbE1OUldxcHJxR3JoSksyMFkzcUhnQ0pxWDRmN3ctcVNfMGZjTXdn?oc=5) (Benzinga)

**반도체**
- 11-30 06:37 [Why Friday's market rally, which even lifted Nvidia, looks like a turning point](https://www.cnbc.com/investingclub/2026/11/29/jim-cramer-why-fridays-market-rally-which-even-lifted-nvidia-looks-like-a-turning-point.html) (www.cnbc.com)
- 11-29 18:11 [美, 반도체 기술 中수출 통제…佛·네덜란드 '반대 공동전선'](https://www.hankyung.com/article/2026112972381) (www.hankyung.com)

**바이오**
- 11-29 17:35 [우주항공·바이오 '들썩'…코스닥150 ETF 뭉칫돈](https://www.hankyung.com/article/2026112972081) (www.hankyung.com)

**로봇**
- 해당 키워드로 확보한 기사가 없습니다.

**화장품**
- 11-29 15:00 [K-beauty’s global boom draws investors — but can the growth last?](https://www.cnbc.com/2026/11/29/k-beauty-south-korea-us-investors.html) (www.cnbc.com)

**이차전지**
- 해당 키워드로 확보한 기사가 없습니다.

**지정학·원자재**
- 11-30 06:45 [OPEC+ delays decision on 2027 oil production targets - Ticker News](https://news.google.com/rss/articles/CBMic0FVX3lxTFBOZ0NPNm1XUXZyRE1md0w5emNDNHI0ZDFYOTZHb0I1akhaMUNUZnc3ZGh0UERaOVdJSTdhRWpJZ0RZdVplUkZybzhtOFc0cjQydlNsa3dTSGJhbWJzRDE1cTVwS0UtVlFrZlE1cl9yeUQ4Vmc?oc=5) (Ticker News)
- 11-30 06:18 [Iran says third oil tanker caught fire after hitting mine in Strait of Hormuz - Anadolu Ajansı](https://news.google.com/rss/articles/CBMivwFBVV95cUxON3pja2ZfSVVpTnowWXdXSjNFc0J6Y1JsRUxOT0R1TWNsNHBPTEV6RGpoLUNLTDc4U2lkdVpvMmZWbFcxTHBVR2otaUJBdVRUV2h5LUtmY2tXTWotZXpnZHVmOXV6ckhjZm1OWWIxTlFNWTNrNE1OcmFjbmUxbHpHRzNQcjdRYk5xdFNVUTNLdFY2OWhuLTdjQXJKLXE3VEZESkdaYVp2a2VyS0tQVTV3bTlBR3RoNjA5czZhRzhtRQ?oc=5) (Anadolu Ajansı)

**금융 불안**
- 해당 키워드로 확보한 기사가 없습니다.

- 변동 점검: [나스닥 종합](https://finance.yahoo.com/quote/%5EIXIC/history/) 2026-11-27 +2.31% (초기 알림 기준 ±2%). 원인 설명을 자동으로 붙이지 않았습니다.
- 변동 점검: [필라델피아 반도체](https://finance.yahoo.com/quote/%5ESOX/history/) 2026-11-27 +4.69% (초기 알림 기준 ±2%). 원인 설명을 자동으로 붙이지 않았습니다.

## 수집 범위와 누락

- 24시간 창 안의 중복 제거 기사: 197개. 키워드로 선택한 기사: 2개.
- 시간창 밖에서 제외한 RSS 항목: 160개. 수집 실패 피드: 1개.
- 원문 문장 표시: 2개. 자동 번역 검토 통과: 0개. 번역 보류: 0개. 선택·번역 검사 제외 기록: 0개.
- 선택 기사 중 본문 확보: 2개.
- RSS는 최신 일부 기사만 제공합니다. Google News 검색 결과도 전체 기사를 보장하지 않습니다.
- 제목만 확보한 기사는 제목으로 표시합니다. 지금 다시 조회한 기사는 당시 마감 시각 뒤에 수정됐거나, 검색 서비스가 마감 뒤에야 목록에 반영했을 수 있습니다.
- 추가 자료는 위 항목별 수집 상태와 시간 확인 여부를 따릅니다.

실패 피드: https://news.google.com/rss/search

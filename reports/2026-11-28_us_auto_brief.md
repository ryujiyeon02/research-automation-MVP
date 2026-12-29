# 2026-11-28 미국 시장 점검(주말 휴장) — 자동 브리핑

- 정보 마감: **2026-11-29 07:00 KST**
- 실제 수집·생성: 2026-11-29 07:00 KST
- 실행 성격: 이번 실행의 RSS·본문 스냅샷을 게시·수정 시각으로 필터링한 자동 브리핑입니다.
- 한국어는 원문 문장을 선택해 그대로 표시합니다. 영어 번역은 숫자·부호·비교기간 검사와 로컬 모델 재검토를 거칩니다. 보도의 사실성이나 인과관계를 입증한 것은 아닙니다.
- 이 판은 최초 발행본을 바탕으로 정보 마감 전 공개 자료를 사후 대조했습니다. 수집 집계는 최초 실행 기준입니다.

## 미국 시장 한눈에 보기

11월 28일은 토요일 휴장입니다. 직전 11월 27일 조기 폐장 세션에서 대형 기술주와 반도체가 반등했습니다. CNBC의 블랙프라이데이 기사는 할인과 소비 여건을 다룬 기사입니다. 이후 집계된 판매액과는 구분합니다. [SBS 마감 보도](https://news.sbs.co.kr/news/endPage.do?news_id=N1008867662) · [NYSE 거래 일정](https://www.nyse.com/markets/hours-calendars)

저장된 시장 자료로 이 절을 2026-11-29 13:39 KST에 보강했습니다. 위 정보 마감 이후의 관측값을 추가하지 않았습니다.

- **직전 확인 세션 등락률 (2026-11-27)** S&P 500 +1.60%, 나스닥 종합 +2.31%, 다우존스 +1.18%, 필라델피아 반도체 +4.69%
- **연방기금 목표금리 상단** 4.00% (2026-11-28, 2026-11-27 대비 +0bp). [FRED](https://fred.stlouisfed.org/series/DFEDTARU)
- **미국 3년물** 4.64% (2026-11-25, 2026-11-24 대비 -3bp). [FRED](https://fred.stlouisfed.org/series/DGS3)
- **미국 10년물** 4.85% (2026-11-25, 2026-11-24 대비 -6bp). [FRED](https://fred.stlouisfed.org/series/DGS10)
- **10년물 − 3년물** +21bp (2026-11-25 동일 관측일).

### 지표 해설

금융 어댑터가 시장 지표와 함께 읽을 설명을 골랐습니다.

- **기준금리와 장기금리** 연준은 연방기금금리의 목표 범위를 정합니다. 장기금리에는 향후 통화정책과 경제에 대한 시장 기대가 반영되므로 두 금리는 같은 방향이나 폭으로 움직일 필요가 없습니다. [출처](https://www.federalreserve.gov/monetarypolicy/monetary-policy-what-are-its-goals-how-does-it-work.htm)
- **3년물과 10년물의 차이** 두 금리의 차이는 같은 날 만기별로 시장에서 형성된 금리 수준을 비교한 값입니다. 어느 쪽 금리가 움직였는지는 각각의 직전 관측치와 대조해야 알 수 있습니다. [출처](https://fred.stlouisfed.org/graph/?id=DGS10,DGS3)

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
| 미국 10년물 | 2026-11-25 | 4.85 % | — | [FRED](https://fred.stlouisfed.org/series/DGS10) |
| 미국 3년물 | 2026-11-25 | 4.64 % | — | [FRED](https://fred.stlouisfed.org/series/DGS3) |
| 연방기금 목표금리 상단 | 2026-11-28 | 4.00 % | — | [FRED](https://fred.stlouisfed.org/series/DFEDTARU) |

원/달러·달러인덱스는 마감시각 이후 값의 유입을 피하려고 완료된 UTC 일봉만 사용합니다. 관측일이 오래될 수 있습니다.
FRED 금리는 관측일과 페이지 갱신 시각을 별도로 확인합니다. [참고만]은 페이지 갱신이 마감 이후라 당시 이용 가능성을 확인할 수 없는 값입니다.

- 미국 10년물 공식 페이지 갱신: 2026-11-28 06:16 KST
- 미국 3년물 공식 페이지 갱신: 2026-11-28 06:16 KST
- 연방기금 목표금리 상단 공식 페이지 갱신: 2026-11-28 22:01 KST
## 뉴스

### 1. [경제 뉴스 — news.sbs.co.kr](https://news.sbs.co.kr/news/endPage.do?news_id=N1008867662&plink=RSSLINK&cooper=RSSREADER)

news.sbs.co.kr · 게시 11-28 09:44 KST · 기사 본문 수집·문장 발췌

본문 수정: 11-28 09:44 KST

**원문에서 선택한 문장:** 미국 뉴욕증시의 3대 주요 주가지수가 현지시간 27일 AI 투자에 대한 우려가 완화되면서 일제히 상승했습니다.

### 2. [경제 뉴스 — www.hankyung.com](https://www.hankyung.com/article/2026112857597)

www.hankyung.com · 게시 11-28 07:11 KST · 기사 본문 수집·문장 발췌

본문 수정: 11-28 07:11 KST

**원문에서 선택한 문장:** 27일(현지시간) 뉴욕증권거래소(NYSE)에서 나스닥종합지수는 전 거래일보다 543.70포인트(2.31%) 상승한 2만4129.50에 장을 마쳤다.

### 3. [경제 뉴스 — www.cnbc.com](https://www.cnbc.com/2026/11/27/black-friday-2026-inflation-value-deals.html)

www.cnbc.com · 게시 11-27 20:00 KST · 기사 본문 수집·문장 발췌

본문 수정: 11-28 07:00 KST · 기존 기사 중 시간창 안에 수정된 보도

**한국어 번역 초안(자동 검토 통과):** 거시경제 여건이 소비자의 지출 여력을 압박하고 있다.

> The macroeconomic environment has squeezed wallets.

## 앞으로의 경제 발표 일정

향후 14일 미국·한국 일정입니다. 모두 한국 시간(KST)이며 발표된 실제 수치는 이 표에 사용하지 않습니다.
Investing.com 일정과 BEA 공식 일정을 함께 확인합니다. 별점 2~3 일정 및 BEA를 우선 표시합니다.
현재 조회한 일정이므로 과거 정보 마감 당시의 예정일과 일치한다고 보증할 수 없습니다.

| 예정 시각(KST) | 국가 | 발표 | 출처 |
|---|---|---|---|
| 11-29 19:00 | 미국 | OPEC 회의 | [Investing.com](https://kr.investing.com/economic-calendar/opec-meeting-230) |
| 11-30 08:00 | 한국 | 한국 소매판매 (MoM)  (10월) | [Investing.com](https://kr.investing.com/economic-calendar/south-korean-retail-sales-474) |
| 11-30 08:00 | 한국 | 한국 산업생산 (YoY)  (10월) | [Investing.com](https://kr.investing.com/economic-calendar/south-korean-industrial-production-472) |
| 11-30 08:00 | 한국 | 한국 산업생산 (MoM)  (10월) | [Investing.com](https://kr.investing.com/economic-calendar/south-korean-industrial-production-746) |
| 11-30 23:45 | 미국 | 시카고 구매관리자지수  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/chicago-pmi-38) |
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

총 133건 확보 · 시간대 교차검사 True · 실패 출처 0개 · 수집 제한 도달 False.
일정은 변경될 수 있으며 공식기관 전체 일정을 모두 수집한 것은 아닙니다.

일정 조회 시각: 2026-11-29 07:00 KST. 표에는 최대 30건을 표시하고 전체 응답은 별도로 보존합니다.

## 그밖의 주요 이슈 탐색

시간창 안의 RSS 제목을 주제별로 최대 2건씩 표시합니다. 제목 분류이며 본문 검증·인과 판단은 아닙니다.

**중앙은행·물가·고용**
- 11-29 06:35 [After U.S. Stocks Surge 5.6% in a Single Week, Nonfarm Payrolls and Jensen Huang's Congressional Testimony Take Center Stage - finance.biggo.com](https://news.google.com/rss/articles/CBMidkFVX3lxTE11VTBvRWtXQldSZm5EVlAzdWNUY0VrTDE0NzE5ZjJfcnN6WUxucjcxM2xuWks1RFp1bEo4Wi1xTDJiaG83R1dISGlGd2ZpOWVxOEhuWWh0c0V5bnYzaUR6UDlxZ2JmYVFzNU9MTldOU19QYVlWMFE?oc=5) (finance.biggo.com)
- 11-29 06:09 [72% of Americans 55 and Older Answered a Basic Inflation Question Correctly, Unchanged Since 2021. Among Adults Under 35, It Rose From 34% to 44% - Yahoo Finance](https://news.google.com/rss/articles/CBMikgFBVV95cUxQMlNFOVhhWnFTMlE4SFhDVzFZTlFGS0ViTkdqdFlmdzRMQ0dRR3g2QkY0MDdFNVBWWnB0N2xHX2JPR0UwSzZFTXVrRVZIb1U5M1I2b0loQWViSmhqM1RSOVFlcFVtc01BcUdPQ0ZRbGRoLWp2bU1GWHFDckt2NE5GZXhEZVFpLXRMaGJ2VTlrLWZQZw?oc=5) (Yahoo Finance)

**정책·관세**
- 11-29 04:12 [Trump Just Proposed Another Round of Tariffs. Why the Timing Couldn't Be Worse for Wall Street. - The Motley Fool](https://news.google.com/rss/articles/CBMi0gFBVV95cUxNLVQxUXk5ZEw4dlJrRy03Qk43TEg3NGlyOHBVMEFlcUpaRE9VM1pCZklQTENBSGsyMGlEUUJOR1JYTmNZa21FLVVPckJNQXRXSDFYYm1yRU5OVHZHZmhtejc3WDBlOWtGX1pHSkxGMEVvaW1USFVjZ0g0cGpHYjZubzR1TWhaUG9EYnZ2cTVYVmFBZzJCLVlrbGZYNWhJOWFVMUkxTXhRY20yLS1wc2t6Q19HVDJLTWRPdjN2QTVwa3ZOQ1BuMkJxV3lMeVdrM0dzNFE?oc=5) (The Motley Fool)
- 11-29 03:50 [Tariffs, economy take a bite out of Small Business Saturday - The Detroit News](https://news.google.com/rss/articles/CBMi-gFBVV95cUxNQXIzV0tHMDgwbE85aDhEeE84Z25OeFBVUzBJZVlwUEVGdTVxUm1PMlltMF81SnJLZ2ZzaV9WazctOVdFTzlmc2VhS0FNdjhSZzUtcFBDeXljQzhoQXZwcm5lYzlndlFEdjVFLWkyQmlfUFJVTmdkYzlZc1loZnhRaTV4OHRTV1BJUkg4QW8yX0x5TFVKNVowQ2NVTFRFajBWWVdqUEltSWl3S3g5UDVqRDFteGE3R1ZLTFNCZHhWZGNHSGoycl92XzZISVhLMEFkQnZTNWoyejFSQkt2NC14LWhZM1J0UlBZZEkyMzN6bGZPMERzZWpfSDhn?oc=5) (The Detroit News)

**주요 기업 실적·AI**
- 11-29 05:11 [OPC Energy (TASE:OPCE) Stock May Trade At A Premium Despite Earnings Questions - Yahoo Finance](https://news.google.com/rss/articles/CBMilgFBVV95cUxNMjNZNzA3dHVuZElaY2VSXzZNelJ6WmthdjIxY1NuMjQ3MUVlcUljOFB4eml2bGNteC11SU43RUMybi1Jb1lFd0M5Z0RULXFkcDdtRkEtc3o4UlR3bUNOTnVYSjcwVE5WbnNOWHJwSm91WmRUVGY2R2JsZnVkQmZhWXc4LWlOZjgwcFJBX3BzMHRnN3F2MVE?oc=5) (Yahoo Finance)
- 11-29 04:11 [Does Seazen Group (SEHK:1030) Look Fairly Valued On Earnings? - Yahoo Finance](https://news.google.com/rss/articles/CBMilwFBVV95cUxOMC1odm5HcThFT0lyczZlOEJwX2hQTE9DeHlxTmdaR3JZSHFXR3hKZ2pjYzAtSTdJXy1leHFRU2Z4b3FEcld6aHo2Uko1cmlsUkk4Mlh5OFRuYnhxX09pQTlFdG5WbTN4bTRZMjBwY29OTXRNNDZEOXVrd2hNM3JYOUhTbmtacWlBMHNDSzYxSG5uRnZFZjJv?oc=5) (Yahoo Finance)

**반도체**
- 11-29 02:29 [Jensen Is Back: These 10 AI Stocks Are Riding Nvidia’s Rebound - Yahoo Finance](https://news.google.com/rss/articles/CBMikgFBVV95cUxNbDZBZGpzZjRlUjBiejNzazFTdEFqUmRxV0QtMW11MEdYampNcUs3QVYzOGN1RlZrNF9VbURDRUZuM05jdW4xXzVIS1IyS29QMU1ZTHZVcHJjLW9IMjZmYzhXRW1YeGhvam5nRkJkVlFZdmIzNXBuZWxrbWthOXVpQk5QT1RSMkNKUTlvREQtcHJRUQ?oc=5) (Yahoo Finance)
- 11-28 22:33 ['앨리스 황' 연관 중국 시설에서 "엔비디아 최첨단 칩 발견"](https://news.sbs.co.kr/news/endPage.do?news_id=N1008868012&plink=RSSLINK&cooper=RSSREADER) (news.sbs.co.kr)

**바이오**
- 11-29 03:09 [Our Pick Of The Best Australian Biotech Stocks In November 2026 - Yahoo Finance](https://news.google.com/rss/articles/CBMinAFBVV95cUxOR0RaUlo5Rzg3dWpTNEwxT2pCT093bHR3VnQzWFpTMVF1Rjh4dFVIeEhZeEZLYS1KLW45UEpSclJVbVUyN2dGYnViTUpHcU0ta2FyRHZ6RlotdE5LakFwbE4tMlFZSFZHYWMtbDdxd3VTbFIzWHdTUllSdXhrR3JjVnVFdFpQMk5hRDNLcU05NXlJSWF6RUMya1EwYko?oc=5) (Yahoo Finance)
- 11-28 07:00 [우주항공·바이오·로봇 ETF '고공행진'…개미는 지수 반등 베팅](https://www.hankyung.com/article/202611274926i) (www.hankyung.com)

**로봇**
- 11-28 15:00 [연기금이 727억 사들였다…AI 냉각·로봇으로 날아오른 이곳](https://www.hankyung.com/article/202611274928i) (www.hankyung.com)
- 11-28 07:00 [우주항공·바이오·로봇 ETF '고공행진'…개미는 지수 반등 베팅](https://www.hankyung.com/article/202611274926i) (www.hankyung.com)

**화장품**
- 해당 키워드로 확보한 기사가 없습니다.

**이차전지**
- 해당 키워드로 확보한 기사가 없습니다.

**지정학·원자재**
- 11-29 06:54 [Replay: Home - 2026 Oil Kings vs Hurricanes \| Nov 28 @ 12 PM - FloHockey](https://news.google.com/rss/articles/CBMijgFBVV95cUxPa2k1X014UTR0VGZkY09adWFVOHZJM2NQcXBmbkxpSnM4V1lmUEFrdWNibkpBNjdGNjZ3WE42T1o1VDRBQzhxSEsxb3FIcGZ5NFRBYXpWOFltYUpieGdVYjJfbUZSbUZ2N3RSOXQzRThFdmVLU3loVkxjbGlueUhTb1lxT2JaWHZmU0Y1ZWlB?oc=5) (FloHockey)
- 11-29 06:40 [(PHOTOS) Festival of Trees raises $100K for Special Olympics Wyoming - Oil City News](https://news.google.com/rss/articles/CBMitgFBVV95cUxOTF9JbUtTbkI4TGtOR2dJdlIzRHVucWdPT0VNb0lhODdoa3I5cW1ubGVRTENKTnl0TmJDZThWYUNrcTlNQnV0b0pYNjRPUE9NdjEtUDNQbFItVkd1VDFnenVVZVI5djNDNnZnLW10RGRpZDlvMWVmTlVHLTdIcWtnWTVNVk5zcWFCVmx5YTZzd0FmX2s5Z2d0NmNCUFFuN2syb2t4bjNfYTBzLUttRGdhbE9aRUVKZw?oc=5) (Oil City News)

**금융 불안**
- 11-28 23:34 [He fought the Education Department — and won back his student loan forgiveness credit. What other borrowers can learn](https://www.cnbc.com/2026/11/28/pslf-payment-count-errors-borrower-restored-credit.html) (www.cnbc.com)
- 11-28 14:26 [몇 달째 시위 이어지더니…S&P, 프랑스 신용등급전망 '부정적'](https://news.sbs.co.kr/news/endPage.do?news_id=N1008867863&plink=RSSLINK&cooper=RSSREADER) (news.sbs.co.kr)

- 변동 점검: [나스닥 종합](https://finance.yahoo.com/quote/%5EIXIC/history/) 2026-11-27 +2.31% (초기 알림 기준 ±2%). 원인 설명을 자동으로 붙이지 않았습니다.
- 변동 점검: [필라델피아 반도체](https://finance.yahoo.com/quote/%5ESOX/history/) 2026-11-27 +4.69% (초기 알림 기준 ±2%). 원인 설명을 자동으로 붙이지 않았습니다.

## 수집 범위와 누락

- 24시간 창 안의 중복 제거 기사: 168개. 키워드로 선택한 기사: 3개.
- 시간창 밖에서 제외한 RSS 항목: 184개. 수집 실패 피드: 0개.
- 원문 문장 표시: 2개. 자동 번역 검토 통과: 1개. 번역 보류: 0개. 선택·번역 검사 제외 기록: 0개.
- 선택 기사 중 본문 확보: 3개.
- RSS는 최신 일부 기사만 제공합니다. Google News 검색 결과도 전체 기사를 보장하지 않습니다.
- 제목만 확보한 기사를 본문 분석으로 표시하지 않았습니다. 과거 기사 수정·검색 색인 지연은 남은 한계입니다.
- 추가 자료는 위 항목별 수집 상태와 시간 확인 여부를 따릅니다.


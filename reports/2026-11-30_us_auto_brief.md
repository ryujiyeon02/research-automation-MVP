# 2026-11-30 미국 장 마감 — 사후 재현 시험본

- 정보 마감: **2026-12-01 07:00 KST**
- 실제 수집·생성: 2026-12-01 07:18 KST
- 실행 성격: 현재 조회한 과거 기사를 게시 시각으로 거른 **사후 재현**. 당시 저장된 원본으로 재생한 결과가 아닙니다.
- 한국어는 원문 문장을 선택해 그대로 표시합니다. 영어 번역은 숫자·부호·비교기간 검사와 로컬 모델 재검토를 거칩니다. 보도의 사실성이나 인과관계를 입증한 것은 아닙니다.

## 미국 시장 한눈에 보기

- **세션 등락률 (2026-11-30)** S&P 500 +0.65%, 나스닥 종합 +1.45%, 다우존스 +0.10%, 필라델피아 반도체 +2.74%
- **연방기금 목표금리 상단** 4.00% (2026-11-30, 2026-11-29 대비 +0bp). [FRED](https://fred.stlouisfed.org/series/DFEDTARU)
- **미국 2년물** 4.69% (2026-11-27, 2026-11-25 대비 +8bp). [FRED](https://fred.stlouisfed.org/series/DGS2)
- **미국 3년물** 4.72% (2026-11-27, 2026-11-25 대비 +8bp). [FRED](https://fred.stlouisfed.org/series/DGS3)
- **미국 10년물** 4.94% (2026-11-27, 2026-11-25 대비 +9bp). [FRED](https://fred.stlouisfed.org/series/DGS10)
- **미국 30년물** 5.33% (2026-11-27, 2026-11-25 대비 +9bp). [FRED](https://fred.stlouisfed.org/series/DGS30)
- **10년물 − 3년물** +22bp (2026-11-27 동일 관측일).

### 지표 해설

금융 어댑터가 시장 지표와 함께 읽을 설명을 골랐습니다.

- **기준금리와 장기금리** 연준은 연방기금금리의 목표 범위를 정합니다. 장기금리에는 향후 통화정책과 경제에 대한 시장 기대가 반영되므로 두 금리는 같은 방향이나 폭으로 움직일 필요가 없습니다. [출처](https://www.federalreserve.gov/monetarypolicy/monetary-policy-what-are-its-goals-how-does-it-work.htm)
- **3년물과 10년물의 차이** 두 금리의 차이는 같은 날 만기별로 시장에서 형성된 금리 수준을 비교한 값입니다. 어느 쪽 금리가 움직였는지는 각각의 직전 관측치와 대조해야 알 수 있습니다. [출처](https://fred.stlouisfed.org/graph/?id=DGS10,DGS3)

## 시장 데이터

수치는 Python으로 정리했습니다. 보조 제공자의 현재 역사 데이터이며 수정 전 자료·당시 이용 가능 시각을 보증하지 않습니다.

| 지표 | 관측일 | 값 | 직전 관측 대비 | 출처 |
|---|---|---:|---:|---|
| S&P 500 | 2026-11-30 | 7,344.73 points | +0.65% | [Yahoo Finance](https://finance.yahoo.com/quote/%5EGSPC/history/) |
| 나스닥 종합 | 2026-11-30 | 24,479.21 points | +1.45% | [Yahoo Finance](https://finance.yahoo.com/quote/%5EIXIC/history/) |
| 다우존스 | 2026-11-30 | 50,823.73 points | +0.10% | [Yahoo Finance](https://finance.yahoo.com/quote/%5EDJI/history/) |
| 필라델피아 반도체 | 2026-11-30 | 9,438.71 points | +2.74% | [Yahoo Finance](https://finance.yahoo.com/quote/%5ESOX/history/) |
| 달러인덱스 | 2026-11-27 | 104.01 points | +0.33% | [Yahoo Finance](https://finance.yahoo.com/quote/DX-Y.NYB/history/) |
| 원/달러 | 2026-11-27 | 1,343.53 KRW/USD | +0.04% | [Yahoo Finance](https://finance.yahoo.com/quote/KRW%3DX/history/) |
| 미국 10년물 | 2026-11-27 | 4.94 % | +9bp (2026-11-25) | [FRED](https://fred.stlouisfed.org/series/DGS10) |
| 미국 3년물 | 2026-11-27 | 4.72 % | +8bp (2026-11-25) | [FRED](https://fred.stlouisfed.org/series/DGS3) |
| 미국 2년물 | 2026-11-27 | 4.69 % | +8bp (2026-11-25) | [FRED](https://fred.stlouisfed.org/series/DGS2) |
| 미국 30년물 | 2026-11-27 | 5.33 % | +9bp (2026-11-25) | [FRED](https://fred.stlouisfed.org/series/DGS30) |
| 연방기금 목표금리 상단 | 2026-11-30 | 4.00 % | +0bp (2026-11-29) | [FRED](https://fred.stlouisfed.org/series/DFEDTARU) |

원/달러·달러인덱스는 마감시각 이후 값의 유입을 피하려고 완료된 UTC 일봉만 사용합니다. 관측일이 오래될 수 있습니다.
미 재무부·FRED 금리는 관측일과 원본 갱신 시각을 별도로 확인합니다. [참고만]은 페이지 갱신이 마감 이후라 당시 이용 가능성을 확인할 수 없는 값입니다.

- 미국 10년물 공식 페이지 갱신: 2026-12-01 06:17 KST
- 미국 3년물 공식 페이지 갱신: 2026-12-01 06:16 KST
- 미국 2년물 공식 페이지 갱신: 2026-12-01 06:16 KST
- 미국 30년물 공식 페이지 갱신: 2026-12-01 06:16 KST
- 연방기금 목표금리 상단 공식 페이지 갱신: 2026-11-30 22:01 KST
## 뉴스

### 1. [은행 건전성 — 24/7 Wall St.](https://news.google.com/rss/articles/CBMiwwFBVV95cUxNbklMd3RPRWN5OUNLUjQ4QV9TWUZ6ZlpySXczeldJdmprY0phVnhjWExoQUFLcGZnbVFWQnEtb05CdnNXQ0FhcGR2V2Q4aXl3Z1NTNndyeUdUTlVKS3RCZkJDMnlERUpXc2Ntc29NaWpYZzM1Zm9mSGl3N3h0T0xidkpTRWQ5TlhsMTd5QzJYY0ZrdHFtTlZEWGgzZ3FRakE1S0VoVVFRQlpZR196WjhKN1AzSTVMTTNTZ0hmdnZaNzgydkE?oc=5)

24/7 Wall St. · 게시 12-01 01:07 KST · 제목만 확보

**원문 문장(자동 번역 보류):** A $5.9 Billion Bank Failed on Black Friday, the Biggest U.S. Bank Failure Since 2024 - 24/7 Wall St.

### 2. [소비·유통 — 6abc Philadelphia](https://news.google.com/rss/articles/CBMimwFBVV95cUxOaE1uejdUQkVpRF81aGc1NWVsZlNVaGtST3o3OV9yUENqdzBwUlN5TmtXcEhESV9MVms2eXk5Z1NHWDZ5R1RONmdIWGhFNFVxQzB3ZlRJVWhJaGZTeGZGMHA1UjZSUVhzR1pPUHNhdkFqN0gxbGlPWGpOeEhxS3UtTElrdGduS1BiY1ZfNzBwNkExQ1B2cENPYmxYc9IBmwFBVV95cUxOaE1uejdUQkVpRF81aGc1NWVsZlNVaGtST3o3OV9yUENqdzBwUlN5TmtXcEhESV9MVms2eXk5Z1NHWDZ5R1RONmdIWGhFNFVxQzB3ZlRJVWhJaGZTeGZGMHA1UjZSUVhzR1pPUHNhdkFqN0gxbGlPWGpOeEhxS3UtTElrdGduS1BiY1ZfNzBwNkExQ1B2cENPYmxYcw?oc=5)

6abc Philadelphia · 게시 12-01 06:26 KST · 제목만 확보

**원문 문장(자동 번역 보류):** Cyber Monday expected to set record with $15 billion in online spending - 6abc Philadelphia

### 3. [기업 소송 — The Verge](https://news.google.com/rss/articles/CBMinwFBVV95cUxNWFg3eUpFZldnVXl0XzRhbFRSWVFKYVp5VV8zRWw0U0ViZGxpUzROUS1Gc2gyS2ZzcGJETTlIVVlDUUZqV2FyNU9SU3VwdzJ5djRFX2hvcE5ZS0pQTjhKZ3M3VEljZTZYS0lZSHpTeDRrZ1daYk43eUloTUN5dHhTcUZnQUxkY3VLV1Y5UzJ0REtzX1A4MTZpVHVhSWxxbTQ?oc=5)

The Verge · 게시 12-01 04:14 KST · 제목만 확보

**한국어 번역 초안(자동 검토 통과):** 오픈AI가 애플레가 상표 비밀 정보를 도난한 것으로 지목하며 반소송을 제기한다 - 테이버

> OpenAI countersues Apple for allegedly stealing trade secrets - The Verge

### 4. [지수 마감 — news.sbs.co.kr](https://news.sbs.co.kr/news/endPage.do?news_id=N1008870873&plink=RSSLINK&cooper=RSSREADER)

news.sbs.co.kr · 게시 12-01 01:59 KST · 기사 본문 수집·문장 발췌

본문 수정: 12-01 01:59 KST

**원문에서 선택한 문장:** 현지시간 30일 오전 9시 53분 기준 뉴욕증권거래소에서 다우존스30산업평균지수는 전장보다 147.90포인트(0.29%) 상승한 50,922.84를 기록했습니다.

## 앞으로의 경제 발표 일정

향후 14일 미국·한국 일정입니다. 모두 한국 시간(KST)이며 발표된 실제 수치는 이 표에 사용하지 않습니다.
Investing.com 일정과 BEA 공식 일정을 함께 확인합니다. 별점 2~3 일정 및 BEA를 우선 표시합니다.
현재 조회한 일정이므로 과거 정보 마감 당시의 예정일과 일치한다고 보증할 수 없습니다.

| 예정 시각(KST) | 국가 | 발표 | 출처 |
|---|---|---|---|
| 12-02 22:30 | 미국 | GDP by County and Personal Income by County, 2025 | [BEA 공식 일정](https://www.bea.gov/news/schedule) |
| 12-08 22:30 | 미국 | U.S. International Trade in Goods and Services, October 2026 | [BEA 공식 일정](https://www.bea.gov/news/schedule) |
| 12-10 22:30 | 미국 | Real Personal Consumption Expenditures by State and Real Personal Income by State, 2025 | [BEA 공식 일정](https://www.bea.gov/news/schedule) |

총 3건 확보 · 시간대 교차검사 False · 실패 출처 1개 · 수집 제한 도달 False.
일정은 변경될 수 있으며 공식기관 전체 일정을 모두 수집한 것은 아닙니다.

일정 조회 시각: 2026-12-01 07:17 KST. 표에는 최대 30건을 표시하고 전체 응답은 별도로 보존합니다.

### 기업 실적 발표 예정 (Upcoming Earnings)

Nasdaq의 추정 일정입니다. 오늘부터 14일 뒤까지 미국 동부시간(ET) 기준입니다. 하루 최대 2개 종목을 시가총액 순으로 표시합니다. EPS는 발표 전 시장 예상치입니다.

| 예정일(ET) | 종목 | 발표 구분(ET) | 예상 EPS | 출처 |
|---|---|---|---:|---|
| 2026-11-30 | Rubrik, Inc. (RBRK) | 장 마감 후 | ($0.38) | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-11-30 | Chagee Holdings Limited (CHA) | 장 시작 전 | $0.33 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-01 | BHP Group Limited (BHP) | 미정 | — | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-01 | Marvell Technology, Inc. (MRVL) | 장 마감 후 | $0.79 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-02 | Salesforce, Inc. (CRM) | 장 마감 후 | $2.41 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-02 | Bank Of Montreal (BMO) | 장 시작 전 | $2.66 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-03 | Royal Bank Of Canada (RY) | 장 시작 전 | $2.94 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-03 | Toronto Dominion Bank (The) (TD) | 장 시작 전 | $1.76 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-04 | KT Corporation (KT) | 미정 | — | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-04 | KNOT Offshore Partners LP (KNOP) | 장 시작 전 | $0.06 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
| 2026-12-07 | Toll Brothers, Inc. (TOL) | 장 마감 후 | $4.89 | [Nasdaq](https://www.nasdaq.com/market-activity/earnings) |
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

일정 262건 확보 · 표에 22건 표시.

일정 조회 시각 2026-12-01 07:17 KST. 당일 일정은 이미 발표됐을 수 있습니다.

## 그밖의 주요 이슈 탐색

시간창 안의 RSS 제목을 주제별로 최대 2건씩 표시합니다. 제목 분류이며 본문 검증·인과 판단은 아닙니다.

**중앙은행·물가·고용**
- 12-01 06:53 [Fed-hired consultant provides deeper look into Silicon Valley Bank's failure - marketscreener.com](https://news.google.com/rss/articles/CBMiyAFBVV95cUxPYmwxajVDd2ZBMTVTS2J2NzNlTnlFbG5qM0NlZ3h3WGgzX2JHQ0JHSld3UTNjQ3AwSkFJSWdNaEtUaTFhOUwydldVT2NNVTRCQ2pCUThqUHU0c2pnNXF2bGhtZVlwZWtyTHNkSVlGbVlGZjBzd1c3eXFyWVBCX1hMRnlxempHelJkTHZpVlNWbzkyVUI0RVFHTmNXbEZwRmx6RGpnbUhackJNdG9Oek9vSnNzX19QOU1zRXBoUXhoYnBodEFULUN6QQ?oc=5) (marketscreener.com)
- 12-01 06:11 [Cyber Monday sales to top $15 billion in US despite inflation woes, buoyed by new gadgets - Reuters](https://news.google.com/rss/articles/CBMi0gFBVV95cUxOeWhxMmNsbWJWSEh3UWZEWHFFckt6Vk55b3NmbzRsT21oZmFTMHdJeXFOSXlYVmJzaWYwcEdxUzNxMFg1T0U0ZGxTSDExQWhPTHR4Rm9ZRWVlZEpoSk9hTlU3QklNSVc1ckdwZmpjWjlNYTRVakcxSVUwaWlxVkM4dm9JLVloLXE2azlkNkFsN1FRdjRYSzliNkJWN0hIeWZLZnd1ZlNmTkdzcFJBbDdSajVYX2tPckR0TWtaTEx2aTZrZFFBWURVTENNNF8tT3M4UEE?oc=5) (Reuters)

**정책·관세**
- 12-01 06:32 [US to impose new tariffs of up to 20% on China and others, raising ag concerns - Farmers' Advance](https://news.google.com/rss/articles/CBMi2gFBVV95cUxPWnlMNnhwdEtZdHpmZUw2bkFHWTc3X3hfd3ZQYURTWWZfZjJ2dzFvbnduSDd2dXZQbkUwWHpxc3N5WU5lRG4zRUlaRVRrR2RMdzRrNnJRck9SNXFIRVhNR2dDbXdTQUlaWGk4MHFmVEdsaTk0bjVmUXN4cndOOGM5S0FpYXdsMmRic2dWS3lrLTVfdEdZeDNVWnYySWRDdms5SUdkN0FveFlUeFp0bGo1Wmk1YUhrZjdhbEdobVhrS2xuUkNhNnVGUmY1cFprUU1ta215U3JUdDVOQQ?oc=5) (Farmers' Advance)
- 12-01 06:30 ["로봇이 끌고 정책이 밀고"…'반토막 코스닥' 바닥론 고개 [분석+]](https://www.hankyung.com/article/2026113095616) (www.hankyung.com)

**주요 기업 실적·AI**
- 12-01 06:34 [Rubrik Stock: Rubrik Earnings, Revenue Top Estimates. Guidance Underwhelms. - Investor's Business Daily](https://news.google.com/rss/articles/CBMiiAFBVV95cUxPRTItQnc5U09TRWhUUUxiUTJEcV9BSHJTS3Q2d2h3ZEZ2VzZCbXJoNldMLUMzemljRmJDMVd6Vnpwblc1QVNKZjQxVVNJUU10di1Zd2YtV1oxWGhkNUlORnItTms5WGZ3RlNMZ2tpTzhTQUNrWEpvaUdFeWExeTRFMmpEMW1XdVZY?oc=5) (Investor's Business Daily)
- 12-01 06:30 [엔비디아, 中 우회수출 의혹 커지자…청문회 앞두고 '이 결단'](https://www.hankyung.com/article/2026120103887) (www.hankyung.com)

**반도체**
- 12-01 06:30 [엔비디아, 中 우회수출 의혹 커지자…청문회 앞두고 '이 결단'](https://www.hankyung.com/article/2026120103887) (www.hankyung.com)
- 12-01 06:30 ["트럼프, 엔비디아 1천억 원대 투자 얽혀"](https://news.sbs.co.kr/news/endPage.do?news_id=N1008870957&plink=RSSLINK&cooper=RSSREADER) (news.sbs.co.kr)

**바이오**
- 해당 키워드로 확보한 기사가 없습니다.

**로봇**
- 12-01 06:30 ["로봇이 끌고 정책이 밀고"…'반토막 코스닥' 바닥론 고개 [분석+]](https://www.hankyung.com/article/2026113095616) (www.hankyung.com)

**화장품**
- 12-01 02:58 [Cyber Monday deals 2026: Shop the best sales on smartphones, appliances, beauty products and more - ABC7 Bay Area](https://news.google.com/rss/articles/CBMiwAFBVV95cUxQUzdYQ0lQSFZ6R1JucXRJYWJJX0g5bVR3M3pBWk96Qjd2bDY1VTk2YzV2Q0wzWF9uZjVNUWVkdzloWlVRUmdPMFBWMjQzWVdJdXJzNHMxRnJ1eVRydVhua2R3eVR2ZXpGaTNJTFRWZDIxYzhTZ05PUFR3U0tWZUpCVTFidE9Ub2xMSVJsNThJbnhmOU9vNUxWMU5XUHg0b2t0eWwwQnRHcGpfWHE0Z3ZLZExDWUZ3VHA5UzB3aHllclHSAcABQVVfeXFMUFM3WENJUEhWekdSbnF0SWFiSV9IOW1UdzN6QVpPekI3dmw2NVU5NmM1dkNMM1hfbmY1TVFlZHc5aFpVUVJnTzBQVjI0M1lXSXVyczRzMUZydXlUcnVYbmtkd3lUdmV6RmkzSUxUVmQyMWM4U2dOT1BUd1NLVmVKQlUxYnRPVG9sTElSbDU4SW54ZjlPbzVMVjFOV1B4NG9rdHlsMEJ0R3BqX1hxNGd2S2RMQ1lGd1RwOVMwd2h5ZXJR?oc=5) (ABC7 Bay Area)

**이차전지**
- 해당 키워드로 확보한 기사가 없습니다.

**지정학·원자재**
- 12-01 06:48 [Recycle used cooking oil through the Gobble Grease Toss - WKYT](https://news.google.com/rss/articles/CBMijAFBVV95cUxPckdYWDdOUnc3Mm1VM19lR2ZBWHp0V0dnYmNKY0V2c1lCazRZODM3ZE5SMi0yblV5REozRTZQUWhDU0dYRnh5MDhLZnh1Z3FkVWpKQjNzN3Y5b0FXN0Rfd0J4d2NLdnhSYkpXSGo0TXMyLU1OMWw1QW9GVms1blgzQkQxOEdYdmRkS1hSQw?oc=5) (WKYT)
- 12-01 06:12 [Oil Settles Mixed as Traders Assess OPEC+ Decision, Supply Outlook - WSJ](https://news.google.com/rss/articles/CBMisAFBVV95cUxNTDkwTDlhRmxQbU5fV3VxeFlnR0NlTEQwWlVLQ204UWNYTFlMQmY3NFB6dmJCLXZ4NFZmVjFFaTB0cFZyaWJWUVRxdUwxaHJtQWM0TmQyUDRuS1duS1FvR0lpbjJscmJtNXNhbUhfTDBwcmRRRFJ6TU1UMXJseHlSWFBqZ0RrNXhGOWlaNFFPQnQtVkt4eG5MalBlV0FiX01lSlB3eE5XUllTbHNkYUdFLQ?oc=5) (WSJ)

**금융 불안**
- 12-01 04:39 [He fought the Education Department — and won back his student loan forgiveness credit. What other borrowers can learn](https://www.cnbc.com/2026/11/28/pslf-payment-count-errors-borrower-restored-credit.html) (www.cnbc.com)
- 12-01 03:13 [Bitcoin Faces Liquidity Risks as US Bank Failure and BOJ Rate Hike Loom - Coin Edition](https://news.google.com/rss/articles/CBMiswFBVV95cUxOTV9naXZlN0Z6NkxwSE1BVmVuNElDaGN1UHVLVGNOTWM2allEUW0waU9vSWtmRXN6QWV2TDJ1Nm1ocTdOLTl0UENmS2w5TklWMDJaSWVxZzlpSDVqS2VkckVrNkg5dG9RemdtdXZFNEdMQmNOTnBVcHRyWktIb0VHY1dqRUdUbWd3MG9xRGNqR3VUZk9ZSU8zNzBoNktpUUFlWmVkZzc5S2ZlSzRSSWhtMUVlSQ?oc=5) (Coin Edition)

**미 의회·규제**
- 12-01 06:43 [젠슨 황 청문회, 질문은 4명만…정보위는 뺐다](https://www.hankyung.com/article/2026120104047) (www.hankyung.com)

**소비·유통**
- 12-01 06:26 [Cyber Monday expected to set record with $15 billion in online spending - 6abc Philadelphia](https://news.google.com/rss/articles/CBMimwFBVV95cUxOaE1uejdUQkVpRF81aGc1NWVsZlNVaGtST3o3OV9yUENqdzBwUlN5TmtXcEhESV9MVms2eXk5Z1NHWDZ5R1RONmdIWGhFNFVxQzB3ZlRJVWhJaGZTeGZGMHA1UjZSUVhzR1pPUHNhdkFqN0gxbGlPWGpOeEhxS3UtTElrdGduS1BiY1ZfNzBwNkExQ1B2cENPYmxYc9IBmwFBVV95cUxOaE1uejdUQkVpRF81aGc1NWVsZlNVaGtST3o3OV9yUENqdzBwUlN5TmtXcEhESV9MVms2eXk5Z1NHWDZ5R1RONmdIWGhFNFVxQzB3ZlRJVWhJaGZTeGZGMHA1UjZSUVhzR1pPUHNhdkFqN0gxbGlPWGpOeEhxS3UtTElrdGduS1BiY1ZfNzBwNkExQ1B2cENPYmxYcw?oc=5) (6abc Philadelphia)

**지수 마감**
- 12-01 06:39 [U.S. Stocks Rise as AI Rebound Continues - WSJ](https://news.google.com/rss/articles/CBMiiwFBVV95cUxNMkhCVzE1TWtjbjJoR0VKYTlneTRreXNJcHhDVVpIZXFrRWhJRDNrdzlHUlBIZXNvZmVQUE9INENncEd4TWxjYlFwVlhmTDB0SUN5cVRDLUtpQ0pReHdaQTFTbURlMFZ0eEFhemFrVldxUnBRbmtFaEZPZG1sZ1MzWE5rTzV0UXJFLW9V?oc=5) (WSJ)

**은행 건전성**
- 12-01 06:53 [Fed-hired consultant provides deeper look into Silicon Valley Bank's failure - marketscreener.com](https://news.google.com/rss/articles/CBMiyAFBVV95cUxPYmwxajVDd2ZBMTVTS2J2NzNlTnlFbG5qM0NlZ3h3WGgzX2JHQ0JHSld3UTNjQ3AwSkFJSWdNaEtUaTFhOUwydldVT2NNVTRCQ2pCUThqUHU0c2pnNXF2bGhtZVlwZWtyTHNkSVlGbVlGZjBzd1c3eXFyWVBCX1hMRnlxempHelJkTHZpVlNWbzkyVUI0RVFHTmNXbEZwRmx6RGpnbUhackJNdG9Oek9vSnNzX19QOU1zRXBoUXhoYnBodEFULUN6QQ?oc=5) (marketscreener.com)

**기업 소송**
- 12-01 04:14 [OpenAI countersues Apple for allegedly stealing trade secrets - The Verge](https://news.google.com/rss/articles/CBMinwFBVV95cUxNWFg3eUpFZldnVXl0XzRhbFRSWVFKYVp5VV8zRWw0U0ViZGxpUzROUS1Gc2gyS2ZzcGJETTlIVVlDUUZqV2FyNU9SU3VwdzJ5djRFX2hvcE5ZS0pQTjhKZ3M3VEljZTZYS0lZSHpTeDRrZ1daYk43eUloTUN5dHhTcUZnQUxkY3VLV1Y5UzJ0REtzX1A4MTZpVHVhSWxxbTQ?oc=5) (The Verge)

**미국 국채금리**
- 12-01 03:29 [Update: Communication Services, Technology Help Lift US Equity Indexes While Treasury Yields Advance With Dollar - Moomoo](https://news.google.com/rss/articles/CBMiugFBVV95cUxNZEliRTV2YnBSZnJkdkducDMwaE5SOXo5SUw0NUdRVXJqeVJKVWIxNnhabXptUDkwTWtKNDhBWU5mbmtEM3pBZmozOVV6Ymx5d1pGTHJqenpqeVJtazgxR3dacEMtbl8tc3JjeHYweHlJZExEeWZTczQxT0VVTTRLYVFCQmJQYndGdFhiR2U5cFVmdE9jQU9DaDQtenhTWHJVRG9mODUtYnRmdzZ1YnBFVS1WV2ZEcGlmV0E?oc=5) (Moomoo)

**통신 인프라**
- 11-30 17:27 [스페이스X 美 이통시장 진출에 통신장비주 '들썩'](https://www.hankyung.com/article/2026113098071) (www.hankyung.com)

- 변동 점검: [필라델피아 반도체](https://finance.yahoo.com/quote/%5ESOX/history/) 2026-11-30 +2.74% (초기 알림 기준 ±2%). 원인 설명을 자동으로 붙이지 않았습니다.

## 수집 범위와 누락

- 24시간 창 안의 중복 제거 기사: 484개. 키워드로 선택한 기사: 4개.
- 시간창 밖에서 제외한 RSS 항목: 124개. 수집 실패 피드: 0개.
- 원문 문장 표시: 3개. 자동 번역 검토 통과: 1개. 번역 보류: 2개. 선택·번역 검사 제외 기록: 2개.
- 선택 기사 중 본문 확보: 1개.
- RSS는 최신 일부 기사만 제공합니다. Google News 검색 결과도 전체 기사를 보장하지 않습니다.
- 제목만 확보한 기사는 제목으로 표시합니다. 지금 다시 조회한 기사는 당시 마감 시각 뒤에 수정됐거나, 검색 서비스가 마감 뒤에야 목록에 반영했을 수 있습니다.
- 추가 자료는 위 항목별 수집 상태와 시간 확인 여부를 따릅니다.


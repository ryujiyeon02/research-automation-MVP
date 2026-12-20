# 2026-12-19 한국 시장 점검(주말 휴장) — 사후 재현 보완본

- 정보 마감: **2026-12-19 16:00 KST**
- 실제 수집·생성: 2026-12-20 12:58 KST
- 실행 성격: 현재 조회한 과거 기사를 게시 시각으로 거른 **사후 재현**. 당시 저장된 원본으로 재생한 결과가 아닙니다.
- 원래 예약 실행이 네트워크 연결 실패로 자료를 확보하지 못해 사후 재수집했습니다. 자료 수집·시세 계산은 Python, 이슈 선정과 요약은 Codex가 저장된 원문과 대조해 작성한 보완본입니다(로컬 모델 재실행 없음).

## 한눈에 보기

- **한국 증시** 주말 휴장. 시장 데이터 표에 직전 거래일의 관측일을 표시합니다.

## 주요 이슈

### 증시 이슈

#### 1. 마이크론 호실적과 국내 반도체 투자심리의 엇갈림

마이크론은 분기 매출 636억1300만 달러(전년 대비 +366%)를 발표했으며 다음 해 HBM 물량·가격 계약을 마쳤다고 밝혔다. 매경은 일부 시장 기대에 못 미친 가이던스와 중국 빅테크의 메모리 구매 물량 축소 요구 보도가 국내 업종 심리에 부담으로 작용할 수 있다고 전했다. **삼성전자**와 **SK하이닉스**의 전일 종가 등락률은 각각 -0.50%, +0.08%였다. 중국 고객의 실제 계약 변경 여부와 미국 장 반등의 국내 전달을 확인할 필요가 있다. [www.mk.co.kr](https://www.mk.co.kr/news/stock/12238026)

#### 2. 미국 기술주 반등, 다음 한국 거래일 변수

18일 미국 정규장에서 나스닥은 1.92%, S&P 500은 1.46%, 다우는 1.23% 상승했다. 연합뉴스는 반도체 갈등 완화 기대와 기술주 투자심리 회복을 배경으로 전했다. 앤트로픽은 21일 나스닥100 편입을 앞두고 12.78% 상승했다. 한국은 주말 휴장이므로 다음 정규장 반도체 및 AI 관련 종목의 반응을 확인한다. [www.yna.co.kr](https://www.yna.co.kr/view/AKR20261219008951072)

#### 3. F&F, 테일러메이드 우선매수권 미행사 결정

**F&F**는 18일 이사회에서 테일러메이드 우선매수권을 행사하지 않기로 결정했다고 공시했다. 기존 매각 계약의 거래 규모는 28억5000만 달러로 보도됐다. 한경은 **F&F**가 약 1조5000억원을 회수할 것으로 예상했다. 회수액은 매각 완료 후 확정될 수 있어 자금 활용계획과 재무구조 변화를 확인할 필요가 있다. [www.hankyung.com](https://www.hankyung.com/article/2026121895301)

#### 짧게 볼 소식

- [테슬라 의장 연임 반대한 국민연금 왜?](https://www.mk.co.kr/news/stock/12238029)

### 매크로 이슈

#### 1. 한국은행 본점 이전 논란 관련 BIS의 중앙은행 독립성 입장

BIS는 19일 연합뉴스 질의에 중앙은행의 독립성이 물가 안정과 화폐에 대한 신뢰를 지키는 제도적 기반이라는 일반 입장을 전달했다. 개별 국가나 지역에 대한 논평은 하지 않는다고 밝혔다. 한국은행 신현송 총재는 앞서 본점 이전 논의가 대외신인도에 미칠 수 있는 영향을 우려했다. 실제 이전 여부와 통화정책 운용 관련 제도 변화는 후속 발표에서 확인해야 한다. [www.mk.co.kr](https://www.mk.co.kr/news/politics/12238380)

### 시장 해석과 확인할 점

- **주말 시장 점검** 19일 한국 정규장은 휴장했다. 18일 코스피 -0.06%, 코스닥 +0.47%의 종가와 미국 증시 반등을 바탕으로 다음 거래일 외국인 수급, 반도체 및 원/달러 환율을 확인한다.
- **정책·산업 변수** 한국은행 관련 제도 논의와 미국의 반도체 수출통제 후속 조치, 중국 고객의 메모리 구매 계약 변경 여부를 구분해 추적한다.


## 시장 데이터

수치는 Python으로 정리했습니다. 보조 제공자의 현재 역사 데이터이며 수정 전 자료·당시 이용 가능 시각을 보증하지 않습니다.

| 지표 | 관측일 | 값 | 직전 관측 대비 | 출처 |
|---|---|---:|---:|---|
| 코스피 | 2026-12-18 | 5,150.48 points | -0.06% | [Yahoo Finance](https://finance.yahoo.com/quote/%5EKS11/history/) |
| 코스닥 | 2026-12-18 | 746.92 points | +0.47% | [Yahoo Finance](https://finance.yahoo.com/quote/%5EKQ11/history/) |
| 원/달러 | 2026-12-18 | 1,338.80 KRW/USD | -1.06% | [Yahoo Finance](https://finance.yahoo.com/quote/KRW%3DX/history/) |
| 미국 10년물 | 2026-12-18 | 4.98 % | -1bp (2026-12-17) | [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv) |
| 미국 3년물 | 2026-12-18 | 4.82 % | +1bp (2026-12-17) | [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv) |
| 미국 2년물 | 2026-12-18 | 4.81 % | +0bp (2026-12-17) | [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv) |
| 미국 5년물 | 2026-12-18 | 4.82 % | +0bp (2026-12-17) | [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv) |
| 미국 30년물 | 2026-12-18 | 5.37 % | -1bp (2026-12-17) | [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv) |
| 연방기금 목표금리 상단 **[참고만]** | 2026-12-19 | 4.25 % | +0bp (2026-12-18) | [FRED](https://fred.stlouisfed.org/series/DFEDTARU) |

- **5년물−2년물** +1bp (2026-12-18). [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv)
- **10년물−2년물** +17bp (2026-12-18). [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv)


원/달러·달러인덱스는 마감시각 이후 값의 유입을 피하려고 완료된 UTC 일봉만 사용합니다. 관측일이 오래될 수 있습니다.
미 재무부·FRED 금리는 관측일과 원본 갱신 시각을 별도로 확인합니다. [참고만]은 페이지 갱신이 마감 이후라 당시 이용 가능성을 확인할 수 없는 값입니다.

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

## 관심 업종 비교

반도체·바이오·로봇·화장품·이차전지의 비교용 ETF입니다. ETF 수익률은 업종 지수 자체의 수익률과 다릅니다.
전일 대비와 5거래일 대비는 정규장 수정종가로 계산합니다. 대표 종목은 업종별 4개의 지정 표본이며 시가총액 순위가 아닙니다.

| 업종 | 비교 ETF | 관측일 | 종가(원) | 전일 대비 | 5거래일 대비 |
|---|---|---|---:|---:|---:|
| 반도체 | [KODEX 반도체](https://www.samsungfund.com/upload/kodex/newsroom/20260427141121713.pdf) | 2026-12-18 | 91,800 | -1.08% | +7.57% |
| 바이오 | [KODEX 바이오](https://m.samsungfund.com/sheet/20261002/2ETF63_20260930.pdf) | 2026-12-18 | 8,200 | +2.89% | +7.89% |
| 로봇 | [KODEX 로봇액티브](https://m.samsungfund.com/sheet/20261002/2ETFH5_20260930.pdf) | 2026-12-18 | 28,580 | -0.80% | -0.38% |
| 화장품 | [TIGER 화장품](https://www.tigeretf.com/upload/etf/20240417082828002410.pdf) | 2026-12-18 | 3,820 | -1.80% | -1.29% |
| 이차전지 | [KODEX 2차전지산업](https://www.samsungfund.com/etf/product/view.do?id=2ETFB1) | 2026-12-18 | 13,200 | -0.38% | +3.61% |

### 업종 대표 종목

종목명이 굵으면 수집한 기사 제목이나 확보한 본문에 한 번 이상 등장했습니다.

| 업종 | 종목 | 관측일 | 종가(원) | 전일 대비 | 5거래일 대비 |
|---|---|---|---:|---:|---:|
| 반도체 | [**삼성전자**](https://finance.naver.com/item/main.naver?code=005930) | 2026-12-18 | 177,700 | -0.73% | +1.02% |
| 반도체 | [**SK하이닉스**](https://finance.naver.com/item/main.naver?code=000660) | 2026-12-18 | 1,224,000 | +0.00% | +5.06% |
| 반도체 | [**한미반도체**](https://finance.naver.com/item/main.naver?code=042700) | 2026-12-18 | 177,300 | -1.28% | +11.58% |
| 반도체 | [HPSP](https://finance.naver.com/item/main.naver?code=403870) | 2026-12-18 | 43,150 | -1.03% | +10.22% |
| 바이오 | [삼성바이오로직스](https://finance.naver.com/item/main.naver?code=207940) | 2026-12-18 | 1,381,000 | -1.71% | -4.56% |
| 바이오 | [셀트리온](https://finance.naver.com/item/main.naver?code=068270) | 2026-12-18 | 211,000 | -1.17% | -2.99% |
| 바이오 | [알테오젠](https://finance.naver.com/item/main.naver?code=196170) | 2026-12-18 | 183,900 | +3.43% | +9.01% |
| 바이오 | [에스티팜](https://finance.naver.com/item/main.naver?code=237690) | 2026-12-18 | 83,700 | +1.45% | +2.83% |
| 로봇 | [레인보우로보틱스](https://finance.naver.com/item/main.naver?code=277810) | 2026-12-18 | 532,000 | -3.62% | -3.45% |
| 로봇 | [로보티즈](https://finance.naver.com/item/main.naver?code=108490) | 2026-12-18 | 269,000 | -1.28% | -7.08% |
| 로봇 | [에스피지](https://finance.naver.com/item/main.naver?code=058610) | 2026-12-18 | 106,200 | -3.37% | -2.75% |
| 로봇 | [두산로보틱스](https://finance.naver.com/item/main.naver?code=454910) | 2026-12-18 | 56,200 | -0.35% | -3.93% |
| 화장품 | [아모레퍼시픽](https://finance.naver.com/item/main.naver?code=090430) | 2026-12-18 | 136,800 | -0.94% | -3.93% |
| 화장품 | [**코스맥스**](https://finance.naver.com/item/main.naver?code=192820) | 2026-12-18 | 348,500 | -1.13% | +2.65% |
| 화장품 | [한국콜마](https://finance.naver.com/item/main.naver?code=161890) | 2026-12-18 | 136,000 | -1.95% | -0.22% |
| 화장품 | [실리콘투](https://finance.naver.com/item/main.naver?code=257720) | 2026-12-18 | 29,500 | -2.48% | +3.33% |
| 이차전지 | [LG에너지솔루션](https://finance.naver.com/item/main.naver?code=373220) | 2026-12-18 | 351,500 | -1.95% | +6.52% |
| 이차전지 | [**삼성SDI**](https://finance.naver.com/item/main.naver?code=006400) | 2026-12-18 | 470,500 | -0.84% | +3.75% |
| 이차전지 | [에코프로비엠](https://finance.naver.com/item/main.naver?code=247540) | 2026-12-18 | 100,000 | +1.01% | +7.18% |
| 이차전지 | [에코프로](https://finance.naver.com/item/main.naver?code=086520) | 2026-12-18 | 72,000 | +0.14% | +2.86% |

### 급등 종목 점검

초기 기준은 전일 정규장 종가 대비 +10% 이상입니다. 지정 종목과 이번에 발견한 후보에서 요청 거래일 종가로 확인했습니다. 과거 시장 전체 급등 순위를 복원한 결과가 아닙니다.

- 이번에 가격을 확보한 후보 중 기준에 해당하는 종목이 없습니다.

**조회 시점 상승률 상위 목록** — 한투 API 조회 12-20 12:54 KST. 최소 거래량 10만 주 조건의 현재 응답이며 과거 정보 마감 시점의 순위로 사용하지 않습니다.

- 수집 실패 또는 키 미설정: failed. 지정 종목의 순위를 시장 전체 순위로 대체하지 않았습니다.

### 수집 뉴스의 주요 종목

정보창 내 기사에서 종목명을 찾았습니다. 종합 헤드라인·단순 행사와 의견 출처로 등장한 증권사는 집계에서 제외하고, 같은 기사에서는 한 번만 셉니다.

| 종목 | 기사 수 | 매체 수 | 예시 기사 |
|---|---:|---:|---|
| **현대차** | 16 | 12 | [로보틱스 프리미엄 사라진 현대차그룹… "상반기 방어, 하반기 피지컬 AI 공략"](https://www.hankyung.com/article/202612189145i) |
| **SK하이닉스** | 9 | 6 | [하이닉스에 꽂혔던 개미 변심…5조 넘게 몰린 '새 투자처' [이수의 ETF줌인]](https://www.hankyung.com/article/2026121883486) |
| **삼성전자** | 9 | 6 | [삼성전자, 1년 만에 연간 D램 매출 1위 탈환](https://www.thelec.kr/news/articleView.html?idxno=67094) |
| **진원생명과학** | 4 | 4 | [진원생명과학, 상폐 결정 효력정지 가처분 신청 - 팜이데일리](https://news.google.com/rss/articles/CBMihAFBVV95cUxQVkhHU1hxYTJqZlo2RWttbWVYUzY1aG9Hb3pIN2RqTjl1OVQ0aTc1czNPU1RQRW9lTlhxUkpJRGhLYmhEV09WZGZIQUpVa3hoUTN1SWo1cFM1aGVxeGt0MTRvYjVCaGdtNUQ0TVpaUDBfMXc1eThjR1hhRDJJTE9UU2tteFk?oc=5) |
| **상상인** | 3 | 3 | [상상인플러스저축은행 또 해킹…통장 비밀번호까지 유출](https://news.sbs.co.kr/news/endPage.do?news_id=N1008899797&plink=RSSLINK&cooper=RSSREADER) |
| **현대모비스** | 3 | 2 | [“현대모비스 40층 얼마만입니까”…시총 4.5% 소각소식에 급등](https://www.mk.co.kr/news/business/12238072) |
| **DI동일** | 3 | 1 | [DI동일 "미국 법인 주식 162억원어치 취득…지분율 9.7%"](https://www.yna.co.kr/view/AKR20261218164200008) |
| **카카오** | 3 | 1 | [뉴욕증시, AI 불안 완화에 사흘째 상승…나스닥 1.9%↑(종합)](https://www.yna.co.kr/view/AKR20261219008951072) |
| **삼성중공업** | 2 | 2 | [삼성중공업, 공정위 CP 등급 평가 AA 획득](https://www.thelec.kr/news/articleView.html?idxno=67090) |
| **한미반도체** | 2 | 2 | [한미반도체, 사회단체 12곳에 1.3억원 기부](https://www.thelec.kr/news/articleView.html?idxno=67091) |

가격 수집 상태: failed. 종목명 탐색 대상 3975개 · 종목 목록 실패 0건.

## 관심 종목 수급

메리츠 API 일별 순매수. 지정 업종 대표 종목과 동적으로 발견한 종목 23개입니다. 시장 전체 수급이 아닙니다.
원자료 백만원을 100으로 나누어 억원으로 표시합니다. +는 순매수, -는 순매도입니다.
수집 시점의 일별 자료이며 오후 4시 당시 공개되었던 값인지 보증하지 않습니다.

| 종목 | 기준일 | 개인(억원) | 외국인(억원) | 기관(억원) | 상태 |
|---|---|---:|---:|---:|---|
| **삼성전자** | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |
| **SK하이닉스** | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |
| **한미반도체** | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |
| HPSP | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 삼성바이오로직스 | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 셀트리온 | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 알테오젠 | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 에스티팜 | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 레인보우로보틱스 | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 로보티즈 | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 에스피지 | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 두산로보틱스 | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 아모레퍼시픽 | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |
| **코스맥스** | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 한국콜마 | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 실리콘투 | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |
| LG에너지솔루션 | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |
| **삼성SDI** | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 에코프로비엠 | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 에코프로 | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |
| **현대차** | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |
| **진원생명과학** | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |
| **상상인** | 2026-12-19 | 미확보 | 미확보 | 미확보 | not_yet_available |

수집 상태: no_observations. 빈 응답은 순매수 0으로 바꾸지 않습니다.

## 발표된 한국 기업 실적

브리핑 정보창 안에 접수 시각을 확인한 코스피·코스닥 영업실적 공시입니다.

정보창 안에 접수 시각까지 확인된 실적 공시가 없습니다.

## DART 공시 점검

5개 관심 업종의 대표 종목·뉴스 언급·상승률 상위 후보와 주요사항·증자·실적·계약 등의 제목을 선별했습니다.
접수 시각을 확인한 공시만 24시간 정보창에 포함합니다. 공시 제목은 자동 매매 판단이 아닙니다.

- 12-18 18:32 [디아이동일 — 타법인주식및출자증권취득결정(자율공시)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218801014) · 원문 내려받음
- 12-18 18:29 [디아이동일 — 타법인주식및출자증권취득결정(자율공시)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218801006) · 원문 내려받음
- 12-18 18:26 [티와이홀딩스 — [기재정정]단일판매ㆍ공급계약체결(자회사의 주요경영사항)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218801017) · 원문 내려받음
- 12-18 18:24 [태영건설 — [기재정정]단일판매ㆍ공급계약체결](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218801015) · 원문 내려받음
- 12-18 18:06 [동성제약 — [기재정정]단일판매ㆍ공급계약체결](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218800996) · 원문 내려받음
- 12-18 18:01 [비케이홀딩스 — 주요사항보고서(전환사채권발행결정)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218000480) · 제목·접수 시각 확인
- 12-18 17:55 [우리금융지주 — 주요사항보고서(상각형조건부자본증권발행결정)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218000489) · 제목·접수 시각 확인
- 12-18 17:55 [비케이홀딩스 — 주요사항보고서(유형자산양수결정)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218000483) · 제목·접수 시각 확인
- 12-18 17:52 [형지글로벌 — 주요사항보고서(감자결정)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218000459) · 제목·접수 시각 확인
- 12-18 17:51 [대동 — [기재정정]주요사항보고서(회생절차개시신청)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218000482) · 제목·접수 시각 확인
- 12-18 17:51 [에이치브이엠 — [기재정정]단일판매ㆍ공급계약체결](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218900926) · 제목·접수 시각 확인
- 12-18 17:51 [엣지파운드리 — [기재정정]주요사항보고서(전환사채권발행결정)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218000486) · 제목·접수 시각 확인
- 12-18 17:50 [넥사다이내믹스 — [기재정정]단일판매ㆍ공급계약체결](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218900953) · 제목·접수 시각 확인
- 12-18 17:50 [아이텍 — 주요사항보고서(유상증자결정)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218000469) · 제목·접수 시각 확인
- 12-18 17:50 [덕양에너젠 — 타법인주식및출자증권취득결정(종속회사의주요경영사항)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218900923) · 제목·접수 시각 확인

상태 collected. 접수 시각 미확인 참고 38건 · 수집 제한 도달 False · 오류 0건.
시간 미확인 공시(마감 전 자료로 사용하지 않음):
- [삼성전자 — 주식등의대량보유상황보고서(일반)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218000460)
- [셀트리온 — 임원ㆍ주요주주특정증권등소유상황보고서](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218000320)
- [셀트리온 — 임원ㆍ주요주주특정증권등소유상황보고서](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218000316)
- [프리티 — [기재정정]주요사항보고서(유상증자결정)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218000282)
- [코오롱글로벌 — [기재정정]단일판매ㆍ공급계약체결(자율공시)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218800602)

### 공시 본문 핵심 항목

중요·관심 공시 최대 5건에서 원문 표의 항목을 그대로 추출합니다. 원·백만원·비율·비교기간을 임의 변환하지 않습니다. 행 ID와 원문을 보존하며 주가 영향은 추론하지 않습니다.

**[디아이동일 — 타법인주식및출자증권취득결정(자율공시)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218801014)**
- 문서 내 단위 표기(각 항목에 적힌 단위가 우선): (단위 : 백만원)
- 1. 발행회사 \| 회사명 \| 디아이로보틱스 주식회사 (`20261218801014:20261218801014.xml:T1:R1`)
- 2. 취득내역 \| 취득주식수(주) \| 5,380,000 (`20261218801014:20261218801014.xml:T1:R5`)
- 취득금액(원) \| 2,690,000,000 (`20261218801014:20261218801014.xml:T1:R6`)
- 3. 취득후 소유주식수 및 지분비율 \| 소유주식수(주) \| 5,400,000 (`20261218801014:20261218801014.xml:T1:R10`)
- 지분비율(%) \| 90.00 (`20261218801014:20261218801014.xml:T1:R11`)
- 6. 취득예정일자 \| 2026-12-24 (`20261218801014:20261218801014.xml:T1:R14`)
- 긴 항목은 숫자·조건이 잘리지 않도록 본문 표시에 넣지 않고 원본 기록에 보존했습니다.

**[디아이동일 — 타법인주식및출자증권취득결정(자율공시)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218801006)**
- 문서 내 단위 표기(각 항목에 적힌 단위가 우선): (단위 : 백만원)
- 1. 발행회사 \| 회사명 \| Aniai, Inc. (`20261218801006:20261218801006.xml:T1:R1`)
- 2. 취득내역 \| 취득주식수(주) \| 826,531 (`20261218801006:20261218801006.xml:T1:R5`)
- 취득금액(원) \| 16,209,586,928 (`20261218801006:20261218801006.xml:T1:R6`)
- 3. 취득후 소유주식수 및 지분비율 \| 소유주식수(주) \| 826,531 (`20261218801006:20261218801006.xml:T1:R10`)
- 지분비율(%) \| 9.73 (`20261218801006:20261218801006.xml:T1:R11`)
- 6. 취득예정일자 \| 2026-12-22 (`20261218801006:20261218801006.xml:T1:R14`)

**[티와이홀딩스 — [기재정정]단일판매ㆍ공급계약체결(자회사의 주요경영사항)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218801017)**
- 정정 공시입니다. 아래 항목만으로 정정 전후의 차이가 모두 확인됐다고 판단하지 않습니다.
- 3. 정정사유 \| 계약금액 및 기간변경 (`20261218801017:20261218801017.xml:T2:R3`)
- 2. 계약내역 - 계약금액(원) - 매출액대비(%) \| 86,681,250,000 3.33 \| 101,479,050,000 3.90 (`20261218801017:20261218801017.xml:T2:R6`)
  열·비교 기준: 정정항목 \| 정정전 \| 정정후
- 5. 계약기간 - 종료일 \| 2030-04-07 \| 2030-06-23 (`20261218801017:20261218801017.xml:T2:R7`)
  열·비교 기준: 정정항목 \| 정정전 \| 정정후
- 9. 기타 투자판단과 관련한 중요사항 - 전체 계약금액 \| 192,625,000,000 \| 225,509,000,000 (`20261218801017:20261218801017.xml:T2:R8`)
  열·비교 기준: 정정항목 \| 정정전 \| 정정후
- 2. 계약내역 \| 계약금액(원) \| 101,479,050,000 (`20261218801017:20261218801017.xml:T5:R3`)
  열·비교 기준: 1. 판매ㆍ공급계약 구분 \| 공사수주
- 최근매출액(원) \| 2,605,096,732,189 (`20261218801017:20261218801017.xml:T5:R4`)
  열·비교 기준: 1. 판매ㆍ공급계약 구분 \| 공사수주

**[태영건설 — [기재정정]단일판매ㆍ공급계약체결](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218801015)**
- 정정 공시입니다. 아래 항목만으로 정정 전후의 차이가 모두 확인됐다고 판단하지 않습니다.
- 3. 정정사유 \| 계약금액 및 기간변경 (`20261218801015:20261218801015.xml:T2:R3`)
- 2. 계약내역 - 계약금액(원) - 매출액대비(%) \| 86,681,250,000 3.33 \| 101,479,050,000 3.90 (`20261218801015:20261218801015.xml:T2:R6`)
  열·비교 기준: 정정항목 \| 정정전 \| 정정후
- 5. 계약기간 - 종료일 \| 2030-04-07 \| 2030-06-23 (`20261218801015:20261218801015.xml:T2:R7`)
  열·비교 기준: 정정항목 \| 정정전 \| 정정후
- 9. 기타 투자판단과 관련한 중요사항 - 전체 계약금액 \| 192,625,000,000 \| 225,509,000,000 (`20261218801015:20261218801015.xml:T2:R8`)
  열·비교 기준: 정정항목 \| 정정전 \| 정정후
- 2. 계약내역 \| 계약금액(원) \| 101,479,050,000 (`20261218801015:20261218801015.xml:T4:R3`)
  열·비교 기준: 1. 판매ㆍ공급계약 구분 \| 공사수주
- 최근매출액(원) \| 2,605,096,732,189 (`20261218801015:20261218801015.xml:T4:R4`)
  열·비교 기준: 1. 판매ㆍ공급계약 구분 \| 공사수주

**[동성제약 — [기재정정]단일판매ㆍ공급계약체결](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261218800996)**
- 정정 공시입니다. 아래 항목만으로 정정 전후의 차이가 모두 확인됐다고 판단하지 않습니다.
- 3. 정정사유 \| 계약조건 변경 (`20261218800996:20261218800996.xml:T2:R3`)
- 2. 계약내역 \| 계약금액(원) \| 7,800,000,000 (`20261218800996:20261218800996.xml:T4:R3`)
  열·비교 기준: 1. 판매ㆍ공급계약 구분 \| 상품공급
- 최근매출액(원) \| 88,593,588,700 (`20261218800996:20261218800996.xml:T4:R4`)
  열·비교 기준: 1. 판매ㆍ공급계약 구분 \| 상품공급
- 매출액대비(%) \| 8.8 (`20261218800996:20261218800996.xml:T4:R5`)
  열·비교 기준: 1. 판매ㆍ공급계약 구분 \| 상품공급
- 3. 계약상대 \| 주식회사 예스에코 (`20261218800996:20261218800996.xml:T4:R7`)
  열·비교 기준: 1. 판매ㆍ공급계약 구분 \| 상품공급
- 4. 판매ㆍ공급지역 \| 대한민국 (`20261218800996:20261218800996.xml:T4:R9`)
  열·비교 기준: 1. 판매ㆍ공급계약 구분 \| 상품공급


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

일정 조회 시각: 2026-12-20 12:54 KST. 표에는 최대 30건을 표시하고 전체 응답은 별도로 보존합니다.

### 기업 실적 발표 예정 (Upcoming Earnings)

최근 14일의 DART 결산실적공시 예고 원문에서 오늘부터 14일 뒤까지의 날짜를 찾습니다. 기업 공시 일정은 변경될 수 있습니다.

조회가 불완전해 실적 발표 일정을 확인하지 못했습니다.
일부 자료만 수집했습니다. 실패 0건 · 수집 제한 도달 True.

일정 조회 시각 2026-12-20 12:54 KST. 당일 일정은 이미 발표됐을 수 있습니다.

## 직전 거래일 지수 변동

- 변동 점검: [원/달러](https://finance.yahoo.com/quote/KRW%3DX/history/) 2026-12-18 -1.06% (초기 알림 기준 ±1%). 원인 설명을 자동으로 붙이지 않았습니다.

## 수집 범위와 누락

- 24시간 창 안의 기사·공식 발표 후보: 499개. 주요 이슈 후보 4건, 짧게 볼 소식 후보 1건.
- 시간창 밖에서 제외한 RSS 항목: 1190개. 수집 실패 피드: 0개.
- 원문 근거를 대조한 주요 이슈 요약: 4건. 근거 검사 제외 기록: 0개.
- 원문 대조로 보완한 주요 이슈: 4건.
- 선택 기사 중 본문 확보: 5개.
- RSS는 최신 일부 기사만 제공합니다. Google News 검색 결과도 전체 기사를 보장하지 않습니다.
- 제목만 확보한 기사는 제목으로 표시합니다. 지금 다시 조회한 기사는 당시 마감 시각 뒤에 수정됐거나, 검색 서비스가 마감 뒤에야 목록에 반영했을 수 있습니다.
- 추가 자료는 위 항목별 수집 상태와 시간 확인 여부를 따릅니다.


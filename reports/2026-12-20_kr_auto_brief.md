# 2026-12-20 한국 시장 점검(주말 휴장) — 사후 재현 보완본

- 정보 마감: **2026-12-20 16:00 KST**
- 실제 수집·생성: 2026-12-21 09:58 KST
- 실행 성격: 현재 조회한 과거 기사를 게시 시각으로 거른 **사후 재현**. 당시 저장된 원본으로 재생한 결과가 아닙니다.
- 원래 예약 실행은 연결 실패로 발행하지 못했습니다. Python으로 자료를 사후 재수집하고 Codex가 저장 원문과 대조해 이슈 선정·요약을 보완했습니다(로컬 모델 재실행 없음).

## 한눈에 보기

- **한국 증시** 주말 휴장. 시장 데이터 표에 직전 거래일의 관측일을 표시합니다.

## 주요 이슈

### 증시 이슈

#### 1. 외국인 11거래일 연속 순매도, 반도체 집중

연합뉴스가 한국거래소 자료를 집계한 결과, 외국인은 4일부터 18일까지 11거래일 연속 국내 주식을 순매도했다. 누적 순매도액은 약 12조1000억원이며 **SK하이닉스**와 **삼성전자**가 각각 약 4조7070억원과 3조9830억원으로 전체 순매도의 72%를 차지했다. 보도에 인용된 증권사 연구원들은 AI 투자 수익성과 메모리 이익 전망에 대한 우려를 배경으로 평가했다. 다음 정규장에서 외국인 수급 반전 여부를 확인해야 한다. [www.yna.co.kr](https://www.yna.co.kr/view/AKR20261219030200008)

#### 2. 현대건설, 파푸아 LNG 생산시설 건설 계약

**현대건설**은 20일 파푸아뉴기니의 LNG 다운스트림 프로젝트 계약을 마쳤다고 밝혔다. 종합 보도에 따르면 합작사의 **현대건설** 지분은 40%이며 본사 및 현지법인을 합한 계약금액은 2조1409억원이다. 연 600만t 규모의 LNG 공급시설을 구축하며 신규 액화설비와 기존 플랜트 연계공사를 수행한다. 같은 날 초기 보도는 본사 계약금액 약 1조790억원을 표시해 비교 범위를 구분했다. [www.yna.co.kr](https://www.yna.co.kr/view/AKR20261220019851003)

#### 3. 지역별 산업용 전기요금 차등제 연내 도입 지연

매경은 17일 한전 이사회에서 기본공급약관 개정안이 표결되지 못했고 전력 도매시장 개편도 보류됐다고 보도했다. 정부가 제시한 할인 재원은 연간 2조8000억원으로, 한전 자체 부담 1조3000억원과 비수도권 도매가격 인하를 통한 재원 조달이 쟁점이다. 연내 도입이 어려워졌다는 보도이며, 실제 제도 일정과 비용 분담은 확정 발표를 확인해야 한다. [www.mk.co.kr](https://www.mk.co.kr/news/economy/12238582)

#### 짧게 볼 소식

- [로빈후드, AI에 주식·코인 거래 맡긴다…그록은 투자자 승인도 필요 없어](https://www.hankyung.com/article/202612201084i)

### 매크로 이슈

#### 1. 국민성장펀드 해외 창업기업 투자 확대 계획

매경은 금융권을 인용해 국민성장펀드가 내년부터 국내 첨단산업과 연계되는 해외 창업기업에도 투자할 계획이라고 보도했다. 국내 국민·법인이 창업해 30% 이상 지분을 갖는 업력 7년 미만 기업 등이 대상이며, 국내 산업과 기술·사업 교류가 평가 기준이다. 실제 투자 대상 선정과 자금 집행은 후속 발표에서 확인해야 한다. [www.mk.co.kr](https://www.mk.co.kr/news/economy/12238554)

#### 짧게 볼 소식

- [우리은행, 국민성장펀드 첫 태양광 사업에 5천800억원 금융주선](https://www.yna.co.kr/view/AKR20261218174000002)

### 시장 해석과 확인할 점

- **다음 거래일** 외국인 매도가 반도체에 집중된 가운데 주말 미국·해외 반도체 소식이 국내 수급에 어떻게 반영되는지 확인한다. 20일은 휴장이므로 직전 거래일 종가를 사용한다.
- **산업·정책** 전기요금 개편의 일정 및 재원 분담, 국민성장펀드의 해외기업 투자 조건과 실제 집행, 대형 LNG 계약의 향후 공정과 수익성 추이를 나눠 점검한다.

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
| 연방기금 목표금리 상단 **[참고만]** | 2026-12-20 | 4.25 % | +0bp (2026-12-19) | [FRED](https://fred.stlouisfed.org/series/DFEDTARU) |

- **5년물−2년물** +1bp (2026-12-18). [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv)
- **10년물−2년물** +17bp (2026-12-18). [미 재무부](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-2026.csv)


원/달러·달러인덱스는 마감시각 이후 값의 유입을 피하려고 완료된 UTC 일봉만 사용합니다. 관측일이 오래될 수 있습니다.
미 재무부·FRED 금리는 관측일과 원본 갱신 시각을 별도로 확인합니다. [참고만]은 페이지 갱신이 마감 이후라 당시 이용 가능성을 확인할 수 없는 값입니다.

- 미국 10년물 공식 페이지 갱신: 2026-12-19 05:50 KST
- 미국 3년물 공식 페이지 갱신: 2026-12-19 05:50 KST
- 미국 2년물 공식 페이지 갱신: 2026-12-19 05:50 KST
- 미국 5년물 공식 페이지 갱신: 2026-12-19 05:50 KST
- 미국 30년물 공식 페이지 갱신: 2026-12-19 05:50 KST
- 연방기금 목표금리 상단 공식 페이지 갱신: 2026-12-20 22:01 KST

## 발표된 경제지표

직전 24시간의 주요 한국·미국 지표입니다. 시각은 캘린더 기준이며, 실제·예상·이전 값은 조회 당시 표시된 값입니다. 사후 수정값이 포함될 수 있습니다.

Investing.com 자료의 시간 또는 값을 확인하지 못했습니다.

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
| 반도체 | [**삼성전자**](https://finance.naver.com/item/main.naver?code=005930) | 2026-12-18 | 178,100 | -0.50% | +1.25% |
| 반도체 | [**SK하이닉스**](https://finance.naver.com/item/main.naver?code=000660) | 2026-12-18 | 1,225,000 | +0.08% | +5.15% |
| 반도체 | [한미반도체](https://finance.naver.com/item/main.naver?code=042700) | 2026-12-18 | 177,800 | -1.00% | +11.89% |
| 반도체 | [HPSP](https://finance.naver.com/item/main.naver?code=403870) | 2026-12-18 | 43,100 | -1.15% | +10.09% |
| 바이오 | [삼성바이오로직스](https://finance.naver.com/item/main.naver?code=207940) | 2026-12-18 | 1,377,000 | -1.99% | -4.84% |
| 바이오 | [셀트리온](https://finance.naver.com/item/main.naver?code=068270) | 2026-12-18 | 211,500 | -0.94% | -2.76% |
| 바이오 | [알테오젠](https://finance.naver.com/item/main.naver?code=196170) | 2026-12-18 | 182,400 | +2.59% | +8.12% |
| 바이오 | [에스티팜](https://finance.naver.com/item/main.naver?code=237690) | 2026-12-18 | 83,900 | +1.70% | +3.07% |
| 로봇 | [레인보우로보틱스](https://finance.naver.com/item/main.naver?code=277810) | 2026-12-18 | 527,000 | -4.53% | -4.36% |
| 로봇 | [**로보티즈**](https://finance.naver.com/item/main.naver?code=108490) | 2026-12-18 | 268,000 | -1.65% | -7.43% |
| 로봇 | [에스피지](https://finance.naver.com/item/main.naver?code=058610) | 2026-12-18 | 106,400 | -3.18% | -2.56% |
| 로봇 | [두산로보틱스](https://finance.naver.com/item/main.naver?code=454910) | 2026-12-18 | 56,100 | -0.53% | -4.10% |
| 화장품 | [아모레퍼시픽](https://finance.naver.com/item/main.naver?code=090430) | 2026-12-18 | 137,000 | -0.80% | -3.79% |
| 화장품 | [코스맥스](https://finance.naver.com/item/main.naver?code=192820) | 2026-12-18 | 348,000 | -1.28% | +2.50% |
| 화장품 | [한국콜마](https://finance.naver.com/item/main.naver?code=161890) | 2026-12-18 | 136,000 | -1.95% | -0.22% |
| 화장품 | [실리콘투](https://finance.naver.com/item/main.naver?code=257720) | 2026-12-18 | 29,650 | -1.98% | +3.85% |
| 이차전지 | [LG에너지솔루션](https://finance.naver.com/item/main.naver?code=373220) | 2026-12-18 | 352,500 | -1.67% | +6.82% |
| 이차전지 | [삼성SDI](https://finance.naver.com/item/main.naver?code=006400) | 2026-12-18 | 470,000 | -0.95% | +3.64% |
| 이차전지 | [에코프로비엠](https://finance.naver.com/item/main.naver?code=247540) | 2026-12-18 | 99,200 | +0.20% | +6.32% |
| 이차전지 | [에코프로](https://finance.naver.com/item/main.naver?code=086520) | 2026-12-18 | 72,000 | +0.14% | +2.86% |

### 급등 종목 점검

초기 기준은 전일 정규장 종가 대비 +10% 이상입니다. 지정 종목과 이번에 발견한 후보에서 요청 거래일 종가로 확인했습니다. 과거 시장 전체 급등 순위를 복원한 결과가 아닙니다.

- 이번에 가격을 확보한 후보 중 기준에 해당하는 종목이 없습니다.

**조회 시점 상승률 상위 목록** — 한투 API 조회 12-21 09:54 KST. 최소 거래량 10만 주 조건의 현재 응답이며 과거 정보 마감 시점의 순위로 사용하지 않습니다.

- 수집 실패 또는 키 미설정: failed. 지정 종목의 순위를 시장 전체 순위로 대체하지 않았습니다.

### 수집 뉴스의 주요 종목

정보창 내 기사에서 종목명을 찾았습니다. 종합 헤드라인·단순 행사와 의견 출처로 등장한 증권사는 집계에서 제외하고, 같은 기사에서는 한 번만 셉니다.

| 종목 | 기사 수 | 매체 수 | 예시 기사 |
|---|---:|---:|---|
| **현대차** | 10 | 9 | [현대차 새만금 투자, 내년 3월 AI 데이터센터 등 본격 시동 - 전북금강일보](https://news.google.com/rss/articles/CBMiQkFVX3lxTE5MdXVva2o5c25LRkR4ZlJMbFladWVnNnVJQ2hwV09sb0JVVk9pSVRLT1VLQ3p4NTg5Y1dyRmFhY3hyQQ?oc=5) |
| **SK하이닉스** | 6 | 5 | [“삼전·하이닉스 싸긴 한데”…맥쿼리가 내년 AI 투자에 던진 경고](https://www.mk.co.kr/news/stock/12238482) |
| **카카오** | 6 | 1 | [화천군, 장병 지역화폐 혜택 확대…월 최대 30만원 적립](https://www.yna.co.kr/view/AKR20261220032100062) |
| **삼성전자** | 5 | 4 | [AI 투자 심리 불안 속에서도…고액자산가 원픽은 '삼성전자'](https://www.hankyung.com/article/202612200998i) |
| **LG이노텍** | 4 | 4 | [LG이노텍, 인지·연산·구동 한데 묶었다..CES서 차량·로봇 신기술 40여종 공개 - 한국정경신문](https://news.google.com/rss/articles/CBMiUkFVX3lxTE9SNVA3MWlQdVlHaTFBQUViS3VaWktEMU96T216aDQwQ2JjaFR2N3l3amgzWWpsNWZqRFpXM0dPNE03bGwtTTJhMHZHTjBhZnpTaXc?oc=5) |
| **현대건설** | 3 | 2 | [현대건설, 파푸아뉴기니 LNG 프로젝트 수주…계약액 2.1조원(종합)](https://www.yna.co.kr/view/AKR20261220019851003) |
| **LG전자** | 2 | 2 | ["이름값 제대로 했네"…LG전자 '국내최초' 야심작, 美CES서 공개](https://www.hankyung.com/article/202612201044g) |
| **기업은행** | 2 | 1 | ['지방 이전 반대' 기업은행 노조, 내일 파업 결의대회 취소](https://www.yna.co.kr/view/AKR20261220027400002) |
| **코오롱** | 1 | 1 | [코오롱, 한미 정상회담 기념 골프세트 제작… 트럼프에 맞춤 드라이버 전달](https://www.hankyung.com/article/202612200985i) |
| **한국전력** | 1 | 1 | [‘지방에 싼 전기료’...연내 제도도입 사실상 무산](https://www.mk.co.kr/news/economy/12238582) |

가격 수집 상태: failed. 종목명 탐색 대상 3974개 · 종목 목록 실패 0건.

## 관심 종목 수급

메리츠 API 일별 순매수. 지정 업종 대표 종목과 동적으로 발견한 종목 23개입니다. 시장 전체 수급이 아닙니다.
원자료 백만원을 100으로 나누어 억원으로 표시합니다. +는 순매수, -는 순매도입니다.
수집 시점의 일별 자료이며 오후 4시 당시 공개되었던 값인지 보증하지 않습니다.

| 종목 | 기준일 | 개인(억원) | 외국인(억원) | 기관(억원) | 상태 |
|---|---|---:|---:|---:|---|
| **삼성전자** | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |
| **SK하이닉스** | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 한미반도체 | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |
| HPSP | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 삼성바이오로직스 | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 셀트리온 | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 알테오젠 | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 에스티팜 | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 레인보우로보틱스 | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |
| **로보티즈** | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 에스피지 | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 두산로보틱스 | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 아모레퍼시픽 | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 코스맥스 | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 한국콜마 | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 실리콘투 | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |
| LG에너지솔루션 | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 삼성SDI | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 에코프로비엠 | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |
| 에코프로 | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |
| **현대차** | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |
| **카카오** | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |
| **LG이노텍** | 2026-12-20 | 미확보 | 미확보 | 미확보 | not_yet_available |

수집 상태: no_observations. 빈 응답은 순매수 0으로 바꾸지 않습니다.

## 발표된 한국 기업 실적

브리핑 정보창 안에 접수 시각을 확인한 코스피·코스닥 영업실적 공시입니다.

정보창 안에 접수 시각까지 확인된 실적 공시가 없습니다.

## DART 공시 점검

5개 관심 업종의 대표 종목·뉴스 언급·상승률 상위 후보와 주요사항·증자·실적·계약 등의 제목을 선별했습니다.
접수 시각을 확인한 공시만 24시간 정보창에 포함합니다. 공시 제목은 자동 매매 판단이 아닙니다.

- 접수 시각까지 확인해 정보창에 포함한 공시가 없습니다. 공시가 없다는 뜻은 아닙니다.

상태 collected. 접수 시각 미확인 참고 0건 · 수집 제한 도달 False · 오류 0건.

### 공시 본문 핵심 항목

중요·관심 공시 최대 5건에서 원문 표의 항목을 그대로 추출합니다. 원·백만원·비율·비교기간을 임의 변환하지 않습니다. 행 ID와 원문을 보존하며 주가 영향은 추론하지 않습니다.

- 이번 실행에서 본문 핵심 항목을 확보하지 못했습니다.

## 앞으로의 경제 발표 일정

향후 14일 미국·한국 일정입니다. 모두 한국 시간(KST)이며 발표된 실제 수치는 이 표에 사용하지 않습니다.
Investing.com 일정과 BEA 공식 일정을 함께 확인합니다. 별점 2~3 일정 및 BEA를 우선 표시합니다.
현재 조회한 일정이므로 과거 정보 마감 당시의 예정일과 일치한다고 보증할 수 없습니다.

| 예정 시각(KST) | 국가 | 발표 | 출처 |
|---|---|---|---|
| 12-23 22:30 | 미국 | GDP (Third Estimate), Industries, Corporate Profits, State GDP, and State Personal Income, 3rd Quarter 2026 | [BEA 공식 일정](https://www.bea.gov/news/schedule) |
| 12-23 22:30 | 미국 | Personal Income and Outlays, November 2026 | [BEA 공식 일정](https://www.bea.gov/news/schedule) |

총 2건 확보 · 시간대 교차검사 False · 실패 출처 1개 · 수집 제한 도달 False.
일정은 변경될 수 있으며 공식기관 전체 일정을 모두 수집한 것은 아닙니다.

일정 조회 시각: 2026-12-21 09:54 KST. 표에는 최대 30건을 표시하고 전체 응답은 별도로 보존합니다.

### 기업 실적 발표 예정 (Upcoming Earnings)

최근 14일의 DART 결산실적공시 예고 원문에서 오늘부터 14일 뒤까지의 날짜를 찾습니다. 기업 공시 일정은 변경될 수 있습니다.

조회가 불완전해 실적 발표 일정을 확인하지 못했습니다.
일부 자료만 수집했습니다. 실패 0건 · 수집 제한 도달 True.

일정 조회 시각 2026-12-21 09:54 KST. 당일 일정은 이미 발표됐을 수 있습니다.

## 직전 거래일 지수 변동

- 변동 점검: [원/달러](https://finance.yahoo.com/quote/KRW%3DX/history/) 2026-12-18 -1.06% (초기 알림 기준 ±1%). 원인 설명을 자동으로 붙이지 않았습니다.

## 수집 범위와 누락

- 24시간 창 안의 기사·공식 발표 후보: 299개. 주요 이슈 후보 4건, 짧게 볼 소식 후보 2건.
- 시간창 밖에서 제외한 RSS 항목: 1337개. 수집 실패 피드: 0개.
- 원문 근거를 대조한 주요 이슈 요약: 4건. 근거 검사 제외 기록: 0개.
- 원문 대조로 보완한 주요 이슈: 4건.
- 선택 기사 중 본문 확보: 6개.
- RSS는 최신 일부 기사만 제공합니다. Google News 검색 결과도 전체 기사를 보장하지 않습니다.
- 제목만 확보한 기사는 제목으로 표시합니다. 지금 다시 조회한 기사는 당시 마감 시각 뒤에 수정됐거나, 검색 서비스가 마감 뒤에야 목록에 반영했을 수 있습니다.
- 추가 자료는 위 항목별 수집 상태와 시간 확인 여부를 따릅니다.


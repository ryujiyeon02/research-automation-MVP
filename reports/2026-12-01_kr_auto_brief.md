# 2026-12-01 한국 장 마감 — 사후 재현

- 정보 마감: **2026-12-01 16:00 KST**
- 실제 수집·생성: 2026-12-02 10:42 KST
- 실행 성격: 현재 조회한 과거 기사를 게시 시각으로 거른 **사후 재현**. 당시 저장된 원본으로 재생한 결과가 아닙니다.
- 한국어는 원문 문장을 선택해 그대로 표시합니다. 영어 번역은 숫자·부호·비교기간 검사와 로컬 모델 재검토를 거칩니다. 보도의 사실성이나 인과관계를 입증한 것은 아닙니다.

> **2026-12-02 정정** 최초 예약 실행에서 뉴스와 시세 수집에 실패했습니다. 12월 1일 16시 마감을 기준으로 다시 수집하고, 국내 지수 종가와 주요 뉴스는 별도로 출처를 확인해 보완했습니다.

## 시장 데이터

수치는 Python으로 정리했습니다. 보조 제공자의 현재 역사 데이터이며 수정 전 자료·당시 이용 가능 시각을 보증하지 않습니다.

| 지표 | 관측일 | 값 | 직전 관측 대비 | 출처 |
|---|---|---:|---:|---|
| 코스피 | 2026-12-01 | 5,284.58 points | +1.21% | [네이버 증권](https://finance.naver.com/sise/sise_index.naver?code=KOSPI) |
| 코스닥 | 2026-12-01 | 731.72 points | -0.66% | [네이버 증권](https://finance.naver.com/sise/sise_index.naver?code=KOSDAQ) |
| 원/달러 | 2026-11-30 | 1,331.47 KRW/USD | -0.90% | [Yahoo Finance](https://finance.yahoo.com/quote/KRW%3DX/history/) |
| 미국 10년물 **[참고만]** | 2026-11-30 | 4.93 % | -1bp (2026-11-27) | [FRED](https://fred.stlouisfed.org/series/DGS10) |
| 미국 3년물 **[참고만]** | 2026-11-30 | 4.74 % | +2bp (2026-11-27) | [FRED](https://fred.stlouisfed.org/series/DGS3) |
| 미국 2년물 **[참고만]** | 2026-11-30 | 4.74 % | +5bp (2026-11-27) | [FRED](https://fred.stlouisfed.org/series/DGS2) |
| 미국 30년물 **[참고만]** | 2026-11-30 | 5.31 % | -2bp (2026-11-27) | [FRED](https://fred.stlouisfed.org/series/DGS30) |
| 연방기금 목표금리 상단 **[참고만]** | 2026-12-01 | 4.00 % | +0bp (2026-11-30) | [FRED](https://fred.stlouisfed.org/series/DFEDTARU) |

원/달러·달러인덱스는 마감시각 이후 값의 유입을 피하려고 완료된 UTC 일봉만 사용합니다. 관측일이 오래될 수 있습니다.
미 재무부·FRED 금리는 관측일과 원본 갱신 시각을 별도로 확인합니다. [참고만]은 페이지 갱신이 마감 이후라 당시 이용 가능성을 확인할 수 없는 값입니다.

- 미국 10년물 공식 페이지 갱신: 2026-12-02 06:16 KST
- 미국 3년물 공식 페이지 갱신: 2026-12-02 06:16 KST
- 미국 2년물 공식 페이지 갱신: 2026-12-02 06:16 KST
- 미국 30년물 공식 페이지 갱신: 2026-12-02 06:16 KST
- 연방기금 목표금리 상단 공식 페이지 갱신: 2026-12-01 22:01 KST

## 뉴스

### 1. 코스피 4거래일째 상승, 코스닥 하락

12월 1일 코스피는 **5,284.58(+1.21%)**, 코스닥은 **731.72(-0.66%)**로 마감했습니다. 코스피는 장중 5,393.06까지 올랐다가 장 후반 상승폭을 줄였습니다. [연합뉴스 15:37 마감 보도](https://www.yna.co.kr/view/AKR20261201144000008)

### 2. 11월 수출 1,216.4억 달러로 월간 최고

산업통상부는 11월 수출이 **1,216.4억 달러(+100.2%)**, 반도체 수출이 **629.8억 달러(+264.9%)**였다고 발표했습니다. 증가율은 전년 동월 대비이며, 무역수지는 **486.1억 달러 흑자**였습니다. [산업통상부 11시 발표](https://www.motir.go.kr/kor/article/ATCL3f49a5a8c/172476/view)

### 3. LG전자, CES 2027 초청장에 이족보행 로봇 공개

LG전자는 초청장에서 이족보행 기반 클로이드의 모습을 공개했습니다. 내년 1월 5일 미국 라스베이거스 행사에서 피지컬 AI 비전을 소개할 계획입니다. [LG전자 발표](https://www.lg.co.kr/media/release/30850)

### 4. 한글과컴퓨터, 주당 600원 결산배당 공시

한컴은 보통주 1주당 **600원**의 결산 현금배당을 공시했습니다. 공시상 배당안은 정기 주주총회 승인 과정에서 바뀔 수 있습니다. [DART 공시](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201900304) · [연합뉴스 14:48 보도](https://www.yna.co.kr/view/AKR20261201124500017)

### 5. 광통신 장비 납기 장기화

디일렉이 인용한 네트워크 사업자 RETN의 조사에서는 광네트워크 장비 납기가 기존 약 **3개월**에서 통상 **12~15개월**, 최장 **18개월**로 늘어났습니다. 기사에 실린 조사 결과이며 모든 장비의 공통 납기를 뜻하지 않습니다. [디일렉](https://www.thelec.kr/news/articleView.html?idxno=66098)

## 오늘의 업종 흐름

요청 거래일 종가와 대표 종목 수급을 비교했습니다. 기사와 공시는 함께 볼 출처이며 가격 변동 원인은 판단을 보류합니다.

**반도체** — [KODEX 반도체 +1.32%](https://finance.naver.com/item/main.naver?code=091160). 대표주 4개 중 3개 상승, 1개 하락, 0개 보합. 주목 종목 [SK하이닉스 +1.86%](https://finance.naver.com/item/main.naver?code=000660). 외국인 1,466.34억원 순매수, 기관 5,904.58억원 순매도. 비교주 삼성전자 +0.78%. 보도는 ‘삼성전자, 핵심 AI 연구인력 로봇 사업에 속속 투입…휴머노이드 '두뇌' 개발 본격화’라고 설명했습니다. 기사와 공시를 같은 사건으로 연결할 근거가 부족해 가격 변동 원인은 판단을 보류합니다.
- 업종 관련 보도 제목 (12-01 15:08 KST) [\[단독\] 삼성전자, 핵심 AI 연구인력 로봇 사업에 속속 투입…휴머노이드 '두뇌' 개발 본격화 - 이코노미트리뷴](https://news.google.com/rss/articles/CBMid0FVX3lxTE9EV2xWR1FHSUpKakhXMlpuUmNncjFpWnlwbTlRaHBnZEQxdW9tR0JkbndLZmNQeEgyZWptYjB1UVRGMjhKaW84MjJQS1k3WXVYdkJfTURodFpIREY3UEphbTZ0U0xkTjJHNWFlQWtZQzNiWDRHZEZN?oc=5)

**바이오** — [KODEX 바이오 -2.01%](https://finance.naver.com/item/main.naver?code=244580). 대표주 4개 중 1개 상승, 3개 하락, 0개 보합. 주목 종목 [삼성바이오로직스 -2.99%](https://finance.naver.com/item/main.naver?code=207940). 외국인 109.49억원 순매수, 기관 581.52억원 순매도. 비교주 셀트리온 +0.45%. 보도는 ‘12월 1일 주요 제약·바이오·기기 5% 변동 현황’라고 설명했습니다. 기사와 공시를 같은 사건으로 연결할 근거가 부족해 가격 변동 원인은 판단을 보류합니다.
- 업종 관련 보도 제목 (12-01 15:34 KST) [\[주가\] 12월 1일 주요 제약·바이오·기기 5% 변동 현황 - 프롬바이오 상한가 - 메디파나뉴스](https://news.google.com/rss/articles/CBMia0FVX3lxTE0tZ29WZDFkMk96RDJRYXA3OVlORnhSelFjdzd4eXBRalp0dmZXeXlaX2dKWWRvOGpkSExxOW90YnQtY2xpT3FwZGYzTS1rVC1aczZRSndHMHBVVm9SMkkyWmJhS1QzZ3JINkNr?oc=5)
- 해당 기업 공시 제목 (11-30 16:09 KST) [최대주주등소유주식변동신고서](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261130800845)

**로봇** — [KODEX 로봇액티브 +0.04%](https://finance.naver.com/item/main.naver?code=445290). 대표주 4개 중 3개 상승, 1개 하락, 0개 보합. 주목 종목 [레인보우로보틱스 +1.92%](https://finance.naver.com/item/main.naver?code=277810). 외국인 230.70억원 순매수, 기관 1.23억원 순매수. 비교주 로보티즈 -1.64%. 보도는 ‘삼성·LG 휴머노이드 CES 출격…'일하는 로봇' 경쟁 본격화’라고 설명했습니다. 기사와 공시를 같은 사건으로 연결할 근거가 부족해 가격 변동 원인은 판단을 보류합니다.
- 업종 관련 보도 제목 (12-01 15:53 KST) [삼성·LG 휴머노이드 CES 출격…'일하는 로봇' 경쟁 본격화 - 아이뉴스24](https://news.google.com/rss/articles/CBMiS0FVX3lxTE45UlNkbUxxc0loNEM4UnFjSG9SS0JvaVN3NVVGRUk1ZUxyNGdzU2twTUJKU0JkbGVoNjJyYUFOR0xjWWVTYmZpdXhfdw?oc=5)

**화장품** — [TIGER 화장품 +0.13%](https://finance.naver.com/item/main.naver?code=228790). 대표주 4개 중 3개 상승, 1개 하락, 0개 보합. 주목 종목 [한국콜마 +6.08%](https://finance.naver.com/item/main.naver?code=161890). 외국인 12.89억원 순매수, 기관 37.48억원 순매수. 비교주 아모레퍼시픽 +1.02%. 보도는 ‘11월 화장품 수출, 14.5억달러(+53%)... 누계 139억달러로 작년 실적 25억달러 초과’라고 설명했습니다. 기사와 공시를 같은 사건으로 연결할 근거가 부족해 가격 변동 원인은 판단을 보류합니다.
- 업종 관련 보도 제목 (12-01 13:41 KST) [11월 화장품 수출, 14.5억달러(+53%)... 누계 139억달러로 작년 실적 25억달러 초과 - CNC NEWS](https://news.google.com/rss/articles/CBMiYkFVX3lxTE52Nl9lREpiZk9aM1VDNDllUEZISWJhOVpPeG12VUxOY2RQbjAwYXdkeVZlamliV1ZqYXczRmhXRDh1STBUeWg1eUdVcGFfNnRyNnlxLWhmTzk2WFprMVZPa1ln?oc=5)
- 해당 기업 공시 제목 (12-01 14:08 KST) [공정거래자율준수프로그램운영현황(안내공시)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201800410)

**이차전지** — [KODEX 2차전지산업 -0.24%](https://finance.naver.com/item/main.naver?code=305720). 대표주 4개 중 2개 상승, 2개 하락, 0개 보합. 주목 종목 [LG에너지솔루션 +0.47%](https://finance.naver.com/item/main.naver?code=373220). 외국인 16.67억원 순매수, 기관 41.90억원 순매수. 비교주 삼성SDI +0.85%. 보도는 ‘앤로보틱스, 삼성 '휴머노이드 24시간 가동' 열쇠 쥐었다…로봇 배터리 자동교체 특허 등록 '완료'’라고 설명했습니다. 공시 원문 표의 기재 내용은 ‘1. 정정관련 공시서류 \| 유상증자결정(종속회사의 주요경영사항)’입니다. 기사와 공시를 같은 사건으로 연결할 근거가 부족해 가격 변동 원인은 판단을 보류합니다.
- 업종 관련 보도 제목 (12-01 14:09 KST) [앤로보틱스, 삼성 '휴머노이드 24시간 가동' 열쇠 쥐었다…로봇 배터리 자동교체 특허 등록 '완료' - 프라임경제](https://news.google.com/rss/articles/CBMibEFVX3lxTE0wNG10Y01SWEJ2NVpDQmtQdnUtQTZGTW0xWGtKUEhGclZMWkw5Rm5FcVNFRTVvNXpCZWVpVDhfa1htY3Y5UmRLNmVGVWtLenNRUUZVUUVaOGpNcS1ROW5BX0xMV1RDdkpkRDBEaw?oc=5)
- 해당 기업 공시 제목 (12-01 13:59 KST) [\[기재정정\]유상증자결정(종속회사의주요경영사항)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201800385)

## 관심 업종 비교

반도체·바이오·로봇·화장품·이차전지의 비교용 ETF입니다. ETF 수익률은 업종 지수 자체의 수익률과 다릅니다.
전일 대비와 5거래일 대비는 정규장 수정종가로 계산합니다. 대표 종목은 업종별 4개의 지정 표본이며 시가총액 순위가 아닙니다.

| 업종 | 비교 ETF | 관측일 | 종가(원) | 전일 대비 | 5거래일 대비 |
|---|---|---|---:|---:|---:|
| 반도체 | [KODEX 반도체](https://www.samsungfund.com/upload/kodex/newsroom/20260427141121713.pdf) | 2026-12-01 | 94,240 | +1.32% | +6.31% |
| 바이오 | [KODEX 바이오](https://m.samsungfund.com/sheet/20261002/2ETF63_20260930.pdf) | 2026-12-01 | 8,030 | -2.01% | +13.90% |
| 로봇 | [KODEX 로봇액티브](https://m.samsungfund.com/sheet/20261002/2ETFH5_20260930.pdf) | 2026-12-01 | 28,170 | +0.04% | +7.11% |
| 화장품 | [TIGER 화장품](https://www.tigeretf.com/upload/etf/20240417082828002410.pdf) | 2026-12-01 | 3,940 | +0.13% | +7.80% |
| 이차전지 | [KODEX 2차전지산업](https://www.samsungfund.com/etf/product/view.do?id=2ETFB1) | 2026-12-01 | 12,635 | -0.24% | +5.07% |

### 업종 대표 종목

| 업종 | 종목 | 관측일 | 종가(원) | 전일 대비 | 5거래일 대비 |
|---|---|---|---:|---:|---:|
| 반도체 | [삼성전자](https://finance.naver.com/item/main.naver?code=005930) | 2026-12-01 | 193,200 | +0.78% | +2.01% |
| 반도체 | [SK하이닉스](https://finance.naver.com/item/main.naver?code=000660) | 2026-12-01 | 1,260,000 | +1.86% | +8.81% |
| 반도체 | [한미반도체](https://finance.naver.com/item/main.naver?code=042700) | 2026-12-01 | 173,400 | +3.28% | +5.99% |
| 반도체 | [HPSP](https://finance.naver.com/item/main.naver?code=403870) | 2026-12-01 | 41,700 | -2.11% | +1.21% |
| 바이오 | [삼성바이오로직스](https://finance.naver.com/item/main.naver?code=207940) | 2026-12-01 | 1,300,000 | -2.99% | +0.78% |
| 바이오 | [셀트리온](https://finance.naver.com/item/main.naver?code=068270) | 2026-12-01 | 222,500 | +0.45% | +6.46% |
| 바이오 | [알테오젠](https://finance.naver.com/item/main.naver?code=196170) | 2026-12-01 | 190,800 | -1.55% | +19.47% |
| 바이오 | [에스티팜](https://finance.naver.com/item/main.naver?code=237690) | 2026-12-01 | 83,900 | -3.45% | +16.04% |
| 로봇 | [레인보우로보틱스](https://finance.naver.com/item/main.naver?code=277810) | 2026-12-01 | 584,000 | +1.92% | +23.73% |
| 로봇 | [로보티즈](https://finance.naver.com/item/main.naver?code=108490) | 2026-12-01 | 299,500 | -1.64% | +1.87% |
| 로봇 | [에스피지](https://finance.naver.com/item/main.naver?code=058610) | 2026-12-01 | 100,200 | +1.93% | +10.23% |
| 로봇 | [두산로보틱스](https://finance.naver.com/item/main.naver?code=454910) | 2026-12-01 | 58,500 | +3.91% | +10.59% |
| 화장품 | [아모레퍼시픽](https://finance.naver.com/item/main.naver?code=090430) | 2026-12-01 | 139,000 | +1.02% | -0.57% |
| 화장품 | [코스맥스](https://finance.naver.com/item/main.naver?code=192820) | 2026-12-01 | 327,000 | +1.87% | +12.18% |
| 화장품 | [한국콜마](https://finance.naver.com/item/main.naver?code=161890) | 2026-12-01 | 137,900 | +6.08% | +13.59% |
| 화장품 | [실리콘투](https://finance.naver.com/item/main.naver?code=257720) | 2026-12-01 | 29,900 | -3.70% | +15.89% |
| 이차전지 | [LG에너지솔루션](https://finance.naver.com/item/main.naver?code=373220) | 2026-12-01 | 322,500 | +0.47% | +2.54% |
| 이차전지 | [삼성SDI](https://finance.naver.com/item/main.naver?code=006400) | 2026-12-01 | 474,500 | +0.85% | +5.44% |
| 이차전지 | [에코프로비엠](https://finance.naver.com/item/main.naver?code=247540) | 2026-12-01 | 93,200 | -1.89% | +5.43% |
| 이차전지 | [에코프로](https://finance.naver.com/item/main.naver?code=086520) | 2026-12-01 | 73,900 | -1.86% | +5.87% |

### 급등 종목 점검

초기 기준은 전일 정규장 종가 대비 +10% 이상입니다. 지정 종목과 이번에 발견한 후보에서 요청 거래일 종가로 확인했습니다. 과거 시장 전체 급등 순위를 복원한 결과가 아닙니다.

- [에이전트AI](https://finance.naver.com/item/main.naver?code=060900) 2026-12-01 +29.99%
- [케이지에이](https://finance.naver.com/item/main.naver?code=455180) 2026-12-01 +29.95%

**조회 시점 상승률 상위 목록** — 한투 API 조회 12-02 10:41 KST. 최소 거래량 10만 주 조건의 현재 응답이며 과거 정보 마감 시점의 순위로 사용하지 않습니다.

- 선도전기(007610) +30.00%
- 케이지에이(455180) +30.00%
- 대원전선우(006345) +29.96%
- 에이전트AI(060900) +29.85%
- KBI메탈(024840) +29.85%
- 시지트로닉스(429270) +29.80%
- 대원전선(006340) +27.71%
- 계양전기(012200) +22.61%
- 엠젠솔루션(032790) +22.09%
- 더코디(224060) +22.04%

### 수집 뉴스에서 많이 언급된 종목

정보창 내 수집된 기사 제목에서 회사명·지정 별칭이 나온 기사 수입니다. 같은 기사에서는 한 번만 셉니다. 전체 언론·SNS 언급량이 아니며 긍정·부정 반응을 뜻하지 않습니다.

| 종목 | 기사 수 | 매체 수 | 예시 기사 |
|---|---:|---:|---|
| LG전자 | 24 | 24 | [LG전자, CES 2027서 휴머노이드 '클로이드' 첫 공개 - 서울파이낸스](https://news.google.com/rss/articles/CBMiakFVX3lxTFB0ZGM0Q19leGJ0bUdvQWFFTWtiNnRjeVRfaG9uMWJrTmtGVHdwUEtVaFItYTBpUzVId3NfU25ZNVRidU9heWRJWjRuRFVpV2tBMGdWZGl0ZTNIWjRxemgtODJHSzNXMnVGbnc?oc=5) |
| 삼성전자 | 7 | 7 | [[단독] 삼성전자, 핵심 AI 연구인력 로봇 사업에 속속 투입…휴머노이드 '두뇌' 개발 본격화 - 이코노미트리뷴](https://news.google.com/rss/articles/CBMid0FVX3lxTE9EV2xWR1FHSUpKakhXMlpuUmNncjFpWnlwbTlRaHBnZEQxdW9tR0JkbndLZmNQeEgyZWptYjB1UVRGMjhKaW84MjJQS1k3WXVYdkJfTURodFpIREY3UEphbTZ0U0xkTjJHNWFlQWtZQzNiWDRHZEZN?oc=5) |
| 현대바이오 | 2 | 2 | [현대바이오 주가, 4거래일 연속 상승... 최근 흐름은? - 금강일보](https://news.google.com/rss/articles/CBMiakFVX3lxTFBmMXdxWkc0cklpcmRJbk5Xa0lUcE5ERzFyTHhrdEx0UlkwQ3Q2UHFIY2IwUXJjS3hKQmxySTZaSDJQbVM2cTcxT1JYMjRlTHdqYzJLQnpsakI2WHNKd0NvM1NPNXFQcjRMNVE?oc=5) |
| 셀트리온 | 2 | 2 | [[쇼츠뉴스] ‘실적 질주’ 셀트리온 vs ‘수주 대기’ 삼성바이오 - 빅터뉴스](https://news.google.com/rss/articles/CBMiZ0FVX3lxTFBRakpLOWE4RlZyT2NjWFJzbnVnUVdkZnM4WDhBU3BJVzhiTFZhOW1FdDMtUUdUcVAwLWVxbENZZHJ1dFFnSTFGcENYN1d5dVh6WU5mQmRucC1kajVxNy1hUjdvdWlFTDQ?oc=5) |
| 현대차 | 1 | 1 | [삼성전자, 내년 CES서 첫 휴머노이드 공개…현대차 ‘아틀라스’와 차이는? - 동아일보](https://news.google.com/rss/articles/CBMidkFVX3lxTE1qRVNZaEI5dnlmN0xfZjVoZXFiTjRkNTdhSFVlY2FtZkpGcFkxN1BWS01ORTJhVnh4Ny1RX0NvQWNmblYtUU5NcUQzSG1FRFlpUDFqYTdwcVdJeU9ILUhoUlRYT09uZEFSTjhFYzhBQlBkX0g1Q2fSAWZBVV95cUxQbnQyVTJuaE8wbHExenF0eEdpN2FReFdxcDRBSTZyc3h3ZU9DQXlET29FQnpXSmtlVlE3UlZlZWpldGMyLVZiNEFGb21OcHRkUlIwTEZxcjJLNVVsbGhOX29XS2NtUXc?oc=5) |
| 한올바이오파마 | 1 | 1 | [제약ㆍ바이오주 선전, 한올바이오파마 11월 주가 상승률 4위 - 의약뉴스](https://news.google.com/rss/articles/CBMiaEFVX3lxTFBXWThKdHZ5ZTBMM2lUdE01VHVHSUNhalRWM3lnTWg5OG5tWjN0anVNa2tmTFhlNlpqVS1tLWFxUGxnT21kMVo2dmpSdVM3UUR5X3ZNVE83aC05T1NKdndXN1hNcXI2dVFh?oc=5) |
| SFA반도체 | 1 | 1 | [[장중수급포착] SFA반도체, 외국인/기관 동시 순매수… 주가 +2.78% - 뉴스핌](https://news.google.com/rss/articles/CBMiXEFVX3lxTE1CNXdrOFZ1OGNMdHAzdXVHWXZBRnNwS0ZQQ1BWYkZ2dHAzZU9rVFZUSnQ4UXBfVHUzOW9hT3BRLVVINDlEZ3JpOHBCUDRaTXhrcDVydzY3TUExT1Rs?oc=5) |
| 한미반도체 | 1 | 1 | [한미반도체 주가 하락 중 - 아시아뉴스통신](https://news.google.com/rss/articles/CBMiXEFVX3lxTE5TeEt4SXkzTWhWVGp2cXRHRGhLUHFRR3RJcUdvV05VQ2w4cXhMenk1V1JuWVU0eGFlcm9KMzVNQzlHTzlHQndMa3RmTTloakxUUkFmdnJpSkVoanlu?oc=5) |
| KH바텍 | 1 | 1 | [KH바텍, 북미 휴머노이드 기업과 핵심부품 공급 협업…AI 데이터센터 수냉식 냉각부품으로 사업 확대 - 파이낸셜포스트](https://news.google.com/rss/articles/CBMidEFVX3lxTE5yN2xkQjRKcWhYYk1MdTNjeTROOGdoS25CWnNaalVJVWFBdm9tdEJiWk9ZaHVqeHNKOUthc1M2VTRUMnRkRXBwMkp4SUpZSm82bzBidnQ1UWxTTUc3LXNDMXU4ckJ0cDNHNmZiUmRQeC1uWHMw?oc=5) |
| 랩지노믹스 | 1 | 1 | [랩지노믹스, 코스닥시장 관리종목 해제… 기업가치 제고 집중 - 히트뉴스](https://news.google.com/rss/articles/CBMia0FVX3lxTE9SWHlPUmVFdHVNeGpSYWRVME9oUGZIQVdqOHFDUUI0OTNmdXQyT1BPQm9MNUt4UUJ6OUJjdVg4SW1sLW9QcEM5MFhnRDQ0TFlvbXJHLWRDRDNTMkRWODAxbzkwbjdQNVRUSlZF?oc=5) |

가격 수집 상태: collected. 종목명 탐색 대상 3970개 · 종목 목록 실패 0건.

## 관심 종목 수급

메리츠 API 일별 순매수. 지정 업종 대표 종목과 동적으로 발견한 종목 28개입니다. 시장 전체 수급이 아닙니다.
원자료 백만원을 100으로 나누어 억원으로 표시합니다. +는 순매수, -는 순매도입니다.
수집 시점의 일별 자료이며 오후 4시 당시 공개되었던 값인지 보증하지 않습니다.

| 종목 | 기준일 | 개인(억원) | 외국인(억원) | 기관(억원) | 상태 |
|---|---|---:|---:|---:|---|
| 삼성전자 | 2026-12-01 | -5,261.84 | +6,019.37 | -408.37 | ok |
| SK하이닉스 | 2026-12-01 | -4,252.02 | +1,466.34 | -5,904.58 | ok |
| 한미반도체 | 2026-12-01 | -258.59 | +118.93 | +140.45 | ok |
| HPSP | 2026-12-01 | -20.65 | +31.81 | -6.26 | ok |
| 삼성바이오로직스 | 2026-12-01 | +441.35 | +109.49 | -581.52 | ok |
| 셀트리온 | 2026-12-01 | -160.90 | +150.39 | +14.83 | ok |
| 알테오젠 | 2026-12-01 | +38.92 | +50.14 | -87.37 | ok |
| 에스티팜 | 2026-12-01 | +9.93 | +5.12 | -17.17 | ok |
| 레인보우로보틱스 | 2026-12-01 | -224.07 | +230.70 | +1.23 | ok |
| 로보티즈 | 2026-12-01 | -27.82 | +248.82 | -208.77 | ok |
| 에스피지 | 2026-12-01 | -18.77 | +49.95 | -34.77 | ok |
| 두산로보틱스 | 2026-12-01 | -7.30 | -12.02 | +15.95 | ok |
| 아모레퍼시픽 | 2026-12-01 | +17.38 | +2.95 | -20.73 | ok |
| 코스맥스 | 2026-12-01 | -7.45 | +59.77 | -52.63 | ok |
| 한국콜마 | 2026-12-01 | -50.48 | +12.89 | +37.48 | ok |
| 실리콘투 | 2026-12-01 | +61.85 | -18.87 | -43.27 | ok |
| LG에너지솔루션 | 2026-12-01 | -53.33 | +16.67 | +41.90 | ok |
| 삼성SDI | 2026-12-01 | -393.27 | +0.27 | +414.65 | ok |
| 에코프로비엠 | 2026-12-01 | +14.38 | +36.85 | -50.66 | ok |
| 에코프로 | 2026-12-01 | +23.87 | +15.65 | -39.15 | ok |
| 선도전기 | 2026-12-01 | -0.22 | +0.25 | +0.00 | ok |
| 케이지에이 | 2026-12-01 | +0.39 | -0.33 | -0.06 | ok |
| 대원전선우 | 2026-12-01 | +0.12 | -0.12 | +0.00 | ok |
| 에이전트AI | 2026-12-01 | +0.58 | -0.84 | +0.20 | ok |
| KBI메탈 | 2026-12-01 | +11.64 | -11.54 | +0.00 | ok |
| LG전자 | 2026-12-01 | +11.78 | -48.13 | +33.51 | ok |
| 현대바이오 | 2026-12-01 | +19.87 | -12.15 | -6.33 | ok |
| 현대차 | 2026-12-01 | +38.34 | +93.25 | -128.17 | ok |

수집 상태: collected. 빈 응답은 순매수 0으로 바꾸지 않습니다.

## DART 공시 점검

5개 관심 업종의 대표 종목·뉴스 언급·상승률 상위 후보와 주요사항·증자·실적·계약 등의 제목을 선별했습니다.
접수 시각을 확인한 공시만 24시간 정보창에 포함합니다. 공시 제목은 자동 매매 판단이 아닙니다.

- 12-01 13:59 [LG에너지솔루션 — [기재정정]유상증자결정(종속회사의주요경영사항)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201800385) · 원문 내려받음
- 11-30 17:05 [HPSP — 자기주식처분결과보고서](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261130001678) · 원문 내려받음
- 12-01 15:56 [비트맥스 — [기재정정]주요사항보고서(전환사채권발행결정)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201000257) · 원문 내려받음
- 12-01 15:42 [HLB바이오스텝 — [첨부정정]주요사항보고서(회사합병결정)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201000265) · 원문 내려받음
- 12-01 15:35 [카스 — 자기주식취득결과보고서](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201000256) · 원문 내려받음
- 12-01 15:30 [이엘씨 — 주요사항보고서(자기주식취득신탁계약체결결정)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201000245) · 원문 미수집
- 12-01 15:30 [엔켐 — 상장채권관련기타주요사항](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201700515) · 원문 미수집
- 12-01 15:25 [한화오션 — 자기주식취득결과보고서](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201000247) · 원문 미수집
- 12-01 15:12 [유디엠텍 — 단일판매ㆍ공급계약체결](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201900436) · 원문 미수집
- 12-01 15:05 [LG화학 — [기재정정]유상증자결정(종속회사의주요경영사항)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201800481) · 원문 미수집
- 12-01 15:03 [LG화학 — [기재정정]유상증자결정(종속회사의주요경영사항)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201800476) · 원문 미수집
- 12-01 14:57 [케이쓰리아이 — 단일판매ㆍ공급계약체결(자율공시)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201900468) · 원문 미수집
- 12-01 14:55 [우성 — 자기주식처분결과보고서](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201000226) · 원문 미수집
- 12-01 14:52 [POSCO홀딩스 — 주요사항보고서(자기주식취득결정)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201000223) · 원문 미수집
- 12-01 14:42 [영진약품 — 주요사항보고서(영업양도결정)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201000200) · 원문 미수집

상태 collected. 접수 시각 미확인 참고 130건 · 수집 제한 도달 False · 오류 0건.
시간 미확인 공시(마감 전 자료로 사용하지 않음):
- [삼성전자 — 임원ㆍ주요주주특정증권등소유상황보고서](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201000371)
- [삼성전자 — 임원ㆍ주요주주특정증권등소유상황보고서](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201000315)
- [LG에너지솔루션 — 임원ㆍ주요주주특정증권등소유상황보고서](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201000270)
- [삼성전자 — 임원ㆍ주요주주특정증권등소유상황보고서](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201000261)
- [LG에너지솔루션 — 주식등의대량보유상황보고서(일반)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201000255)

### 공시 본문 핵심 항목

중요·관심 공시 최대 5건에서 원문 표의 항목을 그대로 추출합니다. 원·백만원·비율·비교기간을 임의 변환하지 않습니다. 행 ID와 원문을 보존하며 주가 영향은 추론하지 않습니다.

**[LG에너지솔루션 — [기재정정]유상증자결정(종속회사의주요경영사항)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201800385)**
- 정정 공시입니다. 아래 항목만으로 정정 전후의 차이가 모두 확인됐다고 판단하지 않습니다.
- 1. 정정관련 공시서류 \| 유상증자결정(종속회사의 주요경영사항) (`20261201800385:20261201800385.xml:T2:R1`)
- 3. 정정사유 \| 납입일자 변경 (`20261201800385:20261201800385.xml:T2:R3`)
- 12. 납입일 \| 2026-12-31 \| 2028-12-31 (`20261201800385:20261201800385.xml:T2:R6`)
  열·비교 기준: 정정항목 \| 정정전 \| 정정후
- 1. 신주의 종류와 수 \| 보통주식(주) \| - (`20261201800385:20261201800385.xml:T5:R1`)
- 4. 자금조달의 목적 \| 시설자금(원) \| 1,310,761,000,000 (`20261201800385:20261201800385.xml:T5:R6`)
- 운영자금(원) \| - (`20261201800385:20261201800385.xml:T5:R8`)

**[HPSP — 자기주식처분결과보고서](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261130001678)**
- 문서 내 단위 표기(각 항목에 적힌 단위가 우선): (단위 : 원, 주) / (단위 : 원, 주, %)
- 본문은 확보했지만 지정 항목의 표 행을 추출하지 못했습니다. 원문 확인이 필요합니다.

**[비트맥스 — [기재정정]주요사항보고서(전환사채권발행결정)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201000257)**
- 정정 공시입니다. 아래 항목만으로 정정 전후의 차이가 모두 확인됐다고 판단하지 않습니다.
- 문서 내 단위 표기(각 항목에 적힌 단위가 우선): (단위 : 백만원) / (단위 : 원, %)
- 4.사채의 이율 \| 이자율 조건변경 \| 표면이자율(%) 3.0만기이자율(%) 3.0 \| 표면이자율(%) 0.0만기이자율(%) 0.0 (`20261201000257:20261201000257.xml:T5:R2`)
- 3. 전환가액 산정 방법(이하 생략) \| 2. 전환가액 산정 방법(이하 생략) (`20261201000257:20261201000257.xml:T5:R33`)
  열·비교 기준: 23. 기타 투자판단에 참고할 사항 \| 조기상환청구권 삭제 \| 1. 조기상환청구권(Put Option)에 관한 사항 (1) 본 사채의 사채권자는 본 사채의 발행일로부터 1년이 경과하는 날 및 그 이후 매 1개월에 해당하는 날(이하 “조기상환지급일”이라 한다)에 본 사채의 전부 또는 일부에 대하여 만기 전 조기상환을 청구할 수 있다. 단, 조기상환지급일이 영업일이 아닌 경우에는 그 다음 영업일에 상환하고 조기상환지급일 이후의 이자는 계산하지 아니한다. (2) 조기상환 청구장소 및 지급장소: 발행회사의 본점 (3) 조기상환 청구기간: 사채권자는 조기상환지급일 30일 전부터 10일 전까지 발행회사에 조기상환청구를 하여야 한다. 단, 조기상환청구기간의 종료일이 영업일이 아닌 경우에는 그 다음 영업일까지로 한다.<조기상환일 및 조기상환율> 구분 조기상환 청구기간 조기상환지급일 조기상환율 FROM TO 1차 2027-04-07 2027-04-27 2027-05-07 100% 2차 2027-05-08 2027-05-28 2027-06-07 100% 3차 2027-06-07 2027-06-28 2027-07-07 100% 4차 2027-07-08 2027-07-28 2027-08-07 100% 5차 2027-08-08 2027-08-30 2027-09-07 100% 6차 2027-09-07 2027-09-27 2027-10-07 100% 7차 2027-10-08 2027-10-28 2027-11-07 100% 8차 2027-11-07 2027-11-29 2027-12-07 100% 9차 2027-12-08 2027-12-28 2028-01-07 100% 10차 2028-01-08 2028-01-31 2028-02-07 100% 11차 2028-02-06 2028-02-28 2028-03-07 100% 12차 2028-03-08 2028-03-28 2028-04-07 100% 13차 2028-04-07 2028-04-27 2028-05-07 100% 14차 2028-05-08 2028-05-29 2028-06-07 100% 15차 2028-06-07 2028-06-27 2028-07-07 100% 16차 2028-07-08 2028-07-28 2028-08-07 100% 17차 2028-08-08 2028-08-28 2028-09-07 100% 18차 2028-09-07 2028-09-27 2028-10-07 100% 19차 2028-10-08 2028-10-30 2028-11-07 100% 20차 2028-11-07 2028-11-27 2028-12-07 100% 21차 2028-12-08 2028-12-28 2029-01-07 100% 22차 2029-01-08 2029-01-29 2029-02-07 100% 23차 2029-02-05 2029-02-26 2029-03-07 100% 24차 2029-03-08 2029-03-28 2029-04-07 100% \| 삭제 / 구분 \| 조기상환 청구기간 \| 조기상환지급일 \| 조기상환율
- - \| 3. 본 전환사채 발행조건 변경은 2026년 12월 1일 사채권자 집회에서 사채권자 전원이 찬성하여 변경합의서를 체결하였습니다. (`20261201000257:20261201000257.xml:T5:R34`)
  열·비교 기준: 23. 기타 투자판단에 참고할 사항 \| 조기상환청구권 삭제 \| 1. 조기상환청구권(Put Option)에 관한 사항 (1) 본 사채의 사채권자는 본 사채의 발행일로부터 1년이 경과하는 날 및 그 이후 매 1개월에 해당하는 날(이하 “조기상환지급일”이라 한다)에 본 사채의 전부 또는 일부에 대하여 만기 전 조기상환을 청구할 수 있다. 단, 조기상환지급일이 영업일이 아닌 경우에는 그 다음 영업일에 상환하고 조기상환지급일 이후의 이자는 계산하지 아니한다. (2) 조기상환 청구장소 및 지급장소: 발행회사의 본점 (3) 조기상환 청구기간: 사채권자는 조기상환지급일 30일 전부터 10일 전까지 발행회사에 조기상환청구를 하여야 한다. 단, 조기상환청구기간의 종료일이 영업일이 아닌 경우에는 그 다음 영업일까지로 한다.<조기상환일 및 조기상환율> 구분 조기상환 청구기간 조기상환지급일 조기상환율 FROM TO 1차 2027-04-07 2027-04-27 2027-05-07 100% 2차 2027-05-08 2027-05-28 2027-06-07 100% 3차 2027-06-07 2027-06-28 2027-07-07 100% 4차 2027-07-08 2027-07-28 2027-08-07 100% 5차 2027-08-08 2027-08-30 2027-09-07 100% 6차 2027-09-07 2027-09-27 2027-10-07 100% 7차 2027-10-08 2027-10-28 2027-11-07 100% 8차 2027-11-07 2027-11-29 2027-12-07 100% 9차 2027-12-08 2027-12-28 2028-01-07 100% 10차 2028-01-08 2028-01-31 2028-02-07 100% 11차 2028-02-06 2028-02-28 2028-03-07 100% 12차 2028-03-08 2028-03-28 2028-04-07 100% 13차 2028-04-07 2028-04-27 2028-05-07 100% 14차 2028-05-08 2028-05-29 2028-06-07 100% 15차 2028-06-07 2028-06-27 2028-07-07 100% 16차 2028-07-08 2028-07-28 2028-08-07 100% 17차 2028-08-08 2028-08-28 2028-09-07 100% 18차 2028-09-07 2028-09-27 2028-10-07 100% 19차 2028-10-08 2028-10-30 2028-11-07 100% 20차 2028-11-07 2028-11-27 2028-12-07 100% 21차 2028-12-08 2028-12-28 2029-01-07 100% 22차 2029-01-08 2029-01-29 2029-02-07 100% 23차 2029-02-05 2029-02-26 2029-03-07 100% 24차 2029-03-08 2029-03-28 2029-04-07 100% \| 삭제 / 구분 \| 조기상환 청구기간 \| 조기상환지급일 \| 조기상환율
- 2. 사채의 권면(전자등록)총액 (원) \| 61,650,000,000 (`20261201000257:20261201000257.xml:T8:R2`)
- 2-2. (해외발행) \| 권면(전자등록)총액(통화단위) \| - \| - (`20261201000257:20261201000257.xml:T8:R4`)
- 3. 자금조달의 목적 \| 시설자금 (원) \| - (`20261201000257:20261201000257.xml:T8:R8`)
- 긴 항목은 숫자·조건이 잘리지 않도록 본문 표시에 넣지 않고 원본 기록에 보존했습니다.

**[HLB바이오스텝 — [첨부정정]주요사항보고서(회사합병결정)](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201000265)**
- 정정 공시입니다. 아래 항목만으로 정정 전후의 차이가 모두 확인됐다고 판단하지 않습니다.
- 본문은 확보했지만 지정 항목의 표 행을 추출하지 못했습니다. 원문 확인이 필요합니다.

**[카스 — 자기주식취득결과보고서](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201000256)**
- 문서 내 단위 표기(각 항목에 적힌 단위가 우선): (단위 : 원, 주) / (단위 : 원, 주, %) / (단위 : 주)
- 취득예정금액(원) \| 취득가액총액(원) \| 취득예정금액미달여부 \| 미달발생시 사유 (`20261201000256:20261201000256.xml:T5:R1`)


## 앞으로의 경제 발표 일정

향후 14일 미국·한국 일정입니다. 모두 한국 시간(KST)이며 발표된 실제 수치는 이 표에 사용하지 않습니다.
Investing.com 일정과 BEA 공식 일정을 함께 확인합니다. 별점 2~3 일정 및 BEA를 우선 표시합니다.
현재 조회한 일정이므로 과거 정보 마감 당시의 예정일과 일치한다고 보증할 수 없습니다.

| 예정 시각(KST) | 국가 | 발표 | 출처 |
|---|---|---|---|
| 12-01 23:45 | 미국 | 제조업 구매관리자지수  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/manufacturing-pmi-829) |
| 12-02 00:00 | 미국 | ISM 제조업구매자지수  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/ism-manufacturing-pmi-173) |
| 12-02 00:00 | 미국 | 미국 노동부 JOLTS (구인, 이직 보고서)  (10월) | [Investing.com](https://kr.investing.com/economic-calendar/jolts-job-openings-1057) |
| 12-02 00:00 | 미국 | 건설지출 (MoM)  (10월) | [Investing.com](https://kr.investing.com/economic-calendar/construction-spending-45) |
| 12-02 00:00 | 미국 | FOMC 위원 보우먼(Bowman) 연설 | [Investing.com](https://kr.investing.com/economic-calendar/fomc-member-bowman-speaks-1835) |
| 12-02 00:00 | 미국 | ISM 제조업고용지수  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/ism-manufacturing-employment-1046) |
| 12-02 00:00 | 미국 | ISM 제조업물가지수  (11월) | [Investing.com](https://kr.investing.com/economic-calendar/ism-manufacturing-prices-174) |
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
| 12-10 22:30 | 미국 | 신규 실업수당청구건수 | [Investing.com](https://kr.investing.com/economic-calendar/initial-jobless-claims-294) |
| 12-10 22:30 | 미국 | Real Personal Consumption Expenditures by State and Real Personal Income by State, 2025 | [BEA 공식 일정](https://www.bea.gov/news/schedule) |

총 143건 확보 · 시간대 교차검사 True · 실패 출처 0개 · 수집 제한 도달 False.
일정은 변경될 수 있으며 공식기관 전체 일정을 모두 수집한 것은 아닙니다.

일정 조회 시각: 2026-12-02 10:41 KST. 표에는 최대 30건을 표시하고 전체 응답은 별도로 보존합니다.

### 기업 실적 발표 예정 (Upcoming Earnings)

최근 14일의 DART 결산실적공시 예고 원문에서 오늘부터 14일 뒤까지의 날짜를 찾습니다. 기업 공시 일정은 변경될 수 있습니다.

조회 범위에서 확인된 실적 발표 예정이 없습니다.

일정 조회 시각 2026-12-02 10:41 KST. 당일 일정은 이미 발표됐을 수 있습니다.

## 그밖의 주요 이슈 탐색

시간창 안의 RSS 제목을 주제별로 최대 2건씩 표시합니다. 제목 분류이며 본문 검증·인과 판단은 아닙니다.

**중앙은행·물가·고용**
- 12-01 09:24 [블룸버그, 한은 금리 인상에 “대담한 베팅” - 스트레이트뉴스](https://news.google.com/rss/articles/CBMic0FVX3lxTE4tY3BHc2xVMXpUR05uMmhoSVFVSWVlREk1bmVHeFRIZElKeVlTVDJHdjA3WHo3M0t3d2xSdnR4dVJnX01GbmhsOTVzcmNiR1EzWE4zN2IzVElwMlVWS254emhEZXNwaGVBMU1vb0RqQmh1b2PSAXdBVV95cUxOU0xwaElTdzlLNFNMbmJiVGZ2VzJtT2NzNURualhlZFNpZ3d5NXo5NTRSTzRrY0pXRlRtZmZpY3lFcEQ5Qk9XNk5leWtUMndzY0NZc2lfeW81bms1ektmelJqUFRlX3NnSVRpcy1Zd2h6b3h3ZXNHRQ?oc=5) (스트레이트뉴스)

**정책·관세**
- 12-01 00:34 [증안펀드 30일부터 자금 납입…규모 추가 확대도 추진 - 대한민국 정책브리핑](https://news.google.com/rss/articles/CBMiiAFBVV95cUxQbUUwTGkyZG1fYThnclVBcnltNlhnemhFajE2MHcwMVFmREVJOWl0V3BMUjRKS0lCM1dqckVUWWNGMEdFZE5Vdi1DYno3aExYVTdkN2lRUXRkNzJ5TzZDYnRRVU1ROUFnLVRiTHRQazdxZXo1djhlb3RZNVFodEc0YTdGUHNlRHBv?oc=5) (대한민국 정책브리핑)

**주요 기업 실적·AI**
- 12-01 15:08 [[단독] 삼성전자, 핵심 AI 연구인력 로봇 사업에 속속 투입…휴머노이드 '두뇌' 개발 본격화 - 이코노미트리뷴](https://news.google.com/rss/articles/CBMid0FVX3lxTE9EV2xWR1FHSUpKakhXMlpuUmNncjFpWnlwbTlRaHBnZEQxdW9tR0JkbndLZmNQeEgyZWptYjB1UVRGMjhKaW84MjJQS1k3WXVYdkJfTURodFpIREY3UEphbTZ0U0xkTjJHNWFlQWtZQzNiWDRHZEZN?oc=5) (이코노미트리뷴)
- 12-01 13:51 [삼성전자, 내년 CES 2027서 자체 개발 휴머노이드 첫 공개 - 위런치](https://news.google.com/rss/articles/CBMiZEFVX3lxTE5FMjJoLUtBMElsNndERWctWU9yVTZyQXI0SWEyeG1YMUZBT0JRU2ZqZ29LdkdHSDVRS2FzUVU3UnE2VFVkbDQyZy1MS3pWakF1dExFdXNGZjQyYjNnSlRuSE9QMWU?oc=5) (위런치)

**반도체**
- 12-01 15:08 [[단독] 삼성전자, 핵심 AI 연구인력 로봇 사업에 속속 투입…휴머노이드 '두뇌' 개발 본격화 - 이코노미트리뷴](https://news.google.com/rss/articles/CBMid0FVX3lxTE9EV2xWR1FHSUpKakhXMlpuUmNncjFpWnlwbTlRaHBnZEQxdW9tR0JkbndLZmNQeEgyZWptYjB1UVRGMjhKaW84MjJQS1k3WXVYdkJfTURodFpIREY3UEphbTZ0U0xkTjJHNWFlQWtZQzNiWDRHZEZN?oc=5) (이코노미트리뷴)
- 12-01 13:51 [삼성전자, 내년 CES 2027서 자체 개발 휴머노이드 첫 공개 - 위런치](https://news.google.com/rss/articles/CBMiZEFVX3lxTE5FMjJoLUtBMElsNndERWctWU9yVTZyQXI0SWEyeG1YMUZBT0JRU2ZqZ29LdkdHSDVRS2FzUVU3UnE2VFVkbDQyZy1MS3pWakF1dExFdXNGZjQyYjNnSlRuSE9QMWU?oc=5) (위런치)

**바이오**
- 12-01 15:34 [[주가] 12월 1일 주요 제약·바이오·기기 5% 변동 현황 - 프롬바이오 상한가 - 메디파나뉴스](https://news.google.com/rss/articles/CBMia0FVX3lxTE0tZ29WZDFkMk96RDJRYXA3OVlORnhSelFjdzd4eXBRalp0dmZXeXlaX2dKWWRvOGpkSExxOW90YnQtY2xpT3FwZGYzTS1rVC1aczZRSndHMHBVVm9SMkkyWmJhS1QzZ3JINkNr?oc=5) (메디파나뉴스)
- 12-01 13:52 [증거금 31조원 몰린 SK바이오팜…공모주 열풍 뒤 주가가 남긴 교훈 [그때 그 주식] - https://www.theconnectmoney.com/](https://news.google.com/rss/articles/CBMiYEFVX3lxTE1rNVRkMHRDWktDV1dPcVJzSFgyN0ZFOTdxY0wwZnZnNzN4Z2xvWEtyVUlNT2NuYmpYSkVTak9tUk5CZDhaelQ2Zks2SktFck5kNHUyYm14QXZ3a1c3aUI3QQ?oc=5) (https://www.theconnectmoney.com/)

**로봇**
- 12-01 15:53 [삼성·LG 휴머노이드 CES 출격…'일하는 로봇' 경쟁 본격화 - 아이뉴스24](https://news.google.com/rss/articles/CBMiS0FVX3lxTE45UlNkbUxxc0loNEM4UnFjSG9SS0JvaVN3NVVGRUk1ZUxyNGdzU2twTUJKU0JkbGVoNjJyYUFOR0xjWWVTYmZpdXhfdw?oc=5) (아이뉴스24)
- 12-01 15:51 [LG전자, CES 2027서 휴머노이드 '클로이드' 첫 공개 - 서울파이낸스](https://news.google.com/rss/articles/CBMiakFVX3lxTFB0ZGM0Q19leGJ0bUdvQWFFTWtiNnRjeVRfaG9uMWJrTmtGVHdwUEtVaFItYTBpUzVId3NfU25ZNVRidU9heWRJWjRuRFVpV2tBMGdWZGl0ZTNIWjRxemgtODJHSzNXMnVGbnc?oc=5) (서울파이낸스)

**화장품**
- 12-01 13:41 [11월 화장품 수출, 14.5억달러(+53%)... 누계 139억달러로 작년 실적 25억달러 초과 - CNC NEWS](https://news.google.com/rss/articles/CBMiYkFVX3lxTE52Nl9lREpiZk9aM1VDNDllUEZISWJhOVpPeG12VUxOY2RQbjAwYXdkeVZlamliV1ZqYXczRmhXRDh1STBUeWg1eUdVcGFfNnRyNnlxLWhmTzk2WFprMVZPa1ln?oc=5) (CNC NEWS)
- 12-01 10:33 [글로벌 뷰티가 찾는 K-화장품…코스맥스 '실적 반등' - 경제타임스](https://news.google.com/rss/articles/CBMiWEFVX3lxTE9FXy1sOUlTeDdRbTZHQThvMlk2bFNKdkIzaklHeG5CUWl6c0hab1Y5XzFNeDRtM1NpSzlDZmxoR0dmNFdjMWZfNkRWYnZCWVFmSi1zNVBDcE0?oc=5) (경제타임스)

**이차전지**
- 12-01 14:09 [앤로보틱스, 삼성 '휴머노이드 24시간 가동' 열쇠 쥐었다…로봇 배터리 자동교체 특허 등록 '완료' - 프라임경제](https://news.google.com/rss/articles/CBMibEFVX3lxTE0wNG10Y01SWEJ2NVpDQmtQdnUtQTZGTW0xWGtKUEhGclZMWkw5Rm5FcVNFRTVvNXpCZWVpVDhfa1htY3Y5UmRLNmVGVWtLenNRUUZVUUVaOGpNcS1ROW5BX0xMV1RDdkpkRDBEaw?oc=5) (프라임경제)

**지정학·원자재**
- 해당 키워드로 확보한 기사가 없습니다.

**금융 불안**
- 해당 키워드로 확보한 기사가 없습니다.

**정책금융**
- 12-01 16:00 [이억원 "내년 AI 산업에 국민성장펀드 등 10조 이상 지원" - 뉴시스](https://news.google.com/rss/articles/CBMiYEFVX3lxTE1vT0JrdllNeWoyQWs1U1F1RHRTVVZPN2dZTkVha1RCUDdocU9QX0I5cEhmQVM0b3dneDlGSWNlZFJ2VkhvZGZabGl4NkdKQlJreFh4Q3daeEdMelZOXzB6T9IBeEFVX3lxTFBtV2Zha2pxc05CQXAwS2ZRbWlMNUF3REt5VE5FcjM0ZmdhOE1HbDhwUWFUaTUyN2dySU93eGhrWkhMZ1RQREJQcmRPVU9MX2ZlY09xLXpwdVRWRUtBbFZ3WUtDUGVXOTFiMDhCRjc5Z3A3d09EdzY1Vg?oc=5) (뉴시스)

**지수 마감**
- 12-01 15:54 [3% 넘게 뛰던 코스피, 상승폭 반납…코스닥은 결국 '파란불' - 더팩트](https://news.google.com/rss/articles/CBMiVEFVX3lxTE1zSWlsdTh0TmpzRm44YXoxQmlNZXVJRXFZcTJ5MHhWWDg2S1RmWWNEWUdWMDlldndnalJzOEhkZ1AxMks5QmVYZm5SLWZzdFo1N0hEQ9IBVEFVX3lxTE1zSWlsdTh0TmpzRm44YXoxQmlNZXVJRXFZcTJ5MHhWWDg2S1RmWWNEWUdWMDlldndnalJzOEhkZ1AxMks5QmVYZm5SLWZzdFo1N0hEQw?oc=5) (더팩트)

**휴머노이드**
- 12-01 15:51 [LG전자, CES 2027서 휴머노이드 '클로이드' 첫 공개 - 서울파이낸스](https://news.google.com/rss/articles/CBMiakFVX3lxTFB0ZGM0Q19leGJ0bUdvQWFFTWtiNnRjeVRfaG9uMWJrTmtGVHdwUEtVaFItYTBpUzVId3NfU25ZNVRidU9heWRJWjRuRFVpV2tBMGdWZGl0ZTNIWjRxemgtODJHSzNXMnVGbnc?oc=5) (서울파이낸스)

**증시 안정 정책**
- 12-01 15:38 [신한증권, 12월 코스피 4,600∼6,100 전망…"증안펀드, 악순환 멈출 계기" - 연합뉴스](https://news.google.com/rss/articles/CBMiW0FVX3lxTE43WTA3Z2hqVjNYR0dGcmpDNVM0THU0ZXJoNC1XXzU5VFNlTzYzRW5vQ2hpbGNKLUNmNUZuWXd5WFJsT19mek9vMUFqTGRyVGNGM1VjU2dZcXNVSDDSAWBBVV95cUxNbUF4QVBJWWtLenlzaEpfSWR2R082RE5VX1YzV3o4YTNKajU3QmdSTUtMeVI5QkxzSFZDdHZPeWU4aDRQelNVMllybVRPc2xCYnk5dFBEZ1M1TGJlNmM2N24?oc=5) (연합뉴스)

**통신 인프라**
- 12-01 08:07 [AI 열풍에 광통신장비도 '품귀'...납기 18개월까지 늘어 - 디일렉](https://news.google.com/rss/articles/CBMiZkFVX3lxTE16c3BVZHFIcTZCWllTVUVjZEpQRE1jZXRtYjJvV09oaThYbTVrLWRXUkRsOVpxV2lCRWxEYjA3dzBtaHZiUTRqQkFwUEhqcFdvTzV6NHZ1MnI4WXZQZnR4Tml3M29yZw?oc=5) (디일렉)

- 변동 점검: [코스피](https://finance.yahoo.com/quote/%5EKS11/history/) 2026-11-30 +6.21% (초기 알림 기준 ±2%). 원인 설명을 자동으로 붙이지 않았습니다.
- 변동 점검: [코스닥](https://finance.yahoo.com/quote/%5EKQ11/history/) 2026-11-30 +3.89% (초기 알림 기준 ±2%). 원인 설명을 자동으로 붙이지 않았습니다.

## 사후 자동 수집 범위와 누락

- 24시간 창 안의 중복 제거 기사: 122개. 자동 선정 후보: 4개. 위 주요 뉴스는 별도로 출처를 대조했습니다.
- 시간창 밖에서 제외한 RSS 항목: 550개. 수집 실패 피드: 0개.
- 원문 문장 표시: 4개. 자동 번역 검토 통과: 0개. 번역 보류: 0개. 선택·번역 검사 제외 기록: 0개.
- 선택 기사 중 본문 확보: 0개.
- RSS는 최신 일부 기사만 제공합니다. Google News 검색 결과도 전체 기사를 보장하지 않습니다.
- 제목만 확보한 기사는 제목으로 표시합니다. 지금 다시 조회한 기사는 당시 마감 시각 뒤에 수정됐거나, 검색 서비스가 마감 뒤에야 목록에 반영했을 수 있습니다.
- 추가 자료는 위 항목별 수집 상태와 시간 확인 여부를 따릅니다.

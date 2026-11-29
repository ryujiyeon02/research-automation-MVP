# 데이터 소스 / Data sources

| 영역 / Area | 소스 / Source | 사용 / Use |
|---|---|---|
| 뉴스 / News | 매경·한경·SBS, BBC·NYT·CNBC, Google News RSS | 제목·링크·게시 시각 / titles, links, timestamps |
| 기사 / Articles | 공개된 언론사 HTML / public publisher HTML | 일부 본문·문장 발췌 / selected bodies and excerpts |
| 주요 지수 / Indices | Yahoo Finance 일봉 / daily charts | 보조 가격 데이터 / supplementary prices |
| 금리 / Rates | FRED 공식 시리즈 HTML / official series pages | 10년·3년 국채, 정책금리 상단 / 10Y, 3Y Treasury, target upper bound |
| 업종·종목 / Sectors, stocks | 메리츠 조회 API / Meritz read APIs | 정규장 수정종가, 일별 투자자 수급 / regular closes, daily flows |
| 동적 후보 / Discovery | 한투 종목 마스터·상승률 순위 / KIS master and rise ranking | 종목명 사전·현재 후보 / name dictionary, current candidates |
| 국내 공시 / Korean filings | OpenDART, DART 공개 접수 목록·본문 / receipt clock and public viewer | 시각 대조·원문 표 추출 / time checks, source rows |
| 미국 공시 / US filings | SEC EDGAR | 10-K·10-Q·8-K 목록·원문 / lists and originals |
| 경제 일정 / Calendar | Investing.com, BEA 공식 ICS / official ICS | 향후 14일 발표 예정 시각 / upcoming releases |

## 경계 / Boundaries

- Google News는 기사 발견용이며 불투명한 검색 링크를 원문 본문으로 간주하지 않습니다. / Google News is for discovery; an opaque search link is not article content.
- RSS·본문·공시에는 게시/접수 시각과 실제 수집 시각을 따로 둡니다. 현재 조회한 과거 자료를 완전한 당시 스냅샷으로 주장하지 않습니다. / Publication/receipt and collection times are separate; present-day history is not a guaranteed point-in-time archive.
- Investing.com 시간대는 동일 이벤트의 KST/UTC 응답으로 대조합니다. 발표 실제값은 일정 표 입력에서 제외합니다. / Matching KST/UTC events verify timezones; released actual values are excluded from calendar records.
- FRED 페이지 갱신이 마감 이후면 참고로만 표시합니다. / A FRED update after cutoff is reference-only.
- DART 접수 시각 미확인은 참고 목록으로 분리합니다. / Filings without confirmed receipt times remain references.
- 전체 KRX 수급·ECOS 및 인과 주장 전체의 FRED 교차검증은 연결하지 않았습니다. / Whole-market KRX flows, ECOS and complete causal-claim cross-checking with FRED are not connected.
- 접근 거부·시간초과·빈 응답은 실패/미확보로 남깁니다. 유료벽을 우회하거나 누락 수치를 만들어 넣지 않습니다. / Denials, timeouts and empty responses remain missing; no paywall bypass or invented data.

공식 안내 / Official references: [OpenDART](https://opendart.fss.or.kr/guide/main.do), [SEC APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces), [KIS examples](https://github.com/koreainvestment/open-trading-api), [BEA schedule](https://www.bea.gov/news/schedule), [calendar](https://kr.investing.com/economic-calendar).

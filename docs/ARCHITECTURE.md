# 아키텍처 / Architecture

[한국어 소개](../README.md) · [English overview](../README.md#english)

## 실행 경로 / Execution paths

일일 브리핑과 인과 주장 추출은 별도 경로입니다. 수급·가격·공시 표는 결정론적 코드로 정리하며, 일일 브리핑의 뉴스 요약이 인과 주장 DB에 자동 반영되지는 않습니다.

Daily briefing and causal-claim extraction are separate paths. Deterministic code processes prices, flows and disclosure tables; news summaries do not automatically enter the causal-claim database.

| 단계 / Stage | 입력 → 출력 / Input → output | Python |
|---|---|---|
| 진입 / Entry | 거래일·지역 → 정보 마감 / session, region → cutoff | `scripts/daily_brief.py` |
| 뉴스 / News | RSS XML → 게시 시각으로 거른 기사 목록 / time-filtered articles | `collectors/news.py` |
| 본문 / Articles | 공개 HTML → 정제 본문·짧은 발췌 / public HTML → text, excerpts | `collectors/articles.py` |
| 시장 / Market | 일봉·FRED HTML → 지표 표 / daily bars, rates → indicator table | `collectors/market_snapshot.py`, `rates.py` |
| 업종 / Sectors | 설정·종목 마스터·순위 → ETF·종목 수익률 / config, master, ranking → returns | `collectors/sector_board.py`, `stock_discovery.py` |
| 수급 / Flows | 메리츠 일별 응답 → 투자자별 순매수 / daily response → investor net purchases | `collectors/flows.py`, `meritz.py` |
| 공시 / Filings | 목록 JSON·접수 시각·ZIP/HTML → 원문 표 행 / list, clock, document → source rows | `collectors/dart.py`, `disclosure_facts.py` |
| 일정 / Calendar | 캘린더 HTML·ICS → KST 예정 이벤트 / HTML, ICS → KST events | `collectors/calendar.py` |
| 뉴스 추론 / News inference | 발췌 → 문장 ID·번역·판정 / excerpt → IDs, translations, decisions | `briefing.py`, `llm/llama_cpp.py` |
| 조립 / Assembly | 뉴스·시장·추가 항목 → Markdown / news, market, context → Markdown | `brief_context.py`, `sector_render.py`, `briefing.py` |
| 주장 추출 / Claims | 문서 → 구조화 후보·근거·의미 판정 / document → candidates, evidence, review | `cli.py`, `models.py`, `llm/review.py`, `llm/rules.py` |
| 보존 / Retention | 문서·미검증 주장·수치 → SQLite / documents, unverified claims, observations → SQLite | `db.py` |
| 예약 / Scheduler | Mac launchd → 일자·지역별 단일 실행 / one run per date, region | `scripts/install_brief_schedule.py`, `scheduled_brief.py` |

표의 짧은 경로는 `research_automation/` 아래에 있습니다. `models.py`는 데이터 구조와 형식을 검사하며 경제적 진실성을 검증하지 않습니다. 원본과 파싱 전 응답은 Git에서 제외한 `data/`에 보존합니다.

Short module paths are under `research_automation/`. `models.py` validates structure and types, not economic truth. Originals and pre-parsing responses are archived in ignored `data/` directories.

## 모델과 자원 / Model and resources

llama.cpp 서버는 로컬 주소에만 열리고 동시 요청 1개·CPU 스레드 2개·컨텍스트 4096으로 제한됩니다. 별도 학습은 없으며 끝나면 서버를 종료합니다. Metal 가속의 GPU 사용률까지 이 설정으로 제한되는 것은 아닙니다.

The llama.cpp server binds to loopback with one parallel slot, two CPU threads and a 4096-token context. No training runs; the server exits after use. These settings do not cap Metal GPU utilization.

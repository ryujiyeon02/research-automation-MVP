# 시세·수급 기준 / Price and flow conventions

## 한국 가격 / Korean prices

메리츠 국내 일봉은 `mrkt_div_code=TJ`, `exch_use_yn=Y`로 KRX 정규장을 선택합니다. 업종 비교는 수정종가로 전일 및 5거래일 수익률을 계산합니다. ETF는 업종 지수 자체가 아니며 지정 대표 종목은 시총 순위가 아닙니다.

Meritz daily requests use `mrkt_div_code=TJ` and `exch_use_yn=Y` for the KRX regular session. Sector comparisons calculate daily/five-trading-day returns from adjusted closes. An ETF is not the sector index itself; representatives are not a market-cap ranking.

거래량은 KRX·NXT 통합 범위이므로 KRX 단독 거래량·거래대금으로 해석하지 않습니다. 단순 `J` 가격은 애프터마켓 체결과 섞일 수 있습니다.

Volume covers KRX and NXT together and is not treated as KRX-only volume or turnover. A simple `J` request can mix in after-market executions.

## 수급 / Investor flows

수급은 `from=to`로 하루씩 조회하고 요청 날짜와 필수 필드를 확인합니다. 원자료 금액 단위는 백만원(`KRW mn`)이며 보고서의 억원은 100으로 나눕니다. +는 순매수, -는 순매도입니다. 빈 값은 0으로 바꾸지 않습니다.

Flows are queried one day at a time with `from=to`, checking dates and required fields. Amounts are in KRW millions; divide by 100 for KRW 100-million units shown in Korean reports. Positive means net buying; negative means net selling. Missing values are not zero.

## 시각과 비교 / Timing and comparison

주요 지수는 완료된 일봉을 사용하고, 환율·달러인덱스는 완료된 UTC 일봉만 사용하므로 관측일이 늦을 수 있습니다. 제공자별 조정 방식·세션·투자자 분류가 다를 수 있어 서로 다른 응답을 무조건 같은 값으로 취급하지 않습니다.

Indices use completed daily bars; FX and the dollar index use completed UTC days and may lag. Adjustment methods, sessions and investor classifications can differ by provider; responses are not presumed interchangeable.

현재 한투 상승률 목록은 후보 발견용이며 과거 당시 순위의 재현이 아닙니다. 과거 급등 확인은 요청 거래일 종가로 따로 계산하며 탐색한 후보 범위에 한정됩니다.

Current KIS rise rankings nominate candidates, not historical rankings. Requested-session surge returns are calculated separately and cover only the examined candidates.

# SEC 접근 / SEC access

SEC는 API 키 대신 실제 프로젝트명·연락처를 포함한 `SEC_USER_AGENT`를 설정합니다. 규격에 맞는 헤더가 있어도 IP·네트워크·보안 정책에 따라 403이 발생할 수 있으므로 자동 수집 성공을 보장하지 않습니다.

SEC access uses a `SEC_USER_AGENT` with a real project identity and contact rather than an API key. A valid header does not guarantee access: IP, network or security policy may still produce 403 responses.

```bash
uv run python -m research_automation sec-list --cik 320193 --forms 10-K,10-Q,8-K --limit 3
uv run python -m research_automation sec-ingest --cik 320193 --forms 10-K,10-Q,8-K --limit 3
```

`submissions` JSON은 목록·메타데이터입니다. `collectors/sec_edgar.py`가 CIK·접수번호·파일명으로 원문 URL을 만들고 본문을 별도로 받습니다.

The submissions JSON contains lists and metadata. `collectors/sec_edgar.py` constructs original URLs from CIK, accession number and document filename, then separately fetches the body.

## 브라우저 저장본 / Browser-saved snapshot

직접 호출이 거부될 때는 공식 submissions JSON 전체와 필요한 원문 HTML을 같은 폴더에 저장한 뒤 가져올 수 있습니다. 원본 URL 주석과 파일 일치를 검사하지만 진본 인증은 아닙니다. 브라우저 저장 단계는 수동 작업이며 무인 정기 수집으로 표시하지 않습니다.

If direct requests fail, save the complete official submissions JSON and original HTML into one directory and import them. Source-URL annotations and file consistency are checked, but this is not authenticity certification. Saving in the browser is manual, not unattended collection.

```bash
uv run python -m research_automation sec-list --cik 320193 --forms 10-K,8-K --limit 2 --browser-dir data/sec_browser
uv run python -m research_automation sec-ingest --cik 320193 --forms 10-K,8-K --limit 2 --browser-dir data/sec_browser
```

공식 API / Official API: [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces).

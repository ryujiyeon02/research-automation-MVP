# 인과 주장 검토 / Causal-claim review

## 처리 / Processing

`extract-claims`는 관련 문단 선택 → 구조화 추출 → 형식 검사 → 근거 대조 → 규칙·의미 검토 → 후보·판정 보존으로 실행됩니다. 기본 모델은 설정된 로컬 llama.cpp 서버입니다.

`extract-claims` selects relevant text, extracts structured candidates, validates their shape and evidence, applies rules/semantic review, and archives candidates and decisions. The default backend is the configured local llama.cpp server.

## 근거 대조 / Literal evidence

공백·대소문자·따옴표 표기와 상표 기호를 제한적으로 정규화한 뒤 실제 모델 입력에 근거 문장이 있는지 확인합니다. 빈 근거를 통과시키지 않으며 숫자·부호·통화·단위·부정 표현을 삭제하거나 동등하다고 추정하지 않습니다. 원문과 응답은 그대로 보존합니다.

Evidence is checked against the actual model input after limited normalization of whitespace, case, quote typography and trademark marks. Empty evidence fails. Numbers, signs, currencies, units and negation are not erased or presumed equivalent. Originals remain unchanged.

## 의미 검토 / Semantic review

`llm/review.py`는 문장 번호를 원문 위치와 연결하고 `llm/rules.py` 규칙을 적용합니다. 불명확한 경우 후보의 일부 속성을 숨긴 채 원문 속성을 읽게 한 후 Python이 대조합니다. 원인·결과 역할, 방향, 범위, 조건·기간, 전망 여부, 전달 경로를 검사합니다.

`llm/review.py` maps sentence IDs to source positions and applies `llm/rules.py`. For unclear cases, the model reads source attributes while selected candidate attributes are hidden; Python compares the results. Checks cover cause/effect roles, direction, scope, conditions/periods, modality and channels.

- `supported`: 모델·규칙상 지지된 후보 / model/rule-supported candidate.
- `rejected`: 모순으로 제외 / rejected for a detected contradiction.
- `held`: 불확실·오류·예산 초과로 보류 / held for uncertainty, errors or context limits.

형식·연결 오류의 재시도는 제한하며, 통과할 때까지 반복하지 않습니다. 원본 응답·입력·제외 이유와 파이프라인 연결은 `data/llm_runs/`에 남깁니다. 저장된 응답의 재생에는 추가 모델 호출이 필요하지 않습니다.

Retries for format/connection failures are bounded; rejected claims are not repeatedly queried until accepted. `data/llm_runs/` retains raw responses, inputs, reasons and pipeline links. Replaying saved responses needs no new model call.

## 저장과 한계 / Storage and limits

기본은 `candidate_only`입니다. `--store-model-supported`를 명시한 때에만 통과 후보를 `reported_claim`으로 DB에 넣습니다. 원문 근거의 존재·모델 통과는 인간 검수나 경제적 인과 검증을 뜻하지 않습니다.

The default is `candidate_only`. Only explicit `--store-model-supported` writes supported candidates as `reported_claim`. A quotation or model pass is not human review or verified economic causality.

선택 저장 시 `claim_nodes`와 `claim_edges`도 함께 반영합니다. 같은 문서의 같은 표기만 노드를 공유하며, 설명 문구 하나를 자동으로 잘라 확인되지 않은 간선을 만들지 않습니다. `claim-graph --document-id <ID>`가 노드, 관계, 원문 근거, 출처를 JSON으로 출력합니다.

Opt-in storage writes `claim_nodes` and `claim_edges` in the same transaction. A shared label within one document shares a node. Free-text transmission descriptions do not create additional edges. `claim-graph --document-id <ID>` returns nodes, relationships, evidence, and sources as JSON.

동일 기반 모델은 같은 오해를 반복할 수 있고, 규칙은 정상 주장도 과도하게 제외할 수 있습니다. 독립 정답 집합 없이 Precision·Recall이나 전체 오류 차단률을 주장하지 않습니다.

The same base model can repeat an error, and strict rules can reject valid claims. No general Precision/Recall or complete-error-filtering claim is made without independent labels.

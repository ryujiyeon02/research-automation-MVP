# 로컬 모델 / Local model

Qwen3-4B-Instruct-2507 Q4_K_M 기본 모델과 `mjun/Qwen3-4B-KRX-Finance` 한국어 금융 LoRA를 llama.cpp에서 사용합니다. 추가 학습 없이 어댑터만 변환합니다. 다운로드 리비전·크기·SHA256은 `scripts/prepare_krx_model.py`에 고정합니다.

llama.cpp runs the Qwen3-4B-Instruct-2507 Q4_K_M base with the Korean financial LoRA `mjun/Qwen3-4B-KRX-Finance`. Only the adapter is converted; no training is performed. Revisions, sizes and SHA256 hashes are pinned in `scripts/prepare_krx_model.py`.

## 준비 / Preparation

```bash
uv sync --extra dev
brew install llama.cpp
uv run python -m scripts.prepare_krx_model
```

모델 파일은 Git에서 제외한 `data/models/krx-finance-4b/`에 둡니다. 기본 GGUF 약 2.5GB, 원본 어댑터 약 264MB와 변환본 약 132MB가 필요합니다. 다음 변환 도구 환경은 임시 공간을 추가 사용합니다.

Weights stay in ignored `data/models/krx-finance-4b/`. The base GGUF is about 2.5GB; the source adapter is about 264MB and the converted file about 132MB. Conversion dependencies require additional temporary space.

```bash
git clone --filter=blob:none --no-checkout https://github.com/ggml-org/llama.cpp.git data/model_tools/llama.cpp
git -C data/model_tools/llama.cpp checkout 786da85942d22520a5384a7a8f447422a6b4994e
uv venv --python python3.11 data/model_tools/venv
cd data/model_tools/llama.cpp
uv pip install --python ../venv/bin/python -r requirements/requirements-convert_lora_to_gguf.txt
../venv/bin/python convert_lora_to_gguf.py ../../models/krx-finance-4b/adapter --base-model-id Qwen/Qwen3-4B-Instruct-2507 --outtype f16 --outfile ../../models/krx-finance-4b/adapter.gguf
```

## 실행 / Run

프로젝트 루트로 돌아와 실행합니다. / Run from the project root.

```bash
uv run python -m scripts.local_krx
```

서버는 localhost에만 열리고 CPU 스레드 2개·컨텍스트 4096·동시 요청 1개로 제한합니다. 끝나면 종료해 메모리를 해제합니다. Metal GPU 사용률까지 제한하는 설정은 아닙니다.

The server binds to localhost with two CPU threads, a 4096-token context and one parallel request. Stop it to release memory; these settings do not cap Metal GPU utilization.

별도 터미널에서 실제 DB의 문서 ID로 추출합니다. 기본은 후보 보존입니다. / In another terminal, use a real document ID from your database. The default archives candidates only.

```bash
uv run python -m research_automation extract-claims --document-id 1 --max-chars 1200
```

일일 브리핑 명령은 서버를 필요한 동안만 실행하고 끝나면 종료합니다. 뉴스 선별, 한국어 요약과 원문 대조에서는 Qwen3 기본 모델을 사용하며 실행 기록의 어댑터 `scale`은 `0.0`입니다. 07시 미국판의 금리 해설 주제 선택과 16시 한국판의 업종 해설 자료 선택에는 금융 LoRA를 복구해 사용합니다. Python이 실제 수치와 근거를 연결해 문장을 조립합니다.

The daily command starts a server for the run and stops it afterward. News selection, Korean summaries, and source review use base Qwen3 with adapter `scale` set to `0.0` in the audit. The workflow restores the finance LoRA for topic selection in the 07:00 US rates commentary and for evidence selection in the 16:00 Korean sector commentary. Python assembles the text from observed values and checked sources.

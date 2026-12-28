# Phase1 TASK A5 - 테스트 초안 Gen/Eval 파이프라인

자연어 요구사항을 넣으면 단위 테스트와 Gherkin 시나리오 초안을 만들고, 실제로 결함을 잡는지까지 검증한다.

```
요구사항 → [1. 생성] → [2. 비평] [3. 평가] [4. 실행 검증] → 판정(코드)
                ↑                                              │
                └────────── REJECT면 1번만 수정 ───────────────┘
```

| 단계 | 누가 | 아는 것 | 하지 않는 것 |
|---|---|---|---|
| 1. 생성 | LLM 세션 A | 요구사항, 공개 API | 구현 코드 작성 |
| 2. 비평 | LLM 세션 B | 요구사항, 공개 API, 초안 | 채점, 판정 |
| 3. 평가 | LLM 세션 C | 요구사항, 공개 API, 초안과 작성자의 질문, 루브릭 | 판정, 가중 평균 계산 |
| 4. 실행 검증 | 코드 | 초안, 정답 구현, 결함 목록 | - |

2~4는 서로의 결과를 모르므로 동시에 실행한다. 모든 LLM 세션은 `CLAUDE.md`, 메모리, 도구 없이 새로 시작한다.

## PASS 조건 (코드가 판정)

1. 요구사항에 없는 규칙이 0개
2. 루브릭 가중 평균 3.5 이상 (`rubric.yaml`)
3. Gherkin 문법이 맞고, 단위 테스트가 정답 구현에서 모두 통과하고, 결함을 넣으면 모두 실패

## 파일 위치

| 구성 요소 | 위치 |
|---|---|
| 파이프라인 | `pipeline.py`(흐름, 판정), `steps.py`(단계별 입력), `validate.py`(실행 검증), `llm.py`, `report.py` |
| 프롬프트 | `prompts/` |
| 스키마 | `contracts.py` (LLM 출력의 형식을 코드로 검사하고, 깨졌으면 멈춘다) |
| 루브릭 | `rubric.yaml`(축, 가중치, 1/3/5점 기준), `rubric.py`(가중 평균 계산) |
| 실행 기록 | `runs/` (대표 실행 2개) |

## 실행

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # 처음 한 번
.venv/bin/python pipeline.py briefs/team-score.json        # 순수 도메인 로직
.venv/bin/python pipeline.py briefs/live-score-sync.json   # 외부 의존(ESPN API, 저장소, 알림)
```

결과는 `runs/<날짜-시각>-<주제>/run-log.md`에 남는다. 단계별 프롬프트와 답도 같은 폴더에 있다.

## 새 주제 추가

- `briefs/<주제>.json`: 요구사항, 공개 API, 쓸 수 있는 라이브러리
- `targets/<주제>/`: 정답 구현과 `mutants.yaml`(넣을 결함)
- `rubric.yaml`과 `prompts/`는 그대로 쓴다

## 한계

- 외부 의존은 가짜로 대신한다. ESPN API를 실제로 호출하지 않으므로 응답 형식이 맞는지는 알 수 없다.
- Gherkin은 문법만 검사하고 실행하지 않는다.
- `mutants.yaml`에 없는 종류의 결함을 잡는지는 알 수 없다.

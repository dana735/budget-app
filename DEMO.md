# 🎬 시연 순서 (DEMO)

용돈 기입장 프로그램(budget_app)을 처음 받아서 **7단계로 직접 실행해 보는 순서**입니다.
자세한 설명과 실제 실행 화면 전체는 [README.md](README.md)에 있습니다.

## 준비

```bash
git clone https://github.com/dana735/budget-app.git
cd budget-app
python --version        # 3.10 이상이면 준비 끝
```

외부 라이브러리 설치는 필요 없습니다.

## 7단계 따라 하기

| 단계 | 명령 | 확인할 것 | README 화면 |
| --- | --- | --- | --- |
| 1 | `python -m budget_app --help` | 전체 명령 목록 (모든 명령에 `-help` 사용 가능) | 1. 실행 방법 |
| 2 | `python -m budget_app add` | 질문에 하나씩 대답 → `[저장 완료] id=TX-000001`. 틀린 값을 넣으면 `[오류]`·`[힌트]` 를 보여 주고 다시 물어봄 | 2장 ① |
| 3 | `python -m budget_app import --from sample_import.csv` | 연습 거래 가져오기 → `imported=5, skipped=2` 와 건너뛴 줄의 이유 | 2장 ⑨ |
| 4 | `python -m budget_app list --limit 3` | 최신순으로 정렬된 거래 표 | 2장 ② |
| 5 | `python -m budget_app search --category food` | 조건에 맞는 거래만 최신순으로 | 2장 ③ |
| 6 | `python -m budget_app budget set --month 2024-01 --amount 200000` 다음 `python -m budget_app summary --month 2024-01` | 총 수입·총 지출·잔액·지출 TOP + 예산 사용률과 **초과 경고** | 2장 ④⑤ |
| 7 | `python -m budget_app update --id 1 --memo "저녁"` 다음 `python -m budget_app delete --id 99` | 수정 이전/이후 비교, 없는 id 는 `[오류] 없는 데이터입니다` + 종료 코드 3 | 2장 ⑦⑧ |

## 더 해 볼 것

| 명령 | 확인할 것 |
| --- | --- |
| `python -m budget_app search --q 월세` | 메모에 "월세"가 들어간 거래만 |
| `python -m budget_app export --out jan.csv --month 2024-01` | 2024년 1월 거래가 `jan.csv` 로 저장됨 (엑셀로 열림) |
| `python -m budget_app export --out all.csv` | 기간 조건이 없으면 `[오류]` + `[힌트]` |
| `python -m budget_app category remove food` | 사용 중인 카테고리는 삭제가 막힘 |
| `python -m budget_app backup` | `data/backups/` 에 타임스탬프 zip 백업 |
| `python -m budget_app category add snack` 다음 `python -m budget_app category remove snack` | 안 쓰는 카테고리는 추가·삭제가 잘 됨 |
| `data/app.log` 열어 보기 (터미널에 `data/app.log` 입력 → 메모장으로 열림) | `@log_execution` 데코레이터가 남긴 기록: 시작·완료·실패와 걸린 시간(ms). 오류 난 명령은 `WARNING 실패` 로 남음 |

## 참고

- 실행한 뒤 `data/transactions.jsonl` 을 열어 보면 거래가 JSONL 로 한 줄에 하나씩 저장된 것을 볼 수 있습니다.
- `data/` 폴더는 실행할 때 자동으로 만들어지는 개인 데이터라 `.gitignore` 로 저장소에서 제외했습니다.
- 처음부터 다시 해 보고 싶으면 `data` 폴더를 지우고 1단계부터 다시 하면 됩니다.
- 옵션은 `--limit` 처럼 쓰고, `-limit` 처럼 대시 하나로 써도 됩니다. `-m` 의 `-` 는 빼기, `budget_app` 의 `_` 는 밑줄입니다.

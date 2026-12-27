# 🎬 시연 순서 (DEMO)

용돈 기입장 프로그램(budget_app)을 처음 받아서 **7단계로 직접 실행해 보는 순서**입니다.
자세한 설명과 실제 실행 화면 전체는 [README.md](README.md)에 있습니다.

## 준비

```bash
git clone https://github.com/dana735/budget-app.git
cd budget-app
python --version        # 3.10 이상이면 준비 끝
```🎬 시연 순서 (DEMO)

용돈 기입장 프로그램(budget_app)을 처음 받아서 직접 실행해 보는 순서와, 실행하면서 무엇을 확인하면 되는지를 정리한 문서입니다. 자세한 설명과 실제 실행 화면 전체는 README.md에 있습니다.

이 과제의 핵심

"이번에 만드는 건 콘솔 가계부인데, 제너레이터 스트리밍, 데코레이터 분리, 타입 힌트까지 구조를 제대로 챙깁니다." "'작은 서비스'란 기능이 많은 게 아니라 예외 상황에서도 데이터가 안전한 것을 말합니다." — 과제 미션 소개

핵심 말	뜻	시연에서 확인하는 곳	과제 목표
콘솔 가계부	버튼 화면(GUI) 없이 터미널에서 명령어로 쓰는 프로그램(CLI). 데이터는 파일에 영구 저장	7단계 전체, data/transactions.jsonl	① 파일 저장·CRUD
구조를 제대로	한 파일에 몰아넣지 않고 역할별 모듈로 나눔 (CLI / 서비스 / 저장소 / 모델)	budget_app/ 폴더의 파일들	② 클래스·모듈 구조
제너레이터 스트리밍	파일을 한 번에 다 읽지 않고 yield 로 한 줄씩 흘려서 읽기	list, search, summary (README 7-3, 8장)	③ yield
데코레이터 분리	오류 처리·실행 기록·시간 측정 같은 공통 일을 @ 포장지로 따로 뺌	[오류]/[힌트] 메시지, data/app.log	④ 데코레이터
타입 힌트	함수가 무엇을 받고 무엇을 돌려주는지 적어 둔 계약서 (text: str, -> int)	코드 파일 (README 7-5)	⑤ 타입 힌트
데이터가 안전	틀린 입력은 다시 묻고, 없는 id 는 막고, 수정·삭제는 임시 파일로 원자적 교체	일부러 틀려 보기, update/delete	전체
준비
bash
git clone https://github.com/dana735/budget-app.git
cd budget-app
python --version        # 3.10 이상이면 준비 끝

외부 라이브러리 설치는 필요 없습니다. 이미 받아 둔 컴퓨터라면 VS Code 에서 폴더를 열고 Sync Changes 로 최신 상태를 받습니다.

명령어 읽는 법
text
python -m budget_app   list    --limit   10
└─── 프로그램 실행 ───┘ └명령┘  └옵션┘   └값┘
부분	뜻
명령 (add, list, search …)	무엇을 할지
옵션 (--limit, --month …)	어떤 조건으로 할지. 앞에 -- 가 붙음
값 (10, 2024-01 …)	그 조건의 내용
옵션	뜻	옵션	뜻
--limit	최대 개수	--month	달 (YYYY-MM)
--from	~부터 / ~에서(파일)	--to	~까지
--category	분류	--type	income(수입) / expense(지출)
--q	메모에서 찾을 말	--tag	태그
--top	상위 몇 개	--amount	금액
--id	거래 번호 (12 만 써도 됨)	--out	내보낼 파일 이름

python -m budget_app --help 를 치면 쓸 수 있는 명령 11개와 예시가 나오고, python -m budget_app list -help 처럼 명령마다 사용법도 볼 수 있습니다.

7단계 따라 하기
단계	명령	확인할 것	README 화면
1	python -m budget_app --help	전체 명령 목록 (모든 명령에 -help 사용 가능)	1. 실행 방법
2	python -m budget_app add	질문에 하나씩 대답 → [저장 완료] id=TX-000001. 틀린 값을 넣으면 [오류]·[힌트] 를 보여 주고 다시 물어봄	2장 ①
3	python -m budget_app import --from sample_import.csv	연습 거래 가져오기 → imported=5, skipped=2 와 건너뛴 줄의 이유	2장 ⑨
4	python -m budget_app list --limit 3	최신순으로 정렬된 거래 표	2장 ②
5	python -m budget_app search --category food	조건에 맞는 거래만 최신순으로	2장 ③
6	python -m budget_app budget set --month 2024-01 --amount 200000 다음 python -m budget_app summary --month 2024-01	총 수입·총 지출·잔액·지출 TOP + 예산 사용률과 초과 경고	2장 ④⑤
7	python -m budget_app update --id 1 --memo "저녁" 다음 python -m budget_app delete --id 99	수정 이전/이후 비교, 없는 id 는 [오류] 없는 데이터입니다 + 종료 코드 3	2장 ⑦⑧

CRUD 로 보면: 만들기(Create) add·import / 읽기(Read) list·search·summary / 고치기(Update) update / 지우기(Delete) delete

더 해 볼 것
명령	확인할 것
python -m budget_app search --q 월세	메모에 "월세"가 들어간 거래만
python -m budget_app search --category food --from 2024-01-01 --to 2024-01-31	조건을 여러 개 쓰면 모두 맞는 것만
python -m budget_app export --out jan.csv --month 2024-01	2024년 1월 거래가 jan.csv 로 저장됨 (엑셀로 열림)
python -m budget_app export --out all.csv	기간 조건이 없으면 [오류] + [힌트]
python -m budget_app category add snack 다음 python -m budget_app category remove snack	안 쓰는 카테고리는 추가·삭제가 잘 됨
python -m budget_app category remove food	사용 중인 카테고리는 삭제가 막힘 (--replace etc 로 옮긴 뒤 삭제 가능)
python -m budget_app backup	data/backups/ 에 타임스탬프 zip 백업
data/app.log 열어 보기 (터미널에 data/app.log 입력 → 메모장으로 열림)	@log_execution 데코레이터가 남긴 기록: 시작·완료·실패와 걸린 시간(ms). 오류 난 명령은 WARNING 실패 로 남음
화면 읽는 법

성공과 실패 구별 (종료 코드)

표시	뜻
VS Code 터미널 줄 앞 파란 점 ●	정상 종료 (종료 코드 0)
VS Code 터미널 줄 앞 빨간 ⊗	오류 종료 (종료 코드 0 이 아님: 1 입력 오류, 2 사용법 오류, 3 없는 데이터, 4 파일 문제)

오류 메시지 (스택트레이스 대신 원인 + 힌트)

text
[오류] 내보낼 기간 조건이 필요합니다.
[힌트] --month YYYY-MM 또는 --from YYYY-MM-DD --to YYYY-MM-DD 중 하나 이상을 지정하세요.

decorators.py 의 @handle_errors 데코레이터가 프로그램 전체를 감싸고 있다가, 어디서 오류가 나든 이 두 줄로 바꿔 줍니다.

실행 기록 (data/app.log)

text
2026-12-27 22:58:05,055 INFO 시작 cmd_category
2026-12-27 22:58:05,076 WARNING 실패 cmd_category (20.6ms) ValidationError: ...
2026-12-27 22:58:23,461 INFO 완료 cmd_backup (58.7ms) 결과=0
부분	뜻
2026-12-27 22:58:05,055	날짜와 시간 (쉼표 뒤는 1000분의 1초)
INFO / WARNING	보통 기록 / 주의할 기록
시작 / 완료 / 실패	명령 시작 / 정상 끝 / 오류로 끝
cmd_category, cmd_backup	실행된 명령 함수 이름
(58.7ms)	걸린 시간 (ms = 1000분의 1초)

명령 함수마다 @log_execution 데코레이터가 씌워져 있어서, 함수 안에 기록 코드를 쓰지 않아도 자동으로 남습니다.

참고
실행한 뒤 data/transactions.jsonl 을 열어 보면 거래가 JSONL 로 한 줄에 하나씩 저장된 것을 볼 수 있습니다. 엑셀로 열고 싶으면 export 로 CSV 를 만듭니다.
data/ 폴더는 실행할 때 자동으로 만들어지는 개인 데이터라 .gitignore 로 저장소에서 제외했습니다. jan.csv 처럼 연습으로 만든 파일도 저장소에 올리지 않습니다.
처음부터 다시 해 보고 싶으면 data 폴더를 지우고 1단계부터 다시 하면 됩니다.
화면이 복잡하면 터미널에 cls 를 쳐서 지우고 시작합니다 (파일은 지워지지 않음).
옵션은 --limit 처럼 쓰고, -limit 처럼 대시 하나로 써도 됩니다. -m 의 - 는 빼기, budget_app 의 _ 는 밑줄입니다.
한글 메모는 "점심" 처럼 따옴표로 감싸면 마지막 글자가 잘리지 않습니다.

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
🎬 시연 순서 (DEMO)

용돈 기입장 프로그램(budget_app)을 처음 받아서 직접 실행해 보는 순서와, 실행하면서 무엇을 확인하면 되는지를 정리한 문서입니다. 자세한 설명과 실제 실행 화면 전체는 README.md에 있습니다.

이 과제의 핵심

"이번에 만드는 건 콘솔 가계부인데, 제너레이터 스트리밍, 데코레이터 분리, 타입 힌트까지 구조를 제대로 챙깁니다." "'작은 서비스'란 기능이 많은 게 아니라 예외 상황에서도 데이터가 안전한 것을 말합니다." — 과제 미션 소개

핵심 말	뜻	시연에서 확인하는 곳	과제 목표
콘솔 가계부	버튼 화면(GUI) 없이 터미널에서 명령어로 쓰는 프로그램(CLI). 데이터는 파일에 영구 저장	7단계 전체, data/transactions.jsonl	① 파일 저장·CRUD
구조를 제대로	한 파일에 몰아넣지 않고 역할별 모듈로 나눔 (CLI / 서비스 / 저장소 / 모델)	budget_app/ 폴더의 파일들	② 클래스·모듈 구조
제너레이터 스트리밍	파일을 한 번에 다 읽지 않고 yield 로 한 줄씩 흘려서 읽기	list, search, summary (README 7-3, 8장)	③ yield
데코레이터 분리	오류 처리·실행 기록·시간 측정 같은 공통 일을 @ 포장지로 따로 뺌	[오류]/[힌트] 메시지, data/app.log	④ 데코레이터
타입 힌트	함수가 무엇을 받고 무엇을 돌려주는지 적어 둔 계약서 (text: str, -> int)	코드 파일 (README 7-5)	⑤ 타입 힌트
데이터가 안전	틀린 입력은 다시 묻고, 없는 id 는 막고, 수정·삭제는 임시 파일로 원자적 교체	일부러 틀려 보기, update/delete	전체
준비
bash
git clone https://github.com/dana735/budget-app.git
cd budget-app
python --version        # 3.10 이상이면 준비 끝

외부 라이브러리 설치는 필요 없습니다. 이미 받아 둔 컴퓨터라면 VS Code 에서 폴더를 열고 Sync Changes 로 최신 상태를 받습니다.

명령어 읽는 법
text
python -m budget_app   list    --limit   10
└─── 프로그램 실행 ───┘ └명령┘  └옵션┘   └값┘
부분	뜻
명령 (add, list, search …)	무엇을 할지
옵션 (--limit, --month …)	어떤 조건으로 할지. 앞에 -- 가 붙음
값 (10, 2024-01 …)	그 조건의 내용
옵션	뜻	옵션	뜻
--limit	최대 개수	--month	달 (YYYY-MM)
--from	~부터 / ~에서(파일)	--to	~까지
--category	분류	--type	income(수입) / expense(지출)
--q	메모에서 찾을 말	--tag	태그
--top	상위 몇 개	--amount	금액
--id	거래 번호 (12 만 써도 됨)	--out	내보낼 파일 이름

python -m budget_app --help 를 치면 쓸 수 있는 명령 11개와 예시가 나오고, python -m budget_app list -help 처럼 명령마다 사용법도 볼 수 있습니다.

7단계 따라 하기
단계	명령	확인할 것	README 화면
1	python -m budget_app --help	전체 명령 목록 (모든 명령에 -help 사용 가능)	1. 실행 방법
2	python -m budget_app add	질문에 하나씩 대답 → [저장 완료] id=TX-000001. 틀린 값을 넣으면 [오류]·[힌트] 를 보여 주고 다시 물어봄	2장 ①
3	python -m budget_app import --from sample_import.csv	연습 거래 가져오기 → imported=5, skipped=2 와 건너뛴 줄의 이유	2장 ⑨
4	python -m budget_app list --limit 3	최신순으로 정렬된 거래 표	2장 ②
5	python -m budget_app search --category food	조건에 맞는 거래만 최신순으로	2장 ③
6	python -m budget_app budget set --month 2024-01 --amount 200000 다음 python -m budget_app summary --month 2024-01	총 수입·총 지출·잔액·지출 TOP + 예산 사용률과 초과 경고	2장 ④⑤
7	python -m budget_app update --id 1 --memo "저녁" 다음 python -m budget_app delete --id 99	수정 이전/이후 비교, 없는 id 는 [오류] 없는 데이터입니다 + 종료 코드 3	2장 ⑦⑧

CRUD 로 보면: 만들기(Create) add·import / 읽기(Read) list·search·summary / 고치기(Update) update / 지우기(Delete) delete

더 해 볼 것
명령	확인할 것
python -m budget_app search --q 월세	메모에 "월세"가 들어간 거래만
python -m budget_app search --category food --from 2024-01-01 --to 2024-01-31	조건을 여러 개 쓰면 모두 맞는 것만
python -m budget_app export --out jan.csv --month 2024-01	2024년 1월 거래가 jan.csv 로 저장됨 (엑셀로 열림)
python -m budget_app export --out all.csv	기간 조건이 없으면 [오류] + [힌트]
python -m budget_app category add snack 다음 python -m budget_app category remove snack	안 쓰는 카테고리는 추가·삭제가 잘 됨
python -m budget_app category remove food	사용 중인 카테고리는 삭제가 막힘 (--replace etc 로 옮긴 뒤 삭제 가능)
python -m budget_app backup	data/backups/ 에 타임스탬프 zip 백업
data/app.log 열어 보기 (터미널에 data/app.log 입력 → 메모장으로 열림)	@log_execution 데코레이터가 남긴 기록: 시작·완료·실패와 걸린 시간(ms). 오류 난 명령은 WARNING 실패 로 남음
화면 읽는 법

성공과 실패 구별 (종료 코드)

표시	뜻
VS Code 터미널 줄 앞 파란 점 ●	정상 종료 (종료 코드 0)
VS Code 터미널 줄 앞 빨간 ⊗	오류 종료 (종료 코드 0 이 아님: 1 입력 오류, 2 사용법 오류, 3 없는 데이터, 4 파일 문제)

오류 메시지 (스택트레이스 대신 원인 + 힌트)

text
[오류] 내보낼 기간 조건이 필요합니다.
[힌트] --month YYYY-MM 또는 --from YYYY-MM-DD --to YYYY-MM-DD 중 하나 이상을 지정하세요.

decorators.py 의 @handle_errors 데코레이터가 프로그램 전체를 감싸고 있다가, 어디서 오류가 나든 이 두 줄로 바꿔 줍니다.

실행 기록 (data/app.log)

text
2026-12-27 22:58:05,055 INFO 시작 cmd_category
2026-12-27 22:58:05,076 WARNING 실패 cmd_category (20.6ms) ValidationError: ...
2026-12-27 22:58:23,461 INFO 완료 cmd_backup (58.7ms) 결과=0
부분	뜻
2026-12-27 22:58:05,055	날짜와 시간 (쉼표 뒤는 1000분의 1초)
INFO / WARNING	보통 기록 / 주의할 기록
시작 / 완료 / 실패	명령 시작 / 정상 끝 / 오류로 끝
cmd_category, cmd_backup	실행된 명령 함수 이름
(58.7ms)	걸린 시간 (ms = 1000분의 1초)

명령 함수마다 @log_execution 데코레이터가 씌워져 있어서, 함수 안에 기록 코드를 쓰지 않아도 자동으로 남습니다.

참고
실행한 뒤 data/transactions.jsonl 을 열어 보면 거래가 JSONL 로 한 줄에 하나씩 저장된 것을 볼 수 있습니다. 엑셀로 열고 싶으면 export 로 CSV 를 만듭니다.
data/ 폴더는 실행할 때 자동으로 만들어지는 개인 데이터라 .gitignore 로 저장소에서 제외했습니다. jan.csv 처럼 연습으로 만든 파일도 저장소에 올리지 않습니다.
처음부터 다시 해 보고 싶으면 data 폴더를 지우고 1단계부터 다시 하면 됩니다.
화면이 복잡하면 터미널에 cls 를 쳐서 지우고 시작합니다 (파일은 지워지지 않음).
옵션은 --limit 처럼 쓰고, -limit 처럼 대시 하나로 써도 됩니다. -m 의 - 는 빼기, budget_app 의 _ 는 밑줄입니다.
한글 메모는 "점심" 처럼 따옴표로 감싸면 마지막 글자가 잘리지 않습니다.
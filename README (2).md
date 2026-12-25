# 💰 나만의 용돈 기입장 프로그램 (budget_app)

> **AI/SW 기초 · Python과 Git 심화 · 필수 과제**
> 파일 입출력 기반 콘솔 가계부. **Python 3.10 이상 · 표준 라이브러리만 사용 (pip install 필요 없음)**

'작은 서비스'란 기능이 많은 것이 아니라 **예외 상황에서도 데이터가 안전한 것**이라는 미션의 관점에 맞춰,
수입/지출 저장을 넘어 수정·삭제·검색·월별 요약·카테고리 관리·예산 초과 경고·CSV 가져오기/내보내기까지 구현했습니다.
파일은 **제너레이터로 한 줄씩 스트리밍**해서 읽고, 공통 기능(예외 처리·실행 로그·시간 측정)은 **데코레이터**로 분리했으며,
모든 함수에 **타입 힌트**를 달고 **모델 / 저장소 / 서비스 / CLI 4계층 모듈**로 나눴습니다.

## 목차

0. [요구사항 체크리스트 (과제 문서 ↔ 구현 위치)](#0-요구사항-체크리스트)
1. [실행 방법](#1-실행-방법)
2. [최종 결과물: 10가지 기능과 실제 실행 화면](#2-최종-결과물-10가지-기능과-실제-실행-화면)
3. [저장 파일 위치와 형식](#3-저장-파일-위치와-형식)
4. [주요 명령 예시](#4-주요-명령-예시)
5. [import / export CSV 스키마](#5-import--export-csv-스키마)
6. [기능 요구사항별 구현 설명](#6-기능-요구사항별-구현-설명)
7. [과제 목표 5가지 설명](#7-과제-목표-5가지-설명)
8. [대용량(10만 건) 병목 분석과 개선안](#8-대용량10만-건-병목-분석과-개선안)
9. [제약 사항 준수](#9-제약-사항-준수)
10. [보너스 과제](#10-보너스-과제)
11. [테스트](#11-테스트)
12. [전체 실행 기록 (오류 상황 포함)](#12-전체-실행-기록-오류-상황-포함)
13. [전체 소스 코드](#13-전체-소스-코드)

---

## 0. 요구사항 체크리스트

과제 문서의 모든 요구사항과 그것을 구현한 위치입니다. ✅ = 구현 완료

### 최종 결과물 (10가지 기능)

| # | 기능 | 명령 | 구현 위치 | 상태 |
| --- | --- | --- | --- | --- |
| 1 | 거래 추가 | `add` (대화형: 날짜, 타입, 카테고리, 금액, 메모/태그) → 저장 성공 메시지 + 생성된 id | `cli.cmd_add`, `services.add_transaction` | ✅ |
| 2 | 거래 목록 | `list --limit N` → 최신순, 스트리밍 처리 | `cli.cmd_list`, `services.recent` | ✅ |
| 3 | 거래 검색 | `search --from --to --category --type --q --tag` → 최신순 | `cli.cmd_search`, `services.search` | ✅ |
| 4 | 월별 요약 | `summary --month YYYY-MM --top N` → 총수입/총지출/잔액 + 지출 TOP N | `cli.cmd_summary`, `services.monthly_summary` | ✅ |
| 5 | 예산 설정/조회 | `budget set --month --amount` → summary 에 사용률/초과 경고 | `cli.cmd_budget`, `storage.BudgetStore` | ✅ |
| 6 | 카테고리 관리 | `category add/list/remove` (사용 중 카테고리 처리 포함) | `cli.cmd_category`, `services.remove_category` | ✅ |
| 7 | 거래 수정 | `update --id ...` (**옵션 방식으로 고정**, 없는 id 처리) | `cli.cmd_update`, `services.update_transaction` | ✅ |
| 8 | 거래 삭제 | `delete --id <id>` (없는 id 처리) | `cli.cmd_delete`, `storage.TransactionRepository.delete` | ✅ |
| 9 | 가져오기 | `import --from <csv>` → 처리 건수 출력 | `services.import_csv` | ✅ |
| 10 | 내보내기 | `export --out <csv> --month ...` 또는 `--from/--to` → 처리 건수 + CSV 생성 | `services.export_csv` | ✅ |

### 추가 조건 (최종 결과물의 필수 구성)

| 조건 | 구현 | 상태 |
| --- | --- | --- |
| 데이터를 3개 이상 파일로 영구 저장 | `transactions.jsonl` / `categories.jsonl` / `budgets.jsonl` | ✅ |
| README 에 실행 방법 | [1. 실행 방법](#1-실행-방법) | ✅ |
| README 에 저장 파일 위치/형식 | [3. 저장 파일 위치와 형식](#3-저장-파일-위치와-형식) | ✅ |
| README 에 주요 명령 예시 | [4. 주요 명령 예시](#4-주요-명령-예시) | ✅ |
| README 에 import/export CSV 스키마 | [5. CSV 스키마](#5-import--export-csv-스키마) | ✅ |

### 기능 요구사항

| 요구사항 | 구현 내용 | 상태 |
| --- | --- | --- |
| 실행 형식 `python -m budget_app <command> [options]` | `budget_app/__main__.py` | ✅ |
| 모든 명령에 `-help` | 모든 명령에서 `-help`, `--help`, `-h` 동작 | ✅ |
| 입력 기본 방식은 대화형 | `add`, `category add` 는 `input()` 으로 순차 입력 | ✅ |
| search/list/summary/export/import/delete 는 옵션 인자 방식 | argparse 옵션 | ✅ |
| update 방식을 문서에 고정 | **(안 A) 옵션 기반으로 고정** → [6-7](#6-7-updatedelete-수정삭제) | ✅ |
| 옵션 표기 `-` 통일 | `--limit` 표준 표기 + `-limit` 처럼 대시 하나로 써도 동작 (`cli.normalize_argv`) | ✅ |
| Transaction 필드: id, type, date, amount, category, memo, tags | `models.Transaction` | ✅ |
| dataclass 사용 | `@dataclass` 로 `Transaction`, `Budget`, `SearchCriteria`, `MonthlySummary` 정의 | ✅ |
| 클래스 2개 이상 | 16개 (모델 4, 저장소 4, 서비스 3, 예외 4, CLI 1) | ✅ |
| 입력 검증 (날짜·음수/0 금액·type·없는 category) | `models.parse_*` + 재입력 요구 (`cli.ask`) | ✅ |
| 저장 포맷 1개 선택 | **JSONL** | ✅ |
| 기본 저장 폴더 `./data`, 옵션으로 변경 | `--data-dir` 옵션 (또는 환경변수 `BUDGET_DATA_DIR`) | ✅ |
| 파일 없을 때 자동 생성 또는 안내 | 자동 생성 + `[안내]` 메시지 | ✅ |
| 카테고리 파일이 비었을 때 동작 | **(안 A) 기본 카테고리 자동 생성** | ✅ |
| list: 최신순, `--limit` 기본값, 제너레이터 스트리밍 | 기본 20건, `heapq.nlargest` + 제너레이터 | ✅ |
| update/delete 파일 안정성 | 임시 파일 → `os.replace` 원자적 교체 | ✅ |
| search: 최신순 + 스트리밍 유지 | 제너레이터 필터 → 최신순 정렬 | ✅ |
| summary: 데이터 없는 달은 "데이터 없음" | `데이터 없음 — 이 달에 등록된 거래가 없습니다.` | ✅ |
| summary: 예산 사용률(%) + 초과 경고 | `예산: 200,000원 (사용률 109.0%)` / `⚠ [경고] 예산을 18,000원 초과했습니다!` | ✅ |
| 예산 영구 저장 | `budgets.jsonl` | ✅ |
| 사용 중 카테고리 삭제 시 막거나 대체 요구 | 기본은 **삭제를 막고**, `--replace` 로 대체 카테고리를 주면 거래를 옮긴 뒤 삭제 (두 방식 모두) | ✅ |
| export 는 `--month` 또는 `--from/--to` 필수 | 조건 없으면 오류 + 힌트 | ✅ |
| CSV 최소 스키마 고정, UTF-8, 헤더 포함 | `date,type,category,amount,memo,tags` | ✅ |
| 데코레이터 1개 이상 구현·적용 | `@handle_errors`, `@log_execution` 2개 | ✅ |
| 오류는 스택트레이스 대신 원인 + 해결 힌트 | `[오류] ...` / `[힌트] ...` | ✅ |
| 정상 종료 0, 오류 종료 0이 아닌 값 | 0 / 1 / 2 / 3 / 4 / 130 → [6-15](#6-15-예외-처리-및-종료-코드) | ✅ |
| 최소 3개 이상 모듈 분리 | 8개 모듈 (CLI / 서비스 / 저장소 / 모델 + 데코레이터·포맷·예외) | ✅ |
| 대용량 처리 분석 (10만 건 병목·개선안) | 실제 측정값 + 병목 6개 + 개선 우선순위 → [8. 대용량 병목 분석](#8-대용량10만-건-병목-분석과-개선안) | ✅ |

### 제약 사항

| 제약 | 지킨 방법 | 상태 |
| --- | --- | --- |
| Python 3.10 이상 | `ParamSpec`, `X \| None` 등 3.10 문법 사용 | ✅ |
| 표준 라이브러리만 사용 | 사용한 모듈 전체 목록 → [9. 제약 사항 준수](#9-제약-사항-준수) | ✅ |
| JSONL 또는 CSV 중 1개 | JSONL | ✅ |
| 저장 파일 3개 이상 | 3개 | ✅ |
| 옵션 표기 `-` 통일 | ✅ | ✅ |
| 스택트레이스 출력 금지 | `@handle_errors` 가 모든 예외를 잡음 (예상 못한 오류도) | ✅ |
| 오류 시 exit code ≠ 0 | ✅ | ✅ |

### 보너스 과제

| 보너스 | 상태 |
| --- | --- |
| 백업 기능 (`backup` → 타임스탬프 zip) | ✅ |
| 출력 포맷 테이블 정렬 (외부 라이브러리 없이, 한글 폭 계산) | ✅ |
| 저장 원자성 강화 (임시 파일 + rename 교체) | ✅ |
| 반복 내역 기능 | ❌ (미구현) |

---

## 1. 실행 방법

**준비물**: Python 3.10 이상. 설치할 외부 라이브러리는 없습니다.

```bash
# 1) 저장소 받기
git clone https://github.com/dana735/budget-app.git
cd budget-app

# 2) 사용법 보기
python -m budget_app --help          # 전체 명령 목록
python -m budget_app list -help      # 명령별 사용법 (-help, --help, -h 모두 가능)

# 3) 사용하기
python -m budget_app category list   # 처음 실행하면 ./data 폴더와 저장 파일이 자동으로 만들어짐
python -m budget_app add             # 대화형으로 거래 추가
```

- 옵션은 리눅스 표준대로 `--limit` 처럼 쓰고, 과제 문서처럼 `-limit` 으로 써도 똑같이 동작합니다.
- 저장 폴더를 바꾸려면: `python -m budget_app list --data-dir ./mydata`

`-help` 실행 화면:

```text
$ python -m budget_app list -help
usage: python -m budget_app list [-h] [--data-dir DIR] [--limit N]

거래 목록 (최신순)

options:
  -h, --help      show this help message and exit
  --data-dir DIR  저장 폴더 (기본: ./data, 환경변수 BUDGET_DATA_DIR)
  --limit N       최대 표시 개수 (기본 20)
```

---

## 2. 최종 결과물: 10가지 기능과 실제 실행 화면

아래 화면은 모두 이 프로그램을 **실제로 실행한 결과**입니다. (빈 `data` 폴더에서 시작해 순서대로 실행)

### ① 거래 추가 (add) — 대화형 입력 + 잘못 입력하면 다시 묻기

```text
$ python -m budget_app add
[거래 추가] 항목을 차례로 입력하세요. (취소: Ctrl+C)
날짜(YYYY-MM-DD, 엔터=2026-12-19): 2024-13-40
[오류] 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD): '2024-13-40'
[힌트] 예: 2024-01-15 (존재하는 날짜여야 합니다)
날짜(YYYY-MM-DD, 엔터=2026-12-19): 2024-01-15
타입(income/expense): out
[오류] 허용되지 않은 타입입니다: 'out'
[힌트] income(수입) 또는 expense(지출) 중 하나를 입력하세요. (i / e 로 줄여도 됩니다)
타입(income/expense): expense
카테고리 [food, transport, rent, shopping, allowance, salary, etc, snack]: foood
[오류] 등록되지 않은 카테고리입니다: 'foood'
[힌트] 등록된 카테고리: food, transport, rent, shopping, allowance, salary, etc, snack  /  새로 만들기: python -m budget_app category add foood
카테고리 [food, transport, rent, shopping, allowance, salary, etc, snack]: food
금액(양수): -15000
[오류] 금액은 0보다 큰 양수여야 합니다: -15000
[힌트] 지출도 양수로 입력하고, 수입/지출은 타입(income/expense)으로 구분합니다.
금액(양수): 15000
메모(선택): 점심
태그(쉼표로 구분, 없으면 엔터): meal
[저장 완료] id=TX-000001
```

### ② 거래 목록 (list) — 최신순, `--limit`

```text
$ python -m budget_app list --limit 3
ID        | 날짜       | 타입    | 카테고리  |   금액 | 메모          | 태그
----------+------------+---------+-----------+--------+---------------+-----
TX-000006 | 2024-01-20 | expense | shopping  | 25,000 | 겨울 장갑     |
TX-000001 | 2024-01-15 | expense | food      | 15,000 | 점심          | meal
TX-000005 | 2024-01-12 | expense | transport | 20,000 | 교통카드 충전 |

최신순 3건 (최대 3건 표시, --limit 으로 변경)
```

### ③ 거래 검색 (search) — 기간·카테고리·타입·메모 키워드·태그

```text
$ python -m budget_app search --from 2024-01-01 --to 2024-01-31 --category food
ID        | 날짜       | 타입    | 카테고리 |   금액 | 메모   | 태그
----------+------------+---------+----------+--------+--------+--------
TX-000001 | 2024-01-15 | expense | food     | 15,000 | 점심   | meal
TX-000004 | 2024-01-10 | expense | food     | 30,000 | 장보기 | grocery

검색 결과 2건 (최신순)

$ python -m budget_app search --q 장보기
ID        | 날짜       | 타입    | 카테고리 |   금액 | 메모   | 태그
----------+------------+---------+----------+--------+--------+--------
TX-000004 | 2024-01-10 | expense | food     | 30,000 | 장보기 | grocery

검색 결과 1건 (최신순)

$ python -m budget_app search --tag meal --type expense
ID        | 날짜       | 타입    | 카테고리 |   금액 | 메모 | 태그
----------+------------+---------+----------+--------+------+-----
TX-000001 | 2024-01-15 | expense | food     | 15,000 | 점심 | meal

검색 결과 1건 (최신순)
```

### ④ 월별 요약 (summary) + ⑤ 예산 (budget)

```text
$ python -m budget_app budget set --month 2024-01 --amount 500000
[저장 완료] 2024-01 예산 500,000원

$ python -m budget_app summary --month 2024-01 --top 3
[2024-01 월별 요약]
총 수입 :      3,000,000원
총 지출 :        240,000원
잔액    :      2,760,000원
(거래 6건)

예산: 500,000원 (사용률 48.0%) [##########..........]
남은 예산: 260,000원

지출 TOP 3
 1) rent          150,000원  (62.5%)
 2) food           45,000원  (18.8%)
 3) shopping       25,000원  (10.4%)
```

예산을 넘으면 **초과 경고**가 나옵니다.

```text
$ python -m budget_app budget set --month 2024-01 --amount 200000
[저장 완료] 2024-01 예산 200,000원 (이전: 500,000원)

$ python -m budget_app summary --month 2024-01 --top 3
[2024-01 월별 요약]
총 수입 :      3,000,000원
총 지출 :        218,000원
잔액    :      2,782,000원
(거래 5건)

예산: 200,000원 (사용률 109.0%) [####################]
⚠ [경고] 예산을 18,000원 초과했습니다!

지출 TOP 3
 1) rent           150,000원  (68.8%)
 2) etc             48,000원  (22.0%)
 3) transport       20,000원  (9.2%)
```

데이터가 없는 달:

```text
$ python -m budget_app summary --month 2024-02
[2024-02 월별 요약]
데이터 없음 — 이 달에 등록된 거래가 없습니다.
```

### ⑥ 카테고리 관리 (category) — 사용 중인 카테고리 처리 포함

```text
$ python -m budget_app category list
[안내] 저장 파일을 새로 만들었습니다: data/ (transactions.jsonl, categories.jsonl, budgets.jsonl)
[안내] 카테고리가 비어 있어 기본 카테고리를 만들었습니다: food, transport, rent, shopping, allowance, salary, etc
- food
- transport
- rent
- shopping
- allowance
- salary
- etc

$ python -m budget_app category add
카테고리명: snack
[저장 완료] category=snack

$ python -m budget_app category remove food
[오류] 'food' 카테고리를 사용하는 거래가 2건 있어 삭제할 수 없습니다.
[힌트] 대체 카테고리를 지정하세요. 예: category remove food --replace etc

$ python -m budget_app category remove food --replace etc
[삭제 완료] category=food (거래 2건을 'etc'(으)로 옮김)

$ python -m budget_app category remove snack
[삭제 완료] category=snack
```

### ⑦ 거래 수정 (update) — 옵션 방식, 없는 id 처리

```text
$ python -m budget_app update --id TX-000001 --amount 18000 --memo 저녁
[수정 완료]
  이전: TX-000001 | 2024-01-15 | expense | food | 15,000원 | 점심 #meal
  이후: TX-000001 | 2024-01-15 | expense | food | 18,000원 | 저녁 #meal

$ python -m budget_app update --id TX-000099 --amount 1000
[오류] 없는 데이터입니다: id=TX-000099
[힌트] python -m budget_app list 로 id 를 확인하세요.
```

### ⑧ 거래 삭제 (delete) — 없는 id 처리

```text
$ python -m budget_app delete --id TX-000006
[삭제 완료] id=TX-000006
  삭제된 내용: TX-000006 | 2024-01-20 | expense | shopping | 25,000원 | 겨울 장갑

$ python -m budget_app delete --id TX-000099
[오류] 없는 데이터입니다: id=TX-000099
[힌트] python -m budget_app list 로 id 를 확인하세요.
```

### ⑨ 가져오기 (import) / ⑩ 내보내기 (export)

```text
$ python -m budget_app import --from sample_import.csv
[완료] imported=5, skipped=2
  - 7번째 줄 건너뜀: 등록되지 않은 카테고리 'hobby'
  - 8번째 줄 건너뜀: 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD): '2024-13-01'
[힌트] 카테고리가 없어서 건너뛴 줄은 category add 로 등록한 뒤 다시 가져오세요.

$ python -m budget_app export --out export_2024-01.csv --month 2024-01
[완료] export_2024-01.csv (5 records)

$ python -m budget_app export --out all.csv
[오류] 내보낼 기간 조건이 필요합니다.
[힌트] --month YYYY-MM 또는 --from YYYY-MM-DD --to YYYY-MM-DD 중 하나 이상을 지정하세요.
```

만들어진 `export_2024-01.csv` 내용 (UTF-8, 헤더 포함):

```csv
date,type,category,amount,memo,tags
2024-01-15,expense,etc,18000,저녁,meal
2024-01-01,income,salary,3000000,1월 월급,
2024-01-02,expense,rent,150000,월세,"house,monthly"
2024-01-10,expense,etc,30000,장보기,grocery
2024-01-12,expense,transport,20000,교통카드 충전,
```

---

## 3. 저장 파일 위치와 형식

- **저장 형식: JSONL** (JSON Lines — 한 줄에 JSON 객체 하나, UTF-8)
- **저장 위치: `./data/`** (기본값, `--data-dir` 옵션으로 변경 가능)
- **저장 파일 3개로 분리** + 로그 파일과 백업 폴더

| 파일 | 내용 | 실제 저장된 한 줄 |
| --- | --- | --- |
| `data/transactions.jsonl` | 거래 내역 | `{"id": "TX-000003", "type": "expense", "date": "2024-01-02", "amount": 150000, "category": "rent", "memo": "월세", "tags": ["house", "monthly"]}` |
| `data/categories.jsonl` | 카테고리 목록 | `{"name": "rent"}` |
| `data/budgets.jsonl` | 월 예산 | `{"month": "2024-01", "amount": 200000}` |
| `data/app.log` | 실행 로그 (데코레이터가 기록) | `2026-12-19 20:09:07,479 INFO 완료 cmd_summary (0.3ms) 결과=0` |
| `data/backups/` | `backup` 명령으로 만든 백업 | `backup-20261219-200907.zip` |

```text
프로젝트 폴더/
└── data/
    ├── transactions.jsonl
    ├── categories.jsonl
    ├── budgets.jsonl
    ├── app.log
    └── backups/
```

**JSONL 을 선택한 이유**
1. 한 줄이 거래 하나라서 `for line in 파일` 로 **한 줄씩 읽는 스트리밍**에 딱 맞습니다.
2. 메모에 쉼표(`김밥, 라면`)가 들어가도 CSV 처럼 칸이 깨지지 않습니다.
3. 태그처럼 여러 값을 가진 항목을 `["house", "monthly"]` 목록 그대로 저장할 수 있습니다.

**JSONL vs CSV 장단점 비교** (과제는 둘 중 1개 선택 → 저장은 JSONL, import/export 는 과제대로 CSV)

| 비교 항목 | JSONL (저장에 사용) | CSV (import/export 에 사용) |
| --- | --- | --- |
| 한 줄 모양 | `{"date": "2024-01-10", "amount": 30000, ...}` | `2024-01-10,expense,food,30000,...` |
| 필드 이름 | 줄마다 이름표가 있어 순서가 바뀌어도 안전 | 헤더 한 줄에만 있어 칸 순서에 의존 |
| 메모에 쉼표·따옴표 | 그대로 저장, 깨지지 않음 | 큰따옴표로 감싸야 하고 잘못 쓰면 칸이 밀림 |
| 목록 값 (tags) | `["house", "monthly"]` 목록 그대로 | `"house,monthly"` 문자열로 바꿔야 함 |
| 숫자·문자 구분 | `30000`(숫자)과 `"30000"`(문자)을 구분 | 모두 문자열 → 읽을 때 변환 필요 |
| 한 줄씩 스트리밍 | 줄 하나 = 거래 하나라 바로 가능 | 따옴표 안 줄바꿈이 있으면 줄 단위로 못 끊음 |
| 엑셀·스프레드시트 | 바로 열리지 않음 | **바로 열림** (사람이 보기·편집하기 쉬움) |
| 파일 크기 | 이름표가 반복돼 더 큼 (10만 건 약 13MB) | 더 작음 |
| **결론** | 프로그램 내부 **저장용**으로 안전 | 사람·다른 프로그램과 **주고받기용**으로 편리 |

---

## 4. 주요 명령 예시

| 기능 | 명령 |
| --- | --- |
| 도움말 | `python -m budget_app --help` / `python -m budget_app <command> -help` |
| 거래 추가 | `python -m budget_app add` (대화형) |
| 목록 | `python -m budget_app list --limit 10` (기본 20건) |
| 검색 | `python -m budget_app search --from 2024-01-01 --to 2024-01-31 --category food --type expense --q 점심 --tag meal` |
| 월별 요약 | `python -m budget_app summary --month 2024-01 --top 3` (기본 TOP 5) |
| 예산 저장 | `python -m budget_app budget set --month 2024-01 --amount 500000` |
| 예산 조회 | `python -m budget_app budget get --month 2024-01` / `python -m budget_app budget list` |
| 카테고리 | `python -m budget_app category add` (대화형) 또는 `category add snack` / `category list` / `category remove snack` |
| 사용 중 카테고리 삭제 | `python -m budget_app category remove food --replace etc` |
| 수정 | `python -m budget_app update --id TX-000012 --amount 18000 --memo 저녁` |
| 삭제 | `python -m budget_app delete --id TX-000012` |
| 내보내기 | `python -m budget_app export --out jan.csv --month 2024-01` 또는 `--from 2024-01-01 --to 2024-01-31` |
| 가져오기 | `python -m budget_app import --from sample_import.csv` |
| 백업 (보너스) | `python -m budget_app backup` |
| 저장 폴더 변경 | 모든 명령 뒤에 `--data-dir ./mydata` |

편의 기능: id 는 `TX-000012`, `tx-12`, `12` 모두 같은 거래로 인식하고, 타입은 `i` / `e`, `수입` / `지출` 로 줄여 써도 됩니다.

---

## 5. import / export CSV 스키마

**공통: UTF-8, 첫 줄은 헤더 포함** (엑셀의 "CSV UTF-8" 형식도 읽을 수 있음)

| column | required | 설명 |
| --- | --- | --- |
| date | Y | YYYY-MM-DD |
| type | Y | income / expense |
| category | Y | 등록된 카테고리 |
| amount | Y | 양수 정수 |
| memo | N | 문자열 |
| tags | N | 쉼표(,) 구분 문자열 — 쉼표가 있으면 `"house,monthly"` 처럼 큰따옴표로 감쌈 |

**import 규칙**
- 필수 컬럼(date, type, category, amount)이 헤더에 없으면 오류로 중단합니다.
- 파일 전체를 먼저 검사한 뒤, 올바른 줄만 **한 번에** 저장합니다.
- 잘못된 줄(날짜 오류, 음수 금액, 등록되지 않은 카테고리 등)은 건너뛰고, **몇 번째 줄이 왜 건너뛰어졌는지** 알려 줍니다.
- id 는 저장할 때 새로 붙습니다.

**import 오류 처리와 저장 정책 (한눈에 보기)**

| 상황 | 단위 | 처리 | 저장 결과 | 출력 / 종료 코드 |
| --- | --- | --- | --- | --- |
| 정상 행 | 행 | 검사 통과 → 메모리에 모아 둠 | 파일 검사가 끝난 뒤 **한 번에** 저장 | `imported=N` / 0 |
| 날짜·타입·금액 형식 오류 | 행 | 그 행만 건너뜀 | 다른 정상 행은 저장 (**부분 성공**) | `N번째 줄 건너뜀: 사유` / 0 |
| 등록되지 않은 카테고리 | 행 | 그 행만 건너뜀 + `category add` 안내 | 다른 정상 행은 저장 (**부분 성공**) | `skipped=N` + 힌트 / 0 |
| 필수 컬럼(헤더) 누락 | 파일 | 즉시 중단 | **아무것도 저장 안 함** | `[오류]`+`[힌트]` / 1 |
| UTF-8 이 아닌 파일 | 파일 | 즉시 중단 | **아무것도 저장 안 함** (중간까지 읽었어도 롤백) | `[오류]`+`[힌트]` / 1 |
| CSV 형식 깨짐 (따옴표 짝 안 맞음 등) | 파일 | 즉시 중단 | **아무것도 저장 안 함** | `[오류]`+`[힌트]` / 1 |
| 파일이 없음 | 파일 | 즉시 중단 | **아무것도 저장 안 함** | `[오류]`+`[힌트]` / 3 |

정리: **행 단위 오류는 그 행만 빼고 부분 성공**, **파일 단위 오류는 전체 롤백(0건 저장)** 입니다.
정상 행을 바로바로 쓰지 않고 다 모은 뒤 `TransactionRepository.add_many()` 로 한 번에 덧붙이기 때문에, 중간에 파일 오류가 나도 반쯤만 들어가는 일이 없습니다.

**export 규칙**
- `--month YYYY-MM` 또는 `--from YYYY-MM-DD --to YYYY-MM-DD` 중 **하나 이상이 필수**입니다. 없으면 오류.
- `--category`, `--type` 으로 더 좁힐 수 있습니다.
- 내보낸 파일은 그대로 다시 import 할 수 있습니다.

연습용 파일 `sample_import.csv` (마지막 두 줄은 일부러 넣은 잘못된 예시):

```csv
date,type,category,amount,memo,tags
2024-01-01,income,salary,3000000,1월 월급,
2024-01-02,expense,rent,150000,월세,"house,monthly"
2024-01-10,expense,food,30000,장보기,grocery
2024-01-12,expense,transport,20000,교통카드 충전,
2024-01-20,expense,shopping,25000,겨울 장갑,
2024-01-25,expense,hobby,40000,등록 안 된 카테고리 예시,
2024-13-01,expense,food,5000,잘못된 날짜 예시,
```

---

## 6. 기능 요구사항별 구현 설명

### 6-1. 실행 및 입력 방식

- 실행: `python -m budget_app <command> [options]` — `budget_app/__main__.py` 가 시작점입니다.
- 모든 명령에 `-help` (argparse 가 자동으로 만들어 줌)
- **대화형 입력**: `add`, `category add` 는 `input()` 으로 한 항목씩 묻습니다.
- **옵션 인자 방식**: `search`, `list`, `summary`, `export`, `import`, `delete`, `update`
- **옵션 표기 통일**: 표준 `--limit` 표기를 쓰고, 과제 문서의 `-limit` 처럼 대시 하나로 써도 아래 함수가 `--limit` 으로 바꿔 줍니다.

```python
# budget_app/cli.py
_SINGLE_DASH_LONG = re.compile(r"^-[A-Za-z][A-Za-z-]+(=.*)?$")


def normalize_argv(argv: Sequence[str]) -> list[str]:
    """'-limit 3' 처럼 한 줄 대시로 쓴 긴 옵션을 '--limit 3' 으로 바꿔 준다."""
    out: list[str] = []
    passthrough = False
    for token in argv:
        if token == "--":
            passthrough = True
        out.append("-" + token if not passthrough and _SINGLE_DASH_LONG.match(token) else token)
    return out
```

### 6-2. 데이터 모델 (dataclass)

거래 1건은 `@dataclass` 로 정의했습니다. 필수 필드 `id, type, date, amount, category, memo, tags` 를 모두 갖습니다.

```python
# budget_app/models.py
TxType = Literal["income", "expense"]


@dataclass
class Transaction:
    """거래 내역 1건."""

    id: str
    type: TxType
    date: str          # YYYY-MM-DD
    amount: int        # 항상 양수
    category: str
    memo: str = ""
    tags: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        # 어떤 경로로 만들어지든(입력/파일/CSV) 규칙에 맞지 않는 거래는 존재할 수 없게 한다.
        self.type = parse_type(self.type)
        self.date = parse_date(self.date)
        self.amount = parse_amount(self.amount)
        self.category = parse_category_name(self.category)
        self.memo = (self.memo or "").strip()
        self.tags = parse_tags(self.tags)
```

`__post_init__` 은 dataclass 가 객체를 만든 **직후 자동으로 실행**되는 함수입니다. 여기서 검사하기 때문에
대화형 입력이든, 파일에서 읽은 값이든, CSV 에서 가져온 값이든 **잘못된 거래는 아예 만들어질 수 없습니다.**

**사용한 클래스 (2개 이상 조건 충족)**

| 계층 | 클래스 |
| --- | --- |
| 모델 | `Transaction`, `Budget`, `SearchCriteria`, `MonthlySummary` |
| 저장소 | `JsonlFile`, `TransactionRepository`, `CategoryStore`, `BudgetStore` |
| 서비스 | `BudgetService`, `TransactionChanges`, `ImportResult` |
| 예외 | `AppError`, `ValidationError`, `NotFoundError`, `StorageError` |
| CLI | `KoreanArgumentParser` |

### 6-3. 입력 검증

| 잘못된 입력 | 검사 함수 | 처리 |
| --- | --- | --- |
| 날짜 형식 오류 (`2024-13-40`, `2023-02-29`) | `models.parse_date` | 대화형: 재입력 요구 / 옵션: 오류 메시지 + 종료 코드 1 |
| 음수·0·소수·문자 금액 | `models.parse_amount` | 〃 |
| 허용되지 않은 type | `models.parse_type` | 〃 |
| 존재하지 않는 category | `services.require_category` | 등록된 목록과 `category add` 방법을 안내하고 재입력 |
| 잘못된 월 (`2024-1`) | `models.parse_month` | 오류 메시지 |
| `--from` 이 `--to` 보다 늦음 | `services.ensure_valid_range` | 오류 메시지 |

대화형에서는 올바른 값이 들어올 때까지 다시 묻습니다.

```python
# budget_app/cli.py
def ask(prompt: str, parse: Callable[[str], T], default: str | None = None) -> T:
    """올바른 값이 들어올 때까지 다시 묻는다."""
    while True:
        raw = input(prompt).strip()
        if raw == "" and default is not None:
            raw = default
        try:
            return parse(raw)
        except AppError as e:  # 형식 오류든, 없는 카테고리든 → 안내하고 다시 묻는다
            print_error(e.message, e.hint)
```

### 6-4. 저장 정책

- 포맷: **JSONL** 하나만 사용
- 파일: `transactions.jsonl`, `categories.jsonl`, `budgets.jsonl` **3개로 분리**
- 위치: 기본 `./data`, `--data-dir` 로 변경 가능

### 6-5. 초기 실행 (저장 파일이 없을 때)

- 저장 파일이 없으면 **자동으로 만들고** `[안내]` 메시지를 출력합니다.
- 카테고리 파일이 비어 있으면 **(안 A) 기본 카테고리를 자동 생성**합니다:
  `food, transport, rent, shopping, allowance(용돈), salary, etc`

```python
# budget_app/services.py
def initialize(self) -> list[str]:
    """저장 파일이 없으면 만들고, 사용자에게 보여 줄 안내 문구를 돌려준다."""
    notices: list[str] = []
    created = [
        store.file.path.name
        for store in (self.transactions, self.categories, self.budgets)
        if store.file.ensure_exists()
    ]
    if created:
        notices.append(f"[안내] 저장 파일을 새로 만들었습니다: {self.data_dir}/ ({', '.join(created)})")
    if self.categories.seed_defaults_if_empty():
        notices.append("[안내] 카테고리가 비어 있어 기본 카테고리를 만들었습니다: "
                       + ", ".join(self.categories.list()))
    return notices
```

### 6-6. list (목록 조회)

- 최신순(날짜 내림차순, 같은 날이면 나중에 등록한 거래가 위)
- `--limit N` 지원, **기본값 20**
- 파일 전체를 한 번에 읽지 않고 제너레이터로 한 건씩 흘려보내며, `heapq.nlargest` 가 **상위 N건만** 기억합니다.

```python
# budget_app/services.py
def latest_first(stream: Iterable[Transaction], limit: int | None = None) -> list[Transaction]:
    """최신순 정렬. limit 이 있으면 heapq 로 '상위 N개만' 메모리에 유지한다."""
    if limit is None:
        return sorted(stream, key=Transaction.sort_key, reverse=True)
    return heapq.nlargest(limit, stream, key=Transaction.sort_key)
```

### 6-7. update/delete (수정/삭제)

- **update 방식: (안 A) 옵션 기반으로 고정합니다.**
  `update --id <id> [--date ...] [--type ...] [--category ...] [--amount ...] [--memo ...] [--tags ...]`
  - 지정한 항목만 바뀌고 나머지는 그대로입니다. 바꿀 항목을 하나도 안 주면 오류.
  - `--memo ""`, `--tags ""` 처럼 빈 값을 주면 메모/태그를 지웁니다.
  - 바꾼 값도 add 와 똑같이 검증합니다 (날짜·금액·타입·카테고리).
- **delete**: `delete --id <id>`
- **없는 id**: "없는 데이터입니다" 메시지 + 종료 코드 3
- **파일 안정성**: 수정/삭제는 **임시 파일에 새로 쓴 뒤 `os.replace` 로 원본과 한 번에 교체**합니다 (원자적 교체).

```python
# budget_app/storage.py  (JsonlFile.rewrite 중 핵심 부분)
fd, tmp_name = tempfile.mkstemp(dir=self.path.parent, prefix=f".{self.path.name}.", suffix=".tmp")
try:
    with os.fdopen(fd, "w", encoding="utf-8") as tmp:
        for record in records:
            tmp.write(json.dumps(record, ensure_ascii=False) + "\n")
        tmp.flush()
        os.fsync(tmp.fileno())           # 디스크에 확실히 기록
    os.replace(tmp_name, self.path)      # 같은 폴더 안에서의 교체는 원자적
except BaseException:
    Path(tmp_name).unlink(missing_ok=True)  # 실패하면 임시 파일만 지우고 원본은 그대로
    raise
```

### 6-8. search (검색)

| 조건 | 옵션 |
| --- | --- |
| 기간 | `--from YYYY-MM-DD`, `--to YYYY-MM-DD` (둘 다 포함) |
| 카테고리 | `--category` |
| 타입 | `--type` |
| 메모 키워드 | `--q` (대소문자 구분 없이 포함 여부) |
| 태그 | `--tag` |

- 여러 조건을 함께 쓰면 **모두 만족하는** 거래만 나옵니다.
- 결과는 **최신순**, 읽기는 **제너레이터 스트리밍**을 유지합니다.

```python
# budget_app/services.py
def iter_matching(self, criteria: SearchCriteria) -> Iterator[Transaction]:
    """조건에 맞는 거래만 흘려보내는 제너레이터 (파일을 통째로 읽지 않음)."""
    return (tx for tx in self.transactions.iter_all() if criteria.matches(tx))
```

### 6-9. summary (월별 요약)

- `summary --month YYYY-MM` → **총 수입, 총 지출, 잔액(총수입-총지출)**
- **카테고리별 지출 합계 TOP N** (`--top`, 기본 5)
- 데이터가 없는 달은 **"데이터 없음"** 출력
- 해당 달 거래만 스트리밍으로 한 번 훑으며 합계를 냅니다.

```python
# budget_app/services.py
def monthly_summary(self, month: str, top: int = 5) -> MonthlySummary:
    income = expense = count = 0
    by_category: dict[str, int] = defaultdict(int)
    for tx in self.iter_matching(SearchCriteria(month=month)):
        count += 1
        if tx.type == "income":
            income += tx.amount
        else:
            expense += tx.amount
            by_category[tx.category] += tx.amount
    ranked = sorted(by_category.items(), key=lambda kv: (-kv[1], kv[0]))[:top]
    budget = self.budgets.get(month)
    return MonthlySummary(
        month=month, count=count, income=income, expense=expense,
        top_categories=ranked, budget=budget.amount if budget else None,
    )
```

### 6-10. budget (예산)

- `budget set --month YYYY-MM --amount <금액>` → `budgets.jsonl` 에 **영구 저장** (같은 달이면 덮어쓰고 이전 금액을 알려 줌)
- summary 에서 예산이 있으면 **사용률(%)** 과 **초과 여부**를 함께 출력
  - 100% 초과: `⚠ [경고] 예산을 18,000원 초과했습니다!`
  - 80% 이상: `[주의] 예산의 85%를 사용했습니다.`
  - 그 외: `남은 예산: 260,000원`
- 추가로 `add` 로 지출을 넣었을 때도 그 달 예산을 넘으면 바로 경고합니다.
- 조회: `budget get --month YYYY-MM`, `budget list`

### 6-11. category (카테고리 관리)

- `category add` (이름을 안 주면 대화형으로 묻기) / `category list` / `category remove <이름>`
- 이미 있는 이름은 추가하지 않습니다.
- **사용 중인 카테고리 삭제 처리 — 두 방식 모두 지원**
  1. 그냥 `remove` 하면 **삭제를 막고**, 몇 건이 사용 중인지와 대체 방법을 안내합니다.
  2. `--replace 대체카테고리` 를 주면 그 카테고리를 쓰던 거래를 **대체 카테고리로 옮긴 뒤** 삭제합니다.
     (거래 먼저 옮기고 → 카테고리 삭제 순서라 중간에 멈춰도 데이터가 어긋나지 않습니다.)

### 6-12. import/export

[5. CSV 스키마](#5-import--export-csv-스키마) 참고.

### 6-13. 데코레이터

공통 관심사 데코레이터를 **2개** 구현해서 실제로 적용했습니다. 자세한 설명은 [7-4](#7-4-데코레이터로-공통-관심사-분리).

| 데코레이터 | 하는 일 | 적용 위치 |
| --- | --- | --- |
| `@handle_errors` | 예외 처리: 모든 예외를 `[오류]/[힌트]` 로 바꾸고 종료 코드를 돌려줌 | `cli.main` |
| `@log_execution` | 실행 로그 + 실행 시간 측정 → `data/app.log` | 모든 `cmd_*` 함수 11개 |

### 6-14. 모듈화

[7-2](#7-2-클래스모듈-구조와-계층별-책임) 참고. 8개 모듈로 나눴습니다.

### 6-15. 예외 처리 및 종료 코드

오류는 **스택트레이스 없이** 원인과 해결 힌트 두 줄로 출력합니다.

```text
[오류] 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD): '2024-13-40'
[힌트] 예: 2024-01-15 (존재하는 날짜여야 합니다)
```

| 종료 코드 | 의미 | 예 |
| --- | --- | --- |
| **0** | 정상 종료 | 모든 성공 |
| 1 | 입력값 오류 | 잘못된 월 형식, export 기간 조건 없음, 사용 중 카테고리 삭제 |
| 2 | 명령어 사용법 오류 | 필수 옵션 누락, `--limit 0` |
| 3 | 없는 데이터 | 없는 id, 없는 카테고리, 없는 CSV 파일 |
| 4 | 저장 파일 문제 | 저장 파일 손상, 권한 없음 |
| 130 | 사용자가 Ctrl+C 로 취소 | 대화형 입력 중 취소 |

저장 파일이 손상된 경우에도 스택트레이스 대신 이렇게 나옵니다.

```text
[오류] 저장 파일이 손상되었습니다: data/transactions.jsonl (1번째 줄)
[힌트] 해당 줄을 직접 고치거나 지운 뒤 다시 실행하세요. backup 명령으로 만든 백업에서 복구할 수도 있습니다.
```

---

## 7. 과제 목표 5가지 설명

### 7-1. 파일 기반 저장으로 영구 저장 + CRUD/검색/요약/입출력

프로그램을 끄면 변수에 있던 값은 모두 사라집니다. 그래서 모든 데이터를 **파일에 적어 두고**, 다음에 실행할 때 파일에서 다시 읽습니다.

| 작업 | 파일에서 일어나는 일 | 코드 |
| --- | --- | --- |
| **C**reate (add, import) | 파일 **끝에 한 줄 덧붙이기** (`"a"` 모드) | `JsonlFile.append` |
| **R**ead (list, search, summary, export) | 파일을 **한 줄씩 읽기** (제너레이터) | `JsonlFile.iter_records` |
| **U**pdate (update) | 바뀐 줄만 고친 **새 파일을 만들어 교체** | `JsonlFile.rewrite` |
| **D**elete (delete) | 지울 줄만 빼고 **새 파일을 만들어 교체** | `JsonlFile.rewrite` |

텍스트 파일은 중간의 한 줄만 고칠 수 없기 때문에, 수정/삭제는 "전체를 새로 쓰고 바꿔 끼우는" 방식을 씁니다.

### 7-2. 클래스/모듈 구조와 계층별 책임

식당에 비유하면 **CLI = 홀 직원(주문 받기, 음식 내주기)**, **서비스 = 주방장(요리 규칙)**, **저장소 = 창고 담당(재료 꺼내고 넣기)**, **모델 = 레시피 카드(재료 규격)** 입니다.
각자 자기 일만 하기 때문에, 예를 들어 저장 형식을 JSONL 에서 CSV 로 바꾸더라도 저장소만 고치면 됩니다.

```text
budget_app/
├── __main__.py    # 시작점: python -m budget_app 으로 실행하면 여기서 시작
├── cli.py         # [CLI 계층]     명령어 해석(argparse), input(), print()
├── services.py    # [서비스 계층]  가계부 규칙: 카테고리 확인, 요약, 예산, CSV, 백업
├── storage.py     # [저장소 계층]  JSONL 파일 읽기(제너레이터) / 쓰기(원자적 교체)
├── models.py      # [모델 계층]    dataclass + 값 검증 함수
├── decorators.py  # [공통 관심사]  예외 처리, 실행 로그·시간 측정 데코레이터
├── formatters.py  # [출력 포맷]    한글 폭을 고려한 표 정렬
└── errors.py      # [예외]         원인 + 힌트를 담는 사용자용 예외
```

```text
사용자 입력 → cli.py → services.py → storage.py → data/*.jsonl
                                   ↘ models.py (검증)
```

호출은 **한 방향으로만** 흐릅니다. 아래 계층은 위 계층을 모릅니다 (예: `storage.py` 에는 `print()` 가 하나도 없습니다).

| 계층 | 책임 (한 문장) | 대표 클래스/함수 |
| --- | --- | --- |
| 모델 | 올바른 데이터란 무엇인가 | `Transaction`, `Budget`, `parse_date()` |
| 저장소 | 파일에 어떻게 읽고 쓰는가 | `TransactionRepository`, `CategoryStore`, `BudgetStore` |
| 서비스 | 가계부의 규칙은 무엇인가 | `BudgetService` |
| CLI | 사용자와 어떻게 주고받는가 | `cmd_add()`, `build_parser()`, `main()` |

### 7-3. yield 기반 제너레이터 스트리밍

**왜?** 거래가 10년 치 쌓여 파일이 아주 커졌다고 생각해 보세요. `f.readlines()` 처럼 한 번에 다 읽으면 그만큼 메모리를 차지하고 느려집니다.
제너레이터는 **"한 줄 읽고 → 넘겨주고 → 멈췄다가 → 다음 요청이 오면 또 한 줄"** 방식이라 메모리에 항상 한 건만 있습니다.
수도꼭지처럼 물을 필요한 만큼만 흘려보내는 것과 같습니다.

**어떻게?** 함수 안에 `return` 대신 `yield` 를 쓰면 제너레이터가 됩니다.

```python
# budget_app/storage.py
def iter_records(self) -> Iterator[dict[str, Any]]:
    """파일을 한 줄씩 읽어 dict 를 하나씩 내보낸다(yield)."""
    if not self.path.exists():
        return
    with self.path.open(encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):   # 파일도 한 줄씩 읽힘
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                raise self._corrupted(line_no) from None
            if not isinstance(record, dict):
                raise self._corrupted(line_no)
            yield record                                # 한 건 넘겨주고 여기서 멈춤
```

이 제너레이터들이 **파이프처럼 연결**됩니다.

```text
iter_records()   파일 한 줄 → dict
   ↓
iter_all()       dict → Transaction 객체
   ↓
iter_matching()  검색 조건에 맞는 것만 통과
   ↓
heapq.nlargest(N) / 합계 계산 / CSV 한 줄 쓰기
```

**확인**: 테스트 `test_streaming_uses_little_memory` 에서 거래 **5만 건(약 7MB)** 파일로 `list --limit 5` 를 실행했을 때
메모리 사용량이 **2MB 미만**인 것을 확인합니다. (참고: `search` 를 `--limit` 없이 쓰면 최신순 정렬을 위해 *조건에 맞은 결과만* 모아서 정렬합니다.)

10만 건에서의 시간·메모리 측정과 병목, 개선안은 [8. 대용량(10만 건) 병목 분석과 개선안](#8-대용량10만-건-병목-분석과-개선안)에 따로 정리했습니다.

### 7-4. 데코레이터로 공통 관심사 분리

**공통 관심사**란 "모든 명령에 똑같이 필요한 일"입니다. 예외 처리, 로그 남기기, 시간 재기 같은 것들이죠.
이걸 명령 함수마다 복사해 넣으면 11개 함수에 같은 코드가 반복되고, 하나를 고칠 때 11군데를 고쳐야 합니다.
데코레이터는 **함수를 포장지로 감싸서**, 원래 함수는 건드리지 않고 앞뒤에 공통 동작을 붙여 줍니다.

```python
# budget_app/decorators.py
def log_execution(func: Callable[P, R]) -> Callable[P, R]:
    """함수 실행 시작/끝/실패와 걸린 시간을 로그 파일에 남긴다."""

    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        name = func.__name__
        start = time.perf_counter()                    # ① 시작 시간 기록
        logger.info("시작 %s", name)
        try:
            result = func(*args, **kwargs)             # ② 원래 함수 실행
        except BaseException as e:
            elapsed = (time.perf_counter() - start) * 1000
            logger.warning("실패 %s (%.1fms) %s: %s", name, elapsed, type(e).__name__, e)
            raise
        elapsed = (time.perf_counter() - start) * 1000  # ③ 걸린 시간 계산
        logger.info("완료 %s (%.1fms) 결과=%r", name, elapsed, result)
        return result

    return wrapper
```

적용은 함수 위에 한 줄만 붙이면 됩니다. 명령 함수 안에는 try/except 나 로그 코드가 없고 **해야 할 일만** 남습니다.

```python
@log_execution
def cmd_summary(args: argparse.Namespace, service: BudgetService) -> int:
    summary = service.monthly_summary(parse_month(args.month), args.top)
    print(fmt.summary_text(summary))
    return 0


@handle_errors          # 프로그램 전체를 감싸서 어떤 오류도 스택트레이스로 새어 나가지 않게 함
def main(argv: Sequence[str] | None = None) -> int:
    return run(argv)
```

`data/app.log` 에 실제로 남은 기록:

```text
2026-12-19 20:09:07,479 INFO 시작 cmd_summary
2026-12-19 20:09:07,479 INFO 완료 cmd_summary (0.3ms) 결과=0
2026-12-19 20:02:19,625 WARNING 실패 cmd_import (0.2ms) NotFoundError: 가져올 CSV 파일이 없습니다: nofile.csv
```

### 7-5. 타입 힌트로 입출력 계약 명확히 하기

타입 힌트는 함수의 **"계약서"** 입니다. 무엇을 받고 무엇을 돌려주는지 함수 첫 줄에 적어 두는 것이죠.

```python
def search(self, criteria: SearchCriteria, limit: int | None = None) -> list[Transaction]:
```

이 한 줄만 봐도 "검색 조건 객체를 받고, `limit` 은 정수이거나 생략 가능하며, 거래 목록을 돌려준다"는 걸 알 수 있습니다.
함수 내용을 읽지 않아도 사용법이 보입니다.

```python
TxType = Literal["income", "expense"]      # type 값은 이 두 개만 가능하다고 못 박음

class Transaction:
    type: TxType
    amount: int                             # 금액은 정수

def parse_date(text: str) -> str: ...       # 문자열을 받아 문자열을 돌려줌
def handle_errors(func: Callable[P, int]) -> Callable[P, int]: ...  # 데코레이터를 붙여도 원래 함수의 타입이 유지됨
```

**얻은 이점**
1. **실수를 미리 발견**: `amount: int` 인 곳에 문자열을 넣으면 편집기(VS Code)가 실행 전에 빨간 줄로 알려 줍니다.
2. **자동 완성**: `tx.` 만 쳐도 `date`, `amount`, `category` 같은 항목이 목록으로 뜹니다.
3. **읽기 쉬움**: 다른 사람(또는 미래의 나)이 함수 내용을 다 읽지 않아도 쓰는 법을 압니다.
4. 이 프로젝트의 모든 함수에 매개변수와 반환값 타입을 달았고, 엄격한 타입 검사(strict 모드)를 오류 없이 통과합니다.

---

## 8. 대용량(10만 건) 병목 분석과 개선안

[7-3](#7-3-yield-기반-제너레이터-스트리밍)에서 5만 건 메모리 테스트를 했고, 이 절에서는 **10만 건**에서 어디가 느려지는지(병목)와 어떻게 고칠 수 있는지를 정리합니다.

### 8-1. 측정 방법

- 거래 **100,000건**을 `transactions.jsonl` 에 미리 넣음 (파일 크기 약 **13MB**)
- 명령마다 **새 프로세스로 한 번씩** 실행하고, 걸린 시간과 최대 메모리를 측정
- 환경: Python 3.13, 일반 PC 1대 (참고: 파이썬을 아무것도 안 하고 켜기만 해도 약 13MB 사용)

```python
# 10만 건 테스트 파일 만들기 (측정용 스크립트 일부)
for i in range(1, 100001):
    f.write(json.dumps({"id": f"TX-{i:06d}", "type": "expense", "date": "2024-01-15",
                        "amount": 15000, "category": "food", "memo": "메모", "tags": []},
                       ensure_ascii=False) + "\n")
```

### 8-2. 측정 결과

| 명령 | 시간 | 최대 메모리 | 파일을 몇 번 훑나 |
| --- | --- | --- | --- |
| `list --limit 20` | 0.91초 | 19.8MB | 1번 (읽기) |
| `search --category food --q 김밥 --limit 20` | 0.84초 | 19.7MB | 1번 (읽기) |
| `search --category food` (limit 없음, 결과 18,032건) | 1.01초 | **37.2MB** | 1번 (읽기) + 결과 전부 보관 |
| `summary --month 2024-01` | 0.84초 | 19.7MB | 1번 (읽기) |
| `export --month 2024-01` (1,667건) | 0.86초 | 19.7MB | 1번 (읽기) |
| `add` | **1.61초** | 19.5MB | 2번 (다음 id 계산 + 예산 경고용 요약) |
| `update --id 50000` | **2.26초** | 19.8MB | 2번 (찾기 + 전체 다시 쓰기) |
| `delete --id 99999` | **2.29초** | 20.0MB | 2번 (찾기 + 전체 다시 쓰기) |

**알 수 있는 것**
1. **메모리는 10만 건에서도 약 20MB로 거의 일정**합니다. 파일(13MB)을 통째로 올리지 않고 한 줄씩 읽는 스트리밍이 제대로 작동한다는 뜻입니다.
2. **시간은 데이터 양에 비례**합니다. 모든 명령이 파일을 처음부터 끝까지 한 번 이상 훑기 때문입니다 (O(n)). 20만 건이면 약 2배가 걸립니다.
3. 파일을 **두 번** 훑는 `add`, `update`, `delete` 가 가장 느립니다.

### 8-3. 읽기 시간은 어디에 쓰이나 (10만 건 한 번 훑기)

| 단계 | 누적 시간 | 이 단계가 차지하는 비율 |
| --- | --- | --- |
| 파일에서 줄만 읽기 | 0.02초 | 약 3% |
| + `json.loads` 로 dict 만들기 | 0.19초 | 약 22% |
| + `Transaction` 만들면서 값 검증 (`__post_init__`) | 0.77초 | **약 75%** |

→ 디스크 읽기는 거의 시간이 안 들고, **읽을 때마다 하는 값 검증**(특히 날짜를 `datetime.strptime` 으로 확인하는 부분)이 가장 큰 병목입니다.

### 8-4. 병목 목록과 개선안

| # | 병목 | 원인 (코드 위치) | 10만 건에서의 영향 | 개선안 |
| --- | --- | --- | --- | --- |
| 1 | 읽을 때마다 값 검증 | `models.Transaction.__post_init__` 이 파일에서 읽은 줄도 다시 검사 | 읽기 시간의 약 75% | 저장할 때 이미 검증했으므로, 파일에서 읽을 때는 검증을 건너뛰는 별도 생성 경로(`from_trusted_dict`) 사용. 사용자 입력·CSV import 때만 검증 |
| 2 | `add` 가 다음 id 를 구하려고 전체 스캔 | `storage.TransactionRepository.next_number()` 가 모든 id 중 최댓값 계산 | 1.61초 중 약 0.8초 | 마지막 번호를 작은 메타 파일(예: `meta.json`)에 저장해 두고 1씩 올리기 → 파일 크기와 상관없이 즉시 |
| 3 | `update`/`delete` 가 두 번 훑고 전체를 다시 씀 | `require()` 로 한 번 찾고, `rewrite()` 로 또 한 번 읽으며 13MB 전체 재작성 | 2.3초 | ① 찾기와 재작성을 **한 번의 스캔**으로 합치기 ② 삭제는 "삭제 표시" 줄만 덧붙이고, 가끔 한꺼번에 정리(compaction) |
| 4 | 조회할 때마다 전체 스캔 | `summary`, `search`, `list`, `export` 모두 처음부터 끝까지 읽음 | 각 0.8~1초, 데이터에 비례해 증가 | 거래 파일을 **월별로 나누기** (`transactions-2024-01.jsonl`) → `summary --month 2024-01` 은 그 달 파일만 읽음. 월별 합계를 따로 저장(캐시) |
| 5 | `limit` 없는 `search` 의 결과 메모리 | 최신순 정렬을 위해 조건에 맞는 결과를 모두 보관 | 결과 18,032건에서 37MB | 기본 `--limit` 값 두기, 또는 결과를 페이지 단위로 보여 주기 |
| 6 | 큰 파일 재작성 시 디스크 사용 | 원자적 교체를 위해 임시 파일(13MB)을 한 벌 더 만듦 | 잠깐 디스크 2배 사용 | 월별 분할(4번)을 하면 다시 쓰는 파일 크기 자체가 작아짐 |

### 8-5. 개선 우선순위

| 순서 | 개선 | 난이도 | 기대 효과 (측정값 기준 예상) |
| --- | --- | --- | --- |
| 1 | 읽을 때 검증 생략 (#1) | 쉬움 | 읽기 0.77초 → 약 0.2초. 모든 명령이 빨라짐 |
| 2 | 다음 id 를 메타 파일에 저장 (#2) | 쉬움 | `add` 의 첫 번째 스캔이 사라짐 |
| 3 | update/delete 를 한 번의 스캔으로 (#3 ①) | 보통 | 2.3초 → 약 절반 |
| 4 | 월별 파일 분할 + 월별 합계 캐시 (#4) | 어려움 | `summary` 가 전체가 아니라 한 달 치만 읽음 |
| 5 | 100만 건 이상이거나 여러 명이 동시에 쓸 때 | 어려움 | 표준 라이브러리 `sqlite3` 로 저장소 교체 (이번 과제는 JSONL/CSV 조건이라 적용하지 않음) |

**계층을 나눈 덕분에 바꿀 곳이 정해져 있습니다.** 위 개선은 대부분 `storage.py`(저장소 계층)와 `models.py` 안에서 끝나고, `cli.py` 나 `services.py` 의 사용법은 그대로 둘 수 있습니다. ([7-2](#7-2-클래스모듈-구조와-계층별-책임) 참고)

---

## 9. 제약 사항 준수

**표준 라이브러리만 사용** — 프로그램에서 `import` 한 모듈 전체 목록입니다. 모두 파이썬에 기본으로 들어 있어 `pip install` 이 필요 없습니다.

```text
argparse, csv, dataclasses, datetime, functools, heapq, json, logging, os, pathlib,
re, shutil, sys, tempfile, time, typing, unicodedata, zipfile, collections, collections.abc
```

(테스트에서 추가로 쓰는 `unittest`, `io`, `contextlib`, `tracemalloc` 도 표준 라이브러리입니다.)

| 제약 | 지킨 방법 |
| --- | --- |
| Python 3.10 이상 | 3.10 문법(`ParamSpec`, `int \| None`) 사용 |
| 외부 라이브러리 금지 | 위 목록 참고, `requirements.txt` 없음 |
| JSONL 또는 CSV 중 1개 | JSONL |
| 저장 파일 3개 이상 분리 | transactions / categories / budgets |
| 옵션 표기 `-` 통일 | `--옵션` 표준 표기 + `-옵션` 도 동작 |
| 스택트레이스 출력 금지 | `@handle_errors` 가 예상 못한 오류까지 모두 잡아 `[오류]/[힌트]` 로 출력 (자세한 내용은 `app.log` 에만 기록) |
| 오류 시 exit code ≠ 0 | 1 / 2 / 3 / 4 / 130 |

---

## 10. 보너스 과제

| 보너스 | 구현 | 배움 포인트 |
| --- | --- | --- |
| ✅ 백업 기능 | `backup` → `data/backups/backup-YYYYMMDD-HHMMSS.zip` (저장 파일 3개를 압축) | 파일 처리 + 운영 안전장치 |
| ✅ 출력 포맷 테이블 정렬 | `formatters.py` — 외부 라이브러리 없이 문자열 정렬. 한글은 화면에서 2칸을 차지하므로 `unicodedata.east_asian_width` 로 실제 폭을 계산 | 콘솔 UX + 포맷터 분리 |
| ✅ 저장 원자성 강화 | update/delete 시 임시 파일에 쓰고 `os.replace`(rename)로 교체 | 파일 기반 트랜잭션/원자성 |
| ❌ 반복 내역 기능 | 미구현 | — |

```text
$ python -m budget_app backup
[백업 완료] data/backups/backup-20261219-200907.zip (파일 3개)
[안내] 복구하려면 zip 안의 파일을 data 폴더에 덮어쓰면 됩니다.
```

---

## 11. 테스트

표준 라이브러리 `unittest` 로 17개 테스트를 작성했습니다.

```bash
python -m unittest discover -s tests -v
```

| 테스트 | 확인하는 것 |
| --- | --- |
| `test_date` / `test_amount` / `test_type` | 잘못된 날짜·금액·타입 거부 |
| `test_three_files_and_defaults` | 저장 파일 3개 자동 생성, 기본 카테고리 |
| `test_add_list_latest_first` | 추가 후 최신순 정렬, id 형식 |
| `test_unknown_category_rejected` | 없는 카테고리 거부 |
| `test_update_delete_missing_id` | 수정·삭제, 없는 id 처리 |
| `test_search` | 기간 + 키워드 검색 |
| `test_summary_and_budget` | 수입/지출/잔액, TOP N, 사용률, 초과 금액, 데이터 없는 달 |
| `test_category_in_use` | 사용 중 카테고리 삭제 차단 / 대체 후 삭제 |
| `test_csv_roundtrip` | export 한 파일을 다시 import (쉼표 든 메모 포함) |
| `test_export_requires_period` | 기간 조건 없는 export 거부 |
| `test_streaming_uses_little_memory` | 5만 건 파일에서 메모리 2MB 미만 사용 |
| `test_single_dash_options` | `-limit` → `--limit` 변환 |
| `test_add_interactive_with_retry` | 대화형 재입력, 스택트레이스 없음 |
| `test_missing_id_exit_code` | 없는 id → 종료 코드 ≠ 0 |
| `test_corrupted_file_message` | 손상 파일 → 종료 코드 4, 스택트레이스 없음 |

```text
Ran 17 tests

OK
```

---

## 12. 전체 실행 기록 (오류 상황 포함)

빈 `data` 폴더에서 시작해 아래 순서대로 실행한 **실제 출력 전체**입니다. 각 명령 끝의 `(종료 코드 N)` 은 `echo $?` 로 확인한 종료 코드입니다.

```text
$ python -m budget_app category list
[안내] 저장 파일을 새로 만들었습니다: data/ (transactions.jsonl, categories.jsonl, budgets.jsonl)
[안내] 카테고리가 비어 있어 기본 카테고리를 만들었습니다: food, transport, rent, shopping, allowance, salary, etc
- food
- transport
- rent
- shopping
- allowance
- salary
- etc
(종료 코드 0)

$ python -m budget_app category add
카테고리명: snack
[저장 완료] category=snack
(종료 코드 0)

$ python -m budget_app add
[거래 추가] 항목을 차례로 입력하세요. (취소: Ctrl+C)
날짜(YYYY-MM-DD, 엔터=2026-12-19): 2024-13-40
[오류] 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD): '2024-13-40'
[힌트] 예: 2024-01-15 (존재하는 날짜여야 합니다)
날짜(YYYY-MM-DD, 엔터=2026-12-19): 2024-01-15
타입(income/expense): out
[오류] 허용되지 않은 타입입니다: 'out'
[힌트] income(수입) 또는 expense(지출) 중 하나를 입력하세요. (i / e 로 줄여도 됩니다)
타입(income/expense): expense
카테고리 [food, transport, rent, shopping, allowance, salary, etc, snack]: foood
[오류] 등록되지 않은 카테고리입니다: 'foood'
[힌트] 등록된 카테고리: food, transport, rent, shopping, allowance, salary, etc, snack  /  새로 만들기: python -m budget_app category add foood
카테고리 [food, transport, rent, shopping, allowance, salary, etc, snack]: food
금액(양수): -15000
[오류] 금액은 0보다 큰 양수여야 합니다: -15000
[힌트] 지출도 양수로 입력하고, 수입/지출은 타입(income/expense)으로 구분합니다.
금액(양수): 15000
메모(선택): 점심
태그(쉼표로 구분, 없으면 엔터): meal
[저장 완료] id=TX-000001
(종료 코드 0)

$ python -m budget_app import --from sample_import.csv
[완료] imported=5, skipped=2
  - 7번째 줄 건너뜀: 등록되지 않은 카테고리 'hobby'
  - 8번째 줄 건너뜀: 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD): '2024-13-01'
[힌트] 카테고리가 없어서 건너뛴 줄은 category add 로 등록한 뒤 다시 가져오세요.
(종료 코드 0)

$ python -m budget_app list --limit 3
ID        | 날짜       | 타입    | 카테고리  |   금액 | 메모          | 태그
----------+------------+---------+-----------+--------+---------------+-----
TX-000006 | 2024-01-20 | expense | shopping  | 25,000 | 겨울 장갑     |
TX-000001 | 2024-01-15 | expense | food      | 15,000 | 점심          | meal
TX-000005 | 2024-01-12 | expense | transport | 20,000 | 교통카드 충전 |

최신순 3건 (최대 3건 표시, --limit 으로 변경)
(종료 코드 0)

$ python -m budget_app search --from 2024-01-01 --to 2024-01-31 --category food
ID        | 날짜       | 타입    | 카테고리 |   금액 | 메모   | 태그
----------+------------+---------+----------+--------+--------+--------
TX-000001 | 2024-01-15 | expense | food     | 15,000 | 점심   | meal
TX-000004 | 2024-01-10 | expense | food     | 30,000 | 장보기 | grocery

검색 결과 2건 (최신순)
(종료 코드 0)

$ python -m budget_app search --q 장보기
ID        | 날짜       | 타입    | 카테고리 |   금액 | 메모   | 태그
----------+------------+---------+----------+--------+--------+--------
TX-000004 | 2024-01-10 | expense | food     | 30,000 | 장보기 | grocery

검색 결과 1건 (최신순)
(종료 코드 0)

$ python -m budget_app search --tag meal --type expense
ID        | 날짜       | 타입    | 카테고리 |   금액 | 메모 | 태그
----------+------------+---------+----------+--------+------+-----
TX-000001 | 2024-01-15 | expense | food     | 15,000 | 점심 | meal

검색 결과 1건 (최신순)
(종료 코드 0)

$ python -m budget_app budget set --month 2024-01 --amount 500000
[저장 완료] 2024-01 예산 500,000원
(종료 코드 0)

$ python -m budget_app summary --month 2024-01 --top 3
[2024-01 월별 요약]
총 수입 :      3,000,000원
총 지출 :        240,000원
잔액    :      2,760,000원
(거래 6건)

예산: 500,000원 (사용률 48.0%) [##########..........]
남은 예산: 260,000원

지출 TOP 3
 1) rent          150,000원  (62.5%)
 2) food           45,000원  (18.8%)
 3) shopping       25,000원  (10.4%)
(종료 코드 0)

$ python -m budget_app summary --month 2024-02
[2024-02 월별 요약]
데이터 없음 — 이 달에 등록된 거래가 없습니다.
(종료 코드 0)

$ python -m budget_app update --id TX-000001 --amount 18000 --memo 저녁
[수정 완료]
  이전: TX-000001 | 2024-01-15 | expense | food | 15,000원 | 점심 #meal
  이후: TX-000001 | 2024-01-15 | expense | food | 18,000원 | 저녁 #meal
(종료 코드 0)

$ python -m budget_app update --id TX-000099 --amount 1000
[오류] 없는 데이터입니다: id=TX-000099
[힌트] python -m budget_app list 로 id 를 확인하세요.
(종료 코드 3)

$ python -m budget_app delete --id TX-000006
[삭제 완료] id=TX-000006
  삭제된 내용: TX-000006 | 2024-01-20 | expense | shopping | 25,000원 | 겨울 장갑
(종료 코드 0)

$ python -m budget_app delete --id TX-000099
[오류] 없는 데이터입니다: id=TX-000099
[힌트] python -m budget_app list 로 id 를 확인하세요.
(종료 코드 3)

$ python -m budget_app category remove food
[오류] 'food' 카테고리를 사용하는 거래가 2건 있어 삭제할 수 없습니다.
[힌트] 대체 카테고리를 지정하세요. 예: category remove food --replace etc
(종료 코드 1)

$ python -m budget_app category remove food --replace etc
[삭제 완료] category=food (거래 2건을 'etc'(으)로 옮김)
(종료 코드 0)

$ python -m budget_app category remove snack
[삭제 완료] category=snack
(종료 코드 0)

$ python -m budget_app export --out export_2024-01.csv --month 2024-01
[완료] export_2024-01.csv (5 records)
(종료 코드 0)

$ python -m budget_app export --out all.csv
[오류] 내보낼 기간 조건이 필요합니다.
[힌트] --month YYYY-MM 또는 --from YYYY-MM-DD --to YYYY-MM-DD 중 하나 이상을 지정하세요.
(종료 코드 1)

$ python -m budget_app import --from nofile.csv
[오류] 가져올 CSV 파일이 없습니다: nofile.csv
[힌트] 파일 경로를 확인하세요. 예: import --from sample_import.csv
(종료 코드 3)

$ python -m budget_app budget set --month 2024-01 --amount 200000
[저장 완료] 2024-01 예산 200,000원 (이전: 500,000원)
(종료 코드 0)

$ python -m budget_app summary --month 2024-01 --top 3
[2024-01 월별 요약]
총 수입 :      3,000,000원
총 지출 :        218,000원
잔액    :      2,782,000원
(거래 5건)

예산: 200,000원 (사용률 109.0%) [####################]
⚠ [경고] 예산을 18,000원 초과했습니다!

지출 TOP 3
 1) rent           150,000원  (68.8%)
 2) etc             48,000원  (22.0%)
 3) transport       20,000원  (9.2%)
(종료 코드 0)

$ python -m budget_app summary --month 2024-1
[오류] 월 형식이 올바르지 않습니다 (YYYY-MM): '2024-1'
[힌트] 예: 2024-01
(종료 코드 1)

$ python -m budget_app list -limit 0
[오류] 명령어 사용법이 올바르지 않습니다: argument --limit: 1 이상이어야 합니다: 0
[힌트] python -m budget_app list --help 로 사용법을 확인하세요.
(종료 코드 2)

$ python -m budget_app backup
[백업 완료] data/backups/backup-20261219-200907.zip (파일 3개)
[안내] 복구하려면 zip 안의 파일을 data 폴더에 덮어쓰면 됩니다.
(종료 코드 0)
```

---

## 13. 전체 소스 코드

파일 이름을 누르면 코드가 펼쳐집니다.

<details>
<summary><b>budget_app/__main__.py</b> — 시작점 (4줄)</summary>

```python
"""`python -m budget_app <command>` 으로 실행했을 때의 시작점."""
from .cli import main

raise SystemExit(main())
```

</details>

<details>
<summary><b>budget_app/cli.py</b> — CLI 계층 — 명령어 해석, 대화형 입력, 화면 출력 (378줄)</summary>

```python
"""CLI 계층: 명령어 해석(argparse), 대화형 입력(input), 화면 출력(print)만 담당한다.

규칙 판단은 services.BudgetService 에게, 파일 처리는 storage 에게 맡긴다.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from collections.abc import Callable, Sequence
from datetime import date
from pathlib import Path
from typing import NoReturn, TypeVar

from . import formatters as fmt
from .decorators import handle_errors, log_execution, print_error, setup_logging
from .errors import AppError
from .models import (
    SearchCriteria,
    normalize_tx_id,
    parse_amount,
    parse_category_name,
    parse_date,
    parse_month,
    parse_tags,
    parse_type,
)
from .services import BudgetService, TransactionChanges, ensure_valid_range

T = TypeVar("T")
Handler = Callable[[argparse.Namespace, BudgetService], int]

PROG = "python -m budget_app"
DEFAULT_DATA_DIR = "data"
DEFAULT_LIST_LIMIT = 20


# =============================================================================
# 대화형 입력 도우미
# =============================================================================
def ask(prompt: str, parse: Callable[[str], T], default: str | None = None) -> T:
    """올바른 값이 들어올 때까지 다시 묻는다."""
    while True:
        raw = input(prompt).strip()
        if raw == "" and default is not None:
            raw = default
        try:
            return parse(raw)
        except AppError as e:  # 형식 오류든, 없는 카테고리든 → 안내하고 다시 묻는다
            print_error(e.message, e.hint)


# =============================================================================
# 명령 처리 함수들: (args, service) -> 종료 코드
# =============================================================================
@log_execution
def cmd_add(args: argparse.Namespace, service: BudgetService) -> int:
    today = date.today().isoformat()
    categories = service.list_categories()
    print("[거래 추가] 항목을 차례로 입력하세요. (취소: Ctrl+C)")
    tx_date = ask(f"날짜(YYYY-MM-DD, 엔터={today}): ", parse_date, default=today)
    tx_type = ask("타입(income/expense): ", parse_type)
    category = ask(f"카테고리 [{', '.join(categories)}]: ", service.require_category)
    amount = ask("금액(양수): ", parse_amount)
    memo = input("메모(선택): ").strip()
    tags = parse_tags(input("태그(쉼표로 구분, 없으면 엔터): "))

    tx = service.add_transaction(date=tx_date, type=tx_type, category=category,
                                 amount=amount, memo=memo, tags=tags)
    print(f"[저장 완료] id={tx.id}")
    if tx.type == "expense":
        _warn_if_over_budget(service, tx.month)
    return 0


def _warn_if_over_budget(service: BudgetService, month: str) -> None:
    summary = service.monthly_summary(month, top=0)
    if summary.budget is None or summary.usage_rate is None:
        return
    if summary.over_budget > 0:
        print(f"⚠ [경고] {month} 예산을 {fmt.won(summary.over_budget)} 초과했습니다! "
              f"(사용률 {summary.usage_rate:.1f}%)")
    elif summary.usage_rate >= 80:
        print(f"[주의] {month} 예산의 {summary.usage_rate:.0f}%를 사용했습니다.")


@log_execution
def cmd_list(args: argparse.Namespace, service: BudgetService) -> int:
    transactions = service.recent(args.limit)
    if not transactions:
        print("등록된 거래가 없습니다. 먼저 'add' 로 거래를 추가하세요.")
        return 0
    print(fmt.transactions_table(transactions))
    print(f"\n최신순 {len(transactions)}건 (최대 {args.limit}건 표시, --limit 으로 변경)")
    return 0


def _criteria_from_args(args: argparse.Namespace) -> SearchCriteria:
    date_from = parse_date(args.date_from) if args.date_from else None
    date_to = parse_date(args.date_to) if args.date_to else None
    ensure_valid_range(date_from, date_to)
    return SearchCriteria(
        date_from=date_from,
        date_to=date_to,
        month=parse_month(args.month) if getattr(args, "month", None) else None,
        category=parse_category_name(args.category) if args.category else None,
        type=parse_type(args.type) if args.type else None,
        keyword=getattr(args, "q", None) or None,
        tag=getattr(args, "tag", None) or None,
    )


@log_execution
def cmd_search(args: argparse.Namespace, service: BudgetService) -> int:
    criteria = _criteria_from_args(args)
    results = service.search(criteria, args.limit)
    if not results:
        print("조건에 맞는 거래가 없습니다.")
        return 0
    print(fmt.transactions_table(results))
    print(f"\n검색 결과 {len(results)}건 (최신순)")
    return 0


@log_execution
def cmd_summary(args: argparse.Namespace, service: BudgetService) -> int:
    summary = service.monthly_summary(parse_month(args.month), args.top)
    print(fmt.summary_text(summary))
    return 0


@log_execution
def cmd_budget(args: argparse.Namespace, service: BudgetService) -> int:
    if args.action == "set":
        budget, previous = service.set_budget(parse_month(args.month), args.amount)
        note = f" (이전: {fmt.won(previous.amount)})" if previous else ""
        print(f"[저장 완료] {budget.month} 예산 {fmt.won(budget.amount)}{note}")
    elif args.action == "get":
        month = parse_month(args.month)
        found = service.get_budget(month)
        print(f"{month} 예산: {fmt.won(found.amount)}" if found
              else f"{month} 예산이 설정되어 있지 않습니다.")
    else:  # list
        print(fmt.budgets_text(service.list_budgets()))
    return 0


@log_execution
def cmd_category(args: argparse.Namespace, service: BudgetService) -> int:
    if args.action == "add":
        name = args.name if args.name else ask("카테고리명: ", parse_category_name)
        added = service.add_category(name)
        print(f"[저장 완료] category={added}")
    elif args.action == "list":
        names = service.list_categories()
        print("\n".join(f"- {n}" for n in names) if names else "등록된 카테고리가 없습니다.")
    else:  # remove
        moved = service.remove_category(args.name, args.replace)
        extra = f" (거래 {moved}건을 '{args.replace}'(으)로 옮김)" if moved else ""
        print(f"[삭제 완료] category={parse_category_name(args.name)}{extra}")
    return 0


@log_execution
def cmd_update(args: argparse.Namespace, service: BudgetService) -> int:
    changes = TransactionChanges(date=args.date, type=args.type, category=args.category,
                                 amount=args.amount, memo=args.memo, tags=args.tags)
    before, after = service.update_transaction(normalize_tx_id(args.id), changes)
    print("[수정 완료]")
    print(f"  이전: {fmt.transaction_line(before)}")
    print(f"  이후: {fmt.transaction_line(after)}")
    return 0


@log_execution
def cmd_delete(args: argparse.Namespace, service: BudgetService) -> int:
    tx_id = normalize_tx_id(args.id)
    removed = service.delete_transaction(tx_id)  # 없는 id 면 '없는 데이터' 오류
    print(f"[삭제 완료] id={tx_id}")
    print(f"  삭제된 내용: {fmt.transaction_line(removed)}")
    return 0


@log_execution
def cmd_import(args: argparse.Namespace, service: BudgetService) -> int:
    result = service.import_csv(Path(args.src))
    print(f"[완료] imported={result.imported}, skipped={len(result.skipped)}")
    for line_no, reason in result.skipped:
        print(f"  - {line_no}번째 줄 건너뜀: {reason}")
    if result.skipped:
        print("[힌트] 카테고리가 없어서 건너뛴 줄은 category add 로 등록한 뒤 다시 가져오세요.")
    return 0


@log_execution
def cmd_export(args: argparse.Namespace, service: BudgetService) -> int:
    out = Path(args.out)
    count = service.export_csv(out, _criteria_from_args(args))
    print(f"[완료] {out} ({count} records)")
    return 0


@log_execution
def cmd_backup(args: argparse.Namespace, service: BudgetService) -> int:
    path, files = service.backup()
    print(f"[백업 완료] {path} (파일 {files}개)")
    print("[안내] 복구하려면 zip 안의 파일을 data 폴더에 덮어쓰면 됩니다.")
    return 0


# =============================================================================
# argparse 설정
# =============================================================================
class KoreanArgumentParser(argparse.ArgumentParser):
    """옵션 오류도 '[오류] + [힌트]' 형식으로 출력한다."""

    def error(self, message: str) -> NoReturn:
        print_error(f"명령어 사용법이 올바르지 않습니다: {message}",
                    f"{self.prog} --help 로 사용법을 확인하세요.")
        raise SystemExit(2)


EXAMPLES = f"""\
예시:
  {PROG} add
  {PROG} list --limit 10
  {PROG} search --from 2024-01-01 --to 2024-01-31 --category food
  {PROG} summary --month 2024-01 --top 3
  {PROG} budget set --month 2024-01 --amount 500000
  {PROG} category add snack
  {PROG} update --id TX-000012 --amount 18000
  {PROG} delete --id TX-000012
  {PROG} export --out jan.csv --month 2024-01
  {PROG} import --from sample_import.csv

옵션은 --limit 처럼 쓰며, -limit 처럼 한 줄(-)로 써도 똑같이 동작합니다.
"""


def build_parser() -> argparse.ArgumentParser:
    # --data-dir 은 명령 앞/뒤 어디에 써도 되도록 모든 하위 명령에 공통으로 붙인다.
    common = KoreanArgumentParser(add_help=False)
    common.add_argument("--data-dir", default=argparse.SUPPRESS, metavar="DIR",
                        help=f"저장 폴더 (기본: ./{DEFAULT_DATA_DIR}, 환경변수 BUDGET_DATA_DIR)")

    parser = KoreanArgumentParser(
        prog=PROG, parents=[common], epilog=EXAMPLES,
        description="나만의 용돈 기입장 — 파일 기반 콘솔 가계부",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", metavar="<command>", required=True,
                                parser_class=KoreanArgumentParser)

    def command(name: str, help_text: str, handler: Handler) -> argparse.ArgumentParser:
        p = sub.add_parser(name, parents=[common], help=help_text, description=help_text)
        p.set_defaults(handler=handler)
        return p

    command("add", "거래 추가 (대화형 입력)", cmd_add)

    p = command("list", "거래 목록 (최신순)", cmd_list)
    p.add_argument("--limit", type=positive_int, default=DEFAULT_LIST_LIMIT, metavar="N",
                   help=f"최대 표시 개수 (기본 {DEFAULT_LIST_LIMIT})")

    p = command("search", "조건으로 거래 검색 (최신순)", cmd_search)
    add_period_options(p)
    add_filter_options(p)
    p.add_argument("--q", "-q", metavar="KEYWORD", help="메모에 포함된 키워드")
    p.add_argument("--tag", metavar="TAG", help="태그")
    p.add_argument("--limit", type=positive_int, default=None, metavar="N",
                   help="최대 표시 개수 (기본: 전부)")

    p = command("summary", "월별 요약 (수입/지출/잔액/예산/TOP N)", cmd_summary)
    p.add_argument("--month", required=True, metavar="YYYY-MM", help="요약할 달")
    p.add_argument("--top", type=positive_int, default=5, metavar="N",
                   help="지출 상위 카테고리 개수 (기본 5)")

    p = command("budget", "월 예산 설정/조회", cmd_budget)
    actions = p.add_subparsers(dest="action", metavar="<set|get|list>", required=True,
                               parser_class=KoreanArgumentParser)
    a = actions.add_parser("set", parents=[common], help="월 예산 저장")
    a.add_argument("--month", required=True, metavar="YYYY-MM")
    a.add_argument("--amount", required=True, metavar="금액")
    a = actions.add_parser("get", parents=[common], help="월 예산 조회")
    a.add_argument("--month", required=True, metavar="YYYY-MM")
    actions.add_parser("list", parents=[common], help="모든 예산 보기")

    p = command("category", "카테고리 추가/목록/삭제", cmd_category)
    actions = p.add_subparsers(dest="action", metavar="<add|list|remove>", required=True,
                               parser_class=KoreanArgumentParser)
    a = actions.add_parser("add", parents=[common], help="카테고리 추가 (이름 생략 시 대화형)")
    a.add_argument("name", nargs="?", help="카테고리 이름")
    actions.add_parser("list", parents=[common], help="카테고리 목록")
    a = actions.add_parser("remove", parents=[common], help="카테고리 삭제")
    a.add_argument("name", help="삭제할 카테고리")
    a.add_argument("--replace", metavar="CATEGORY",
                   help="이 카테고리를 쓰는 거래를 옮길 대체 카테고리 (사용 중이면 필수)")

    p = command("update", "거래 수정 (옵션 방식: 바꿀 항목만 지정)", cmd_update)
    p.add_argument("--id", required=True, help="수정할 거래 id (예: TX-000012)")
    p.add_argument("--date", metavar="YYYY-MM-DD")
    p.add_argument("--type", metavar="income|expense")
    p.add_argument("--category")
    p.add_argument("--amount")
    p.add_argument("--memo", help='메모 (빈 값 "" 이면 메모 지움)')
    p.add_argument("--tags", help='쉼표 구분 태그 (빈 값 "" 이면 태그 지움)')

    p = command("delete", "거래 삭제", cmd_delete)
    p.add_argument("--id", required=True, help="삭제할 거래 id")

    p = command("import", "CSV 에서 거래 가져오기", cmd_import)
    p.add_argument("--from", dest="src", required=True, metavar="CSV", help="가져올 CSV 파일")

    p = command("export", "조건에 맞는 거래를 CSV 로 내보내기", cmd_export)
    p.add_argument("--out", required=True, metavar="CSV", help="저장할 CSV 파일")
    p.add_argument("--month", metavar="YYYY-MM")
    add_period_options(p)
    add_filter_options(p)

    command("backup", "저장 파일을 타임스탬프 zip 으로 백업 (보너스)", cmd_backup)
    return parser


def add_period_options(p: argparse.ArgumentParser) -> None:
    p.add_argument("--from", dest="date_from", metavar="YYYY-MM-DD", help="시작일(포함)")
    p.add_argument("--to", dest="date_to", metavar="YYYY-MM-DD", help="종료일(포함)")


def add_filter_options(p: argparse.ArgumentParser) -> None:
    p.add_argument("--category", help="카테고리")
    p.add_argument("--type", metavar="income|expense", help="거래 타입")


def positive_int(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"정수가 아닙니다: {text}") from None
    if value <= 0:
        raise argparse.ArgumentTypeError(f"1 이상이어야 합니다: {text}")
    return value


_SINGLE_DASH_LONG = re.compile(r"^-[A-Za-z][A-Za-z-]+(=.*)?$")


def normalize_argv(argv: Sequence[str]) -> list[str]:
    """'-limit 3' 처럼 한 줄 대시로 쓴 긴 옵션을 '--limit 3' 으로 바꿔 준다."""
    out: list[str] = []
    passthrough = False
    for token in argv:
        if token == "--":
            passthrough = True
        out.append("-" + token if not passthrough and _SINGLE_DASH_LONG.match(token) else token)
    return out


# =============================================================================
# 진입점
# =============================================================================
def run(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(normalize_argv(sys.argv[1:] if argv is None else argv))
    data_dir = Path(getattr(args, "data_dir", None)
                    or os.environ.get("BUDGET_DATA_DIR") or DEFAULT_DATA_DIR)
    setup_logging(data_dir / "app.log")

    service = BudgetService(data_dir)
    for notice in service.initialize():
        print(notice)

    handler: Handler = args.handler
    return handler(args, service)


@handle_errors
def main(argv: Sequence[str] | None = None) -> int:
    return run(argv)
```

</details>

<details>
<summary><b>budget_app/services.py</b> — 서비스 계층 — 가계부 규칙 (301줄)</summary>

```python
"""서비스 계층: '가계부의 규칙'을 담당한다.

CLI(화면)와 저장소(파일) 사이에서
- 카테고리가 등록돼 있는지, 예산을 넘었는지 같은 업무 규칙을 확인하고
- 저장소의 스트림(제너레이터)을 걸러내고 모아서 결과를 만든다.
print() 는 쓰지 않는다. 결과를 돌려주면 출력은 CLI 가 한다.
"""
from __future__ import annotations

import csv
import heapq
import zipfile
from collections import defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field, replace
from datetime import datetime
from pathlib import Path

from .errors import AppError, NotFoundError, ValidationError
from .models import (
    UNASSIGNED_ID,
    Budget,
    MonthlySummary,
    SearchCriteria,
    Transaction,
    parse_amount,
    parse_category_name,
    parse_date,
    parse_tags,
    parse_type,
)
from .storage import (
    BUDGETS_FILE,
    CATEGORIES_FILE,
    TRANSACTIONS_FILE,
    BudgetStore,
    CategoryStore,
    TransactionRepository,
)

CSV_COLUMNS: tuple[str, ...] = ("date", "type", "category", "amount", "memo", "tags")
CSV_REQUIRED: frozenset[str] = frozenset({"date", "type", "category", "amount"})


@dataclass
class ImportResult:
    imported: int = 0
    skipped: list[tuple[int, str]] = field(default_factory=list)  # (CSV 줄 번호, 사유)


@dataclass(frozen=True)
class TransactionChanges:
    """update 에서 바꿀 값들. None 이면 '바꾸지 않음'."""

    date: str | None = None
    type: str | None = None
    category: str | None = None
    amount: str | None = None
    memo: str | None = None
    tags: str | None = None

    def is_empty(self) -> bool:
        return all(v is None for v in (self.date, self.type, self.category,
                                       self.amount, self.memo, self.tags))


def latest_first(stream: Iterable[Transaction], limit: int | None = None) -> list[Transaction]:
    """최신순 정렬. limit 이 있으면 heapq 로 '상위 N개만' 메모리에 유지한다."""
    if limit is None:
        return sorted(stream, key=Transaction.sort_key, reverse=True)
    return heapq.nlargest(limit, stream, key=Transaction.sort_key)


class BudgetService:
    """가계부 기능 전체를 제공하는 서비스."""

    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir
        self.transactions = TransactionRepository(data_dir / TRANSACTIONS_FILE)
        self.categories = CategoryStore(data_dir / CATEGORIES_FILE)
        self.budgets = BudgetStore(data_dir / BUDGETS_FILE)

    # ----------------------------------------------------------------- 초기화
    def initialize(self) -> list[str]:
        """저장 파일이 없으면 만들고, 사용자에게 보여 줄 안내 문구를 돌려준다."""
        notices: list[str] = []
        created = [
            store.file.path.name
            for store in (self.transactions, self.categories, self.budgets)
            if store.file.ensure_exists()
        ]
        if created:
            notices.append(f"[안내] 저장 파일을 새로 만들었습니다: {self.data_dir}/ ({', '.join(created)})")
        if self.categories.seed_defaults_if_empty():
            notices.append("[안내] 카테고리가 비어 있어 기본 카테고리를 만들었습니다: "
                           + ", ".join(self.categories.list()))
        return notices

    # ----------------------------------------------------------------- 카테고리
    def list_categories(self) -> list[str]:
        return self.categories.list()

    def require_category(self, name: str) -> str:
        name = parse_category_name(name)
        if not self.categories.exists(name):
            raise NotFoundError(
                f"등록되지 않은 카테고리입니다: '{name}'",
                f"등록된 카테고리: {', '.join(self.categories.list()) or '(없음)'}"
                f"  /  새로 만들기: python -m budget_app category add {name}",
            )
        return name

    def add_category(self, name: str) -> str:
        name = parse_category_name(name)
        if self.categories.exists(name):
            raise ValidationError(f"이미 있는 카테고리입니다: '{name}'",
                                  "python -m budget_app category list 로 목록을 확인하세요.")
        self.categories.add(name)
        return name

    def remove_category(self, name: str, replace_with: str | None = None) -> int:
        """카테고리 삭제. 사용 중이면 대체 카테고리가 있어야 한다. 옮긴 거래 수를 돌려준다."""
        name = self.require_category(name)
        in_use = self.transactions.count_where(lambda tx: tx.category == name)
        moved = 0
        if in_use:
            if replace_with is None:
                raise ValidationError(
                    f"'{name}' 카테고리를 사용하는 거래가 {in_use}건 있어 삭제할 수 없습니다.",
                    f"대체 카테고리를 지정하세요. 예: category remove {name} --replace etc",
                )
            target = self.require_category(replace_with)
            if target == name:
                raise ValidationError("대체 카테고리는 삭제할 카테고리와 달라야 합니다.",
                                      "다른 카테고리 이름을 입력하세요.")
            moved = self.transactions.rename_category(name, target)  # 거래 먼저 옮기고
        self.categories.remove(name)                                  # 그다음 카테고리 삭제
        return moved

    # ----------------------------------------------------------------- 거래 CRUD
    def add_transaction(self, *, date: str, type: str, category: str, amount: str | int,
                        memo: str = "", tags: str | list[str] | None = None) -> Transaction:
        draft = Transaction(
            id=UNASSIGNED_ID, type=parse_type(type), date=parse_date(date),
            amount=parse_amount(amount), category=self.require_category(category),
            memo=memo, tags=parse_tags(tags),
        )
        return self.transactions.add(draft)

    def get_transaction(self, tx_id: str) -> Transaction:
        return self.transactions.require(tx_id)

    def update_transaction(self, tx_id: str,
                           changes: TransactionChanges) -> tuple[Transaction, Transaction]:
        if changes.is_empty():
            raise ValidationError(
                "수정할 항목이 없습니다.",
                "예: update --id TX-000012 --amount 18000 --memo 저녁",
            )
        before = self.transactions.require(tx_id)
        after = replace(
            before,
            date=parse_date(changes.date) if changes.date is not None else before.date,
            type=parse_type(changes.type) if changes.type is not None else before.type,
            category=(self.require_category(changes.category)
                      if changes.category is not None else before.category),
            amount=parse_amount(changes.amount) if changes.amount is not None else before.amount,
            memo=changes.memo if changes.memo is not None else before.memo,
            tags=parse_tags(changes.tags) if changes.tags is not None else before.tags,
        )
        self.transactions.replace_one(after)
        return before, after

    def delete_transaction(self, tx_id: str) -> Transaction:
        return self.transactions.delete(tx_id)

    # ----------------------------------------------------------------- 조회
    def iter_matching(self, criteria: SearchCriteria) -> Iterator[Transaction]:
        """조건에 맞는 거래만 흘려보내는 제너레이터 (파일을 통째로 읽지 않음)."""
        return (tx for tx in self.transactions.iter_all() if criteria.matches(tx))

    def recent(self, limit: int) -> list[Transaction]:
        return latest_first(self.transactions.iter_all(), limit)

    def search(self, criteria: SearchCriteria, limit: int | None = None) -> list[Transaction]:
        return latest_first(self.iter_matching(criteria), limit)

    # ----------------------------------------------------------------- 요약/예산
    def monthly_summary(self, month: str, top: int = 5) -> MonthlySummary:
        income = expense = count = 0
        by_category: dict[str, int] = defaultdict(int)
        for tx in self.iter_matching(SearchCriteria(month=month)):
            count += 1
            if tx.type == "income":
                income += tx.amount
            else:
                expense += tx.amount
                by_category[tx.category] += tx.amount
        ranked = sorted(by_category.items(), key=lambda kv: (-kv[1], kv[0]))[:top]
        budget = self.budgets.get(month)
        return MonthlySummary(
            month=month, count=count, income=income, expense=expense,
            top_categories=ranked, budget=budget.amount if budget else None,
        )

    def set_budget(self, month: str, amount: str | int) -> tuple[Budget, Budget | None]:
        budget = Budget(month=month, amount=parse_amount(amount))
        previous = self.budgets.set(budget)
        return budget, previous

    def get_budget(self, month: str) -> Budget | None:
        return self.budgets.get(month)

    def list_budgets(self) -> list[Budget]:
        return self.budgets.list()

    # ----------------------------------------------------------------- CSV
    def import_csv(self, path: Path) -> ImportResult:
        if not path.is_file():
            raise NotFoundError(f"가져올 CSV 파일이 없습니다: {path}",
                                "파일 경로를 확인하세요. 예: import --from sample_import.csv")
        result = ImportResult()
        drafts: list[Transaction] = []
        categories = set(self.categories.list())
        try:
            # utf-8-sig: 엑셀이 붙이는 BOM 이 있어도 읽을 수 있게
            with path.open(newline="", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                headers = {(h or "").strip().lower() for h in (reader.fieldnames or [])}
                missing = CSV_REQUIRED - headers
                if missing:
                    raise ValidationError(
                        f"CSV 필수 컬럼이 없습니다: {', '.join(sorted(missing))}",
                        "첫 줄(헤더)은 date,type,category,amount,memo,tags 여야 합니다.",
                    )
                for row in reader:
                    line_no = reader.line_num
                    clean = {(k or "").strip().lower(): (v or "").strip()
                             for k, v in row.items() if k}
                    try:
                        category = parse_category_name(clean["category"])
                        if category not in categories:
                            raise ValidationError(f"등록되지 않은 카테고리 '{category}'")
                        drafts.append(Transaction(
                            id=UNASSIGNED_ID, type=parse_type(clean["type"]),
                            date=parse_date(clean["date"]), amount=parse_amount(clean["amount"]),
                            category=category, memo=clean.get("memo", ""),
                            tags=parse_tags(clean.get("tags", "")),
                        ))
                    except ValidationError as e:
                        result.skipped.append((line_no, e.message))
        except UnicodeDecodeError:
            raise ValidationError(f"UTF-8 로 읽을 수 없는 파일입니다: {path}",
                                  "엑셀에서는 'CSV UTF-8(쉼표로 분리)' 형식으로 저장하세요.") from None
        except csv.Error as e:
            raise ValidationError(f"CSV 형식이 올바르지 않습니다: {e}",
                                  "쉼표와 따옴표가 짝이 맞는지 확인하세요.") from None
        # 파일 전체를 검사한 뒤 한 번에 저장 → 파일 오류가 나면 아무것도 저장되지 않음
        result.imported = len(self.transactions.add_many(drafts))
        return result

    def export_csv(self, path: Path, criteria: SearchCriteria) -> int:
        if not (criteria.month or criteria.date_from or criteria.date_to):
            raise ValidationError(
                "내보낼 기간 조건이 필요합니다.",
                "--month YYYY-MM 또는 --from YYYY-MM-DD --to YYYY-MM-DD 중 하나 이상을 지정하세요.",
            )
        if path.parent and not path.parent.exists():
            raise NotFoundError(f"저장할 폴더가 없습니다: {path.parent}", "폴더를 먼저 만들거나 경로를 확인하세요.")
        count = 0
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(CSV_COLUMNS)
            for tx in self.iter_matching(criteria):  # 스트리밍: 한 건씩 읽고 바로 씀
                writer.writerow([tx.date, tx.type, tx.category, tx.amount,
                                 tx.memo, ",".join(tx.tags)])
                count += 1
        return count

    # ----------------------------------------------------------------- 백업 (보너스)
    def backup(self) -> tuple[Path, int]:
        backup_dir = self.data_dir / "backups"
        backup_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        target = backup_dir / f"backup-{stamp}.zip"
        files = [self.data_dir / n for n in (TRANSACTIONS_FILE, CATEGORIES_FILE, BUDGETS_FILE)]
        try:
            with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                for file in files:
                    if file.exists():
                        zf.write(file, arcname=file.name)
        except OSError:
            target.unlink(missing_ok=True)
            raise
        return target, sum(1 for f in files if f.exists())


def ensure_valid_range(date_from: str | None, date_to: str | None) -> None:
    if date_from and date_to and date_from > date_to:
        raise AppError(f"시작일({date_from})이 종료일({date_to})보다 늦습니다.",
                       "--from 은 --to 보다 같거나 이른 날짜여야 합니다.")
```

</details>

<details>
<summary><b>budget_app/storage.py</b> — 저장소 계층 — JSONL 파일 읽기/쓰기 (235줄)</summary>

```python
"""저장소 계층: JSONL 파일 읽기/쓰기만 책임진다.

- JSONL = 한 줄에 JSON 객체 하나. 줄 단위로 읽을 수 있어 스트리밍에 잘 맞는다.
- 읽기는 제너레이터(yield)로 한 줄씩 → 파일이 아무리 커도 메모리에 한 건씩만 올라간다.
- 수정/삭제는 '임시 파일에 새로 쓰고 → os.replace 로 한 번에 교체'(원자적 교체).
  중간에 프로그램이 죽어도 원본 파일은 멀쩡하다.
"""
from __future__ import annotations

import json
import os
import shutil
import tempfile
from collections.abc import Callable, Iterable, Iterator
from dataclasses import replace
from pathlib import Path
from typing import Any

from .errors import AppError, NotFoundError, StorageError
from .models import (
    DEFAULT_CATEGORIES,
    UNASSIGNED_ID,
    Budget,
    Transaction,
    format_tx_id,
    tx_id_number,
)

TRANSACTIONS_FILE = "transactions.jsonl"
CATEGORIES_FILE = "categories.jsonl"
BUDGETS_FILE = "budgets.jsonl"


class JsonlFile:
    """JSONL 파일 하나를 다루는 작은 도우미."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def ensure_exists(self) -> bool:
        """파일이 없으면 빈 파일을 만든다. 새로 만들었으면 True."""
        if self.path.exists():
            return False
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.touch()
        return True

    def iter_records(self) -> Iterator[dict[str, Any]]:
        """파일을 한 줄씩 읽어 dict 를 하나씩 내보낸다(yield)."""
        if not self.path.exists():
            return
        with self.path.open(encoding="utf-8") as f:
            for line_no, line in enumerate(f, start=1):
                line = line.strip()
                if not line:
                    continue
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    raise self._corrupted(line_no) from None
                if not isinstance(record, dict):
                    raise self._corrupted(line_no)
                yield record

    def append(self, records: Iterable[dict[str, Any]]) -> int:
        """파일 끝에 기록을 덧붙인다. 덧붙인 개수를 돌려준다."""
        count = 0
        with self.path.open("a", encoding="utf-8") as f:
            for record in records:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
                count += 1
            f.flush()
            os.fsync(f.fileno())
        return count

    def rewrite(self, records: Iterable[dict[str, Any]]) -> int:
        """파일 전체를 새 내용으로 '원자적으로' 교체한다.

        records 가 이 파일을 읽는 제너레이터여도 괜찮다:
        원본을 읽으면서 임시 파일에 쓰고, 다 쓴 뒤에야 원본과 바꾸기 때문이다.
        """
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(
            dir=self.path.parent, prefix=f".{self.path.name}.", suffix=".tmp"
        )
        count = 0
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as tmp:
                for record in records:
                    tmp.write(json.dumps(record, ensure_ascii=False) + "\n")
                    count += 1
                tmp.flush()
                os.fsync(tmp.fileno())
            # mkstemp 은 권한을 600 으로 만드므로, 원본 파일의 권한을 그대로 이어받는다
            if self.path.exists():
                shutil.copymode(self.path, tmp_name)
            else:
                os.chmod(tmp_name, 0o644)
            os.replace(tmp_name, self.path)  # 같은 폴더 안에서의 교체는 원자적
        except BaseException:
            Path(tmp_name).unlink(missing_ok=True)  # 실패하면 임시 파일만 지우고 원본은 그대로
            raise
        return count

    def _corrupted(self, line_no: int) -> StorageError:
        return StorageError(
            f"저장 파일이 손상되었습니다: {self.path} ({line_no}번째 줄)",
            "해당 줄을 직접 고치거나 지운 뒤 다시 실행하세요. backup 명령으로 만든 백업에서 복구할 수도 있습니다.",
        )


class TransactionRepository:
    """거래 내역 저장소 (transactions.jsonl)."""

    def __init__(self, path: Path) -> None:
        self.file = JsonlFile(path)

    def iter_all(self) -> Iterator[Transaction]:
        """저장된 순서대로 거래를 하나씩 내보낸다 (스트리밍)."""
        for line_no, record in enumerate(self.file.iter_records(), start=1):
            try:
                yield Transaction.from_dict(record)
            except (KeyError, TypeError, AppError):
                raise StorageError(
                    f"거래 파일에 잘못된 기록이 있습니다: {self.file.path} ({line_no}번째 기록)",
                    "id/type/date/amount/category 값이 올바른지 확인하세요.",
                ) from None

    def next_number(self) -> int:
        return max((tx_id_number(tx.id) for tx in self.iter_all()), default=0) + 1

    def add_many(self, drafts: Iterable[Transaction]) -> list[Transaction]:
        """id 가 없는 거래들에 새 id 를 붙여 저장한다."""
        number = self.next_number()
        saved: list[Transaction] = []
        for draft in drafts:
            saved.append(replace(draft, id=format_tx_id(number)))
            number += 1
        self.file.append(tx.to_dict() for tx in saved)
        return saved

    def add(self, draft: Transaction) -> Transaction:
        if draft.id != UNASSIGNED_ID:
            raise ValueError("새 거래는 id 없이 만들어야 합니다.")
        return self.add_many([draft])[0]

    def get(self, tx_id: str) -> Transaction | None:
        return next((tx for tx in self.iter_all() if tx.id == tx_id), None)

    def require(self, tx_id: str) -> Transaction:
        tx = self.get(tx_id)
        if tx is None:
            raise NotFoundError(
                f"없는 데이터입니다: id={tx_id}",
                "python -m budget_app list 로 id 를 확인하세요.",
            )
        return tx

    def replace_one(self, updated: Transaction) -> None:
        self.require(updated.id)
        self.file.rewrite(
            (updated if tx.id == updated.id else tx).to_dict() for tx in self.iter_all()
        )

    def delete(self, tx_id: str) -> Transaction:
        removed = self.require(tx_id)
        self.file.rewrite(tx.to_dict() for tx in self.iter_all() if tx.id != tx_id)
        return removed

    def count_where(self, predicate: Callable[[Transaction], bool]) -> int:
        return sum(1 for tx in self.iter_all() if predicate(tx))

    def rename_category(self, old: str, new: str) -> int:
        """old 카테고리를 쓰는 거래를 모두 new 로 바꾼다. 바꾼 개수를 돌려준다."""
        changed = 0

        def updated_records() -> Iterator[dict[str, Any]]:
            nonlocal changed
            for tx in self.iter_all():
                if tx.category == old:
                    tx = replace(tx, category=new)
                    changed += 1
                yield tx.to_dict()

        self.file.rewrite(updated_records())
        return changed


class CategoryStore:
    """카테고리 저장소 (categories.jsonl). 카테고리는 개수가 적어 통째로 읽어도 된다."""

    def __init__(self, path: Path) -> None:
        self.file = JsonlFile(path)

    def list(self) -> list[str]:
        return [str(r["name"]) for r in self.file.iter_records() if "name" in r]

    def exists(self, name: str) -> bool:
        return name in self.list()

    def add(self, name: str) -> None:
        self.file.append([{"name": name}])

    def remove(self, name: str) -> None:
        self.file.rewrite({"name": n} for n in self.list() if n != name)

    def seed_defaults_if_empty(self) -> bool:
        """(안 A) 카테고리가 하나도 없으면 기본 카테고리를 만든다. 만들었으면 True."""
        if self.list():
            return False
        self.file.rewrite({"name": n} for n in DEFAULT_CATEGORIES)
        return True


class BudgetStore:
    """월 예산 저장소 (budgets.jsonl)."""

    def __init__(self, path: Path) -> None:
        self.file = JsonlFile(path)

    def list(self) -> list[Budget]:
        return sorted(
            (Budget.from_dict(r) for r in self.file.iter_records()), key=lambda b: b.month
        )

    def get(self, month: str) -> Budget | None:
        return next((b for b in self.list() if b.month == month), None)

    def set(self, budget: Budget) -> Budget | None:
        """예산을 저장(같은 달이 있으면 덮어씀). 이전 예산을 돌려준다."""
        budgets = self.list()
        previous = next((b for b in budgets if b.month == budget.month), None)
        others = [b for b in budgets if b.month != budget.month]
        self.file.rewrite(b.to_dict() for b in sorted([*others, budget], key=lambda b: b.month))
        return previous
```

</details>

<details>
<summary><b>budget_app/models.py</b> — 모델 계층 — dataclass와 값 검증 (252줄)</summary>

```python
"""모델 계층: 데이터의 '모양'과 '올바른 값의 규칙'을 정의한다.

이 모듈은 파일 입출력도, 화면 출력도 모른다.
오직 "올바른 거래(Transaction)란 무엇인가"만 책임진다.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any, Literal, get_args

from .errors import ValidationError

# ---------------------------------------------------------------------------
# 상수
# ---------------------------------------------------------------------------
TxType = Literal["income", "expense"]
TX_TYPES: tuple[str, ...] = get_args(TxType)

ID_PREFIX = "TX-"
UNASSIGNED_ID = ""  # 아직 저장 전이라 id가 없는 거래 (저장소가 id를 붙여 준다)

DEFAULT_CATEGORIES: tuple[str, ...] = (
    "food", "transport", "rent", "shopping", "allowance", "salary", "etc",
)

_TYPE_ALIASES: dict[str, str] = {
    "income": "income", "i": "income", "in": "income", "수입": "income",
    "expense": "expense", "e": "expense", "ex": "expense", "지출": "expense",
}
_MONTH_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
_AMOUNT_RE = re.compile(r"^-?\d+$")
_CATEGORY_RE = re.compile(r"^[^\s,]{1,30}$")  # 공백·쉼표 없이 1~30자
_ID_RE = re.compile(r"^(?:TX-?)?(\d+)$", re.IGNORECASE)


# ---------------------------------------------------------------------------
# 값 검증(파싱) 함수: 문자열을 받아 '올바른 값'을 돌려주거나 ValidationError를 던진다.
# ---------------------------------------------------------------------------
def parse_date(text: str) -> str:
    """'2024-1-5' 같은 입력도 받아서 '2024-01-05' 형태로 돌려준다."""
    try:
        value = datetime.strptime(text.strip(), "%Y-%m-%d").date()
    except ValueError:
        raise ValidationError(
            f"날짜 형식이 올바르지 않습니다 (YYYY-MM-DD): '{text}'",
            "예: 2024-01-15 (존재하는 날짜여야 합니다)",
        ) from None
    return value.isoformat()


def parse_month(text: str) -> str:
    text = text.strip()
    if not _MONTH_RE.match(text):
        raise ValidationError(
            f"월 형식이 올바르지 않습니다 (YYYY-MM): '{text}'",
            "예: 2024-01",
        )
    return text


def parse_amount(text: str | int) -> int:
    raw = str(text).strip().replace(",", "").removesuffix("원")
    if not _AMOUNT_RE.match(raw):
        raise ValidationError(
            f"금액은 정수로 입력해야 합니다: '{text}'",
            "예: 15000 (소수점·문자 없이 숫자만)",
        )
    value = int(raw)
    if value <= 0:
        raise ValidationError(
            f"금액은 0보다 큰 양수여야 합니다: {value}",
            "지출도 양수로 입력하고, 수입/지출은 타입(income/expense)으로 구분합니다.",
        )
    return value


def parse_type(text: str) -> TxType:
    key = text.strip().lower()
    if key not in _TYPE_ALIASES:
        raise ValidationError(
            f"허용되지 않은 타입입니다: '{text}'",
            "income(수입) 또는 expense(지출) 중 하나를 입력하세요. (i / e 로 줄여도 됩니다)",
        )
    return "income" if _TYPE_ALIASES[key] == "income" else "expense"


def parse_category_name(text: str) -> str:
    name = text.strip().lower()
    if not _CATEGORY_RE.match(name):
        raise ValidationError(
            f"카테고리 이름이 올바르지 않습니다: '{text}'",
            "공백과 쉼표 없이 1~30자로 입력하세요. 예: food, 간식",
        )
    return name


def parse_tags(text: str | list[str] | None) -> list[str]:
    """'meal, lunch' → ['meal', 'lunch']  (빈 값 제거, 중복 제거, 순서 유지)"""
    if text is None:
        return []
    parts = text if isinstance(text, list) else text.split(",")
    tags: list[str] = []
    for part in parts:
        tag = part.strip()
        if tag and tag not in tags:
            tags.append(tag)
    return tags


def format_tx_id(number: int) -> str:
    return f"{ID_PREFIX}{number:06d}"


def tx_id_number(tx_id: str) -> int:
    match = _ID_RE.match(tx_id.strip())
    if not match:
        raise ValidationError(
            f"거래 id 형식이 올바르지 않습니다: '{tx_id}'",
            "예: TX-000012 (숫자만 12 라고 입력해도 됩니다)",
        )
    return int(match.group(1))


def normalize_tx_id(text: str) -> str:
    """'12', 'tx-12', 'TX-000012' 를 모두 'TX-000012' 로 맞춘다."""
    return format_tx_id(tx_id_number(text))


# ---------------------------------------------------------------------------
# 데이터 클래스
# ---------------------------------------------------------------------------
@dataclass
class Transaction:
    """거래 내역 1건."""

    id: str
    type: TxType
    date: str          # YYYY-MM-DD
    amount: int        # 항상 양수
    category: str
    memo: str = ""
    tags: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        # 어떤 경로로 만들어지든(입력/파일/CSV) 규칙에 맞지 않는 거래는 존재할 수 없게 한다.
        self.type = parse_type(self.type)
        self.date = parse_date(self.date)
        self.amount = parse_amount(self.amount)
        self.category = parse_category_name(self.category)
        self.memo = (self.memo or "").strip()
        self.tags = parse_tags(self.tags)

    @property
    def month(self) -> str:
        return self.date[:7]

    def sort_key(self) -> tuple[str, int]:
        """최신순 정렬 기준: 날짜 → 같은 날이면 나중에 등록한 것(id가 큰 것)."""
        number = tx_id_number(self.id) if self.id else 0
        return (self.date, number)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Transaction:
        return cls(
            id=str(data["id"]),
            type=data["type"],
            date=data["date"],
            amount=data["amount"],
            category=data["category"],
            memo=data.get("memo") or "",
            tags=list(data.get("tags") or []),
        )


@dataclass(frozen=True)
class Budget:
    """월 예산 1건."""

    month: str   # YYYY-MM
    amount: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Budget:
        return cls(month=parse_month(str(data["month"])), amount=parse_amount(data["amount"]))


@dataclass(frozen=True)
class SearchCriteria:
    """search / export 에서 쓰는 검색 조건. None 인 항목은 '조건 없음'."""

    date_from: str | None = None
    date_to: str | None = None
    month: str | None = None
    category: str | None = None
    type: TxType | None = None
    keyword: str | None = None
    tag: str | None = None

    def matches(self, tx: Transaction) -> bool:
        if self.date_from and tx.date < self.date_from:
            return False
        if self.date_to and tx.date > self.date_to:
            return False
        if self.month and tx.month != self.month:
            return False
        if self.category and tx.category != self.category:
            return False
        if self.type and tx.type != self.type:
            return False
        if self.keyword and self.keyword.lower() not in tx.memo.lower():
            return False
        if self.tag and self.tag.lower() not in (t.lower() for t in tx.tags):
            return False
        return True


@dataclass
class MonthlySummary:
    """summary 명령의 결과."""

    month: str
    count: int
    income: int
    expense: int
    top_categories: list[tuple[str, int]]
    budget: int | None = None

    @property
    def balance(self) -> int:
        return self.income - self.expense

    @property
    def usage_rate(self) -> float | None:
        """예산 대비 지출 비율(%). 예산이 없으면 None."""
        if not self.budget:
            return None
        return self.expense / self.budget * 100

    @property
    def over_budget(self) -> int:
        """예산 초과 금액 (초과하지 않았으면 0)."""
        if self.budget is None:
            return 0
        return max(0, self.expense - self.budget)
```

</details>

<details>
<summary><b>budget_app/decorators.py</b> — 데코레이터 — 예외 처리, 실행 로그·시간 측정 (95줄)</summary>

```python
"""공통 관심사(cross-cutting concerns)를 담은 데코레이터.

- handle_errors : 예외를 '원인 + 힌트' 두 줄로 바꾸고 종료 코드를 돌려준다.
- log_execution : 명령 실행 기록과 걸린 시간을 data/app.log 에 남긴다.

이 덕분에 각 명령 함수에는 try/except 나 로그 코드가 없고, '해야 할 일'만 남는다.
"""
from __future__ import annotations

import functools
import logging
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import ParamSpec, TypeVar

from .errors import AppError

P = ParamSpec("P")
R = TypeVar("R")

logger = logging.getLogger("budget_app")
logger.addHandler(logging.NullHandler())  # 로그 설정 전에는 아무 데도 안 남김


def setup_logging(log_file: Path) -> None:
    """로그를 파일에만 남긴다 (화면은 깔끔하게)."""
    if any(isinstance(h, logging.FileHandler) for h in logger.handlers):
        return
    log_file.parent.mkdir(parents=True, exist_ok=True)
    handler = logging.FileHandler(log_file, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False


def print_error(message: str, hint: str | None = None) -> None:
    print(f"[오류] {message}", file=sys.stderr)
    if hint:
        print(f"[힌트] {hint}", file=sys.stderr)


def handle_errors(func: Callable[P, int]) -> Callable[P, int]:
    """예외를 잡아 사용자용 메시지로 출력하고, 0이 아닌 종료 코드를 돌려준다."""

    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> int:
        try:
            return func(*args, **kwargs)
        except AppError as e:
            print_error(e.message, e.hint)
            return e.exit_code
        except KeyboardInterrupt:
            print("\n[취소] 입력을 취소했습니다. 저장된 내용은 없습니다.", file=sys.stderr)
            return 130
        except EOFError:
            print_error("입력이 중간에 끝났습니다.", "대화형 명령은 모든 항목을 입력해야 합니다.")
            return 1
        except PermissionError as e:
            print_error(f"파일 권한이 없습니다: {e.filename}", "다른 폴더를 --data-dir 로 지정해 보세요.")
            return 4
        except OSError as e:
            print_error(f"파일 처리 중 문제가 생겼습니다: {e.strerror} ({e.filename})",
                        "경로와 디스크 공간을 확인하세요.")
            return 4
        except Exception as e:  # 예상하지 못한 버그도 스택트레이스 대신 짧게
            logger.exception("예상하지 못한 오류")
            print_error(f"예상하지 못한 문제가 발생했습니다: {type(e).__name__}: {e}",
                        "자세한 내용은 data/app.log 에 기록되어 있습니다.")
            return 1

    return wrapper


def log_execution(func: Callable[P, R]) -> Callable[P, R]:
    """함수 실행 시작/끝/실패와 걸린 시간을 로그 파일에 남긴다."""

    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        name = func.__name__
        start = time.perf_counter()
        logger.info("시작 %s", name)
        try:
            result = func(*args, **kwargs)
        except BaseException as e:
            elapsed = (time.perf_counter() - start) * 1000
            logger.warning("실패 %s (%.1fms) %s: %s", name, elapsed, type(e).__name__, e)
            raise
        elapsed = (time.perf_counter() - start) * 1000
        logger.info("완료 %s (%.1fms) 결과=%r", name, elapsed, result)
        return result

    return wrapper
```

</details>

<details>
<summary><b>budget_app/formatters.py</b> — 출력 포맷 — 표 정렬 (114줄)</summary>

```python
"""출력 포맷 계층: 결과 데이터를 '보기 좋은 문자열'로 바꾼다. (외부 라이브러리 없이)

한글은 화면에서 영문보다 두 칸을 차지하므로 unicodedata 로 실제 폭을 계산해 줄을 맞춘다.
"""
from __future__ import annotations

import unicodedata
from collections.abc import Sequence
from typing import Literal

from .models import Budget, MonthlySummary, Transaction

Align = Literal["left", "right"]


def display_width(text: str) -> int:
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in text)


def truncate(text: str, width: int) -> str:
    if display_width(text) <= width:
        return text
    out = ""
    for ch in text:
        if display_width(out + ch) > width - 1:
            break
        out += ch
    return out + "…"


def pad(text: str, width: int, align: Align = "left") -> str:
    space = " " * max(0, width - display_width(text))
    return space + text if align == "right" else text + space


def won(amount: int) -> str:
    return f"{amount:,}원"


def render_table(headers: Sequence[str], rows: Sequence[Sequence[str]],
                 aligns: Sequence[Align]) -> str:
    widths = [max([display_width(h)] + [display_width(r[i]) for r in rows])
              for i, h in enumerate(headers)]

    def line(cells: Sequence[str]) -> str:
        return " | ".join(pad(c, w, a) for c, w, a in zip(cells, widths, aligns)).rstrip()

    sep = "-+-".join("-" * w for w in widths)
    return "\n".join([line(headers), sep, *(line(r) for r in rows)])


def transactions_table(transactions: Sequence[Transaction]) -> str:
    headers = ("ID", "날짜", "타입", "카테고리", "금액", "메모", "태그")
    aligns: tuple[Align, ...] = ("left", "left", "left", "left", "right", "left", "left")
    rows = [
        (tx.id, tx.date, tx.type, tx.category, f"{tx.amount:,}",
         truncate(tx.memo, 24), truncate(",".join(tx.tags), 20))
        for tx in transactions
    ]
    return render_table(headers, rows, aligns)


def transaction_line(tx: Transaction) -> str:
    tags = f" #{' #'.join(tx.tags)}" if tx.tags else ""
    memo = f" | {tx.memo}" if tx.memo else ""
    return f"{tx.id} | {tx.date} | {tx.type} | {tx.category} | {tx.amount:,}원{memo}{tags}"


def summary_text(s: MonthlySummary) -> str:
    lines = [f"[{s.month} 월별 요약]"]
    if s.count == 0:
        lines.append("데이터 없음 — 이 달에 등록된 거래가 없습니다.")
    else:
        label_w = 8
        lines += [
            f"{pad('총 수입', label_w)}: {won(s.income):>15}",
            f"{pad('총 지출', label_w)}: {won(s.expense):>15}",
            f"{pad('잔액', label_w)}: {won(s.balance):>15}",
            f"(거래 {s.count}건)",
        ]

    if s.budget is not None and s.usage_rate is not None:
        lines.append("")
        lines.append(f"예산: {won(s.budget)} (사용률 {s.usage_rate:.1f}%) {usage_bar(s.usage_rate)}")
        if s.over_budget > 0:
            lines.append(f"⚠ [경고] 예산을 {won(s.over_budget)} 초과했습니다!")
        elif s.usage_rate >= 80:
            lines.append(f"[주의] 예산의 {s.usage_rate:.0f}%를 사용했습니다. "
                         f"남은 예산 {won(s.budget - s.expense)}")
        else:
            lines.append(f"남은 예산: {won(s.budget - s.expense)}")
    elif s.count:
        lines.append("")
        lines.append(f"예산: 설정 안 됨 (budget set --month {s.month} --amount 금액)")

    if s.top_categories:
        lines.append("")
        lines.append(f"지출 TOP {len(s.top_categories)}")
        name_w = max(display_width(c) for c, _ in s.top_categories)
        for rank, (category, amount) in enumerate(s.top_categories, start=1):
            share = amount / s.expense * 100 if s.expense else 0
            lines.append(f"{rank:>2}) {pad(category, name_w)}  {won(amount):>12}  ({share:.1f}%)")
    return "\n".join(lines)


def usage_bar(rate: float, width: int = 20) -> str:
    filled = min(width, round(rate / 100 * width))
    return "[" + "#" * filled + "." * (width - filled) + "]"


def budgets_text(budgets: Sequence[Budget]) -> str:
    if not budgets:
        return "설정된 예산이 없습니다."
    return "\n".join(f"- {b.month}: {won(b.amount)}" for b in budgets)
```

</details>

<details>
<summary><b>budget_app/errors.py</b> — 사용자용 예외 (34줄)</summary>

```python
"""프로그램 전용 예외.

모든 '예상 가능한 오류'는 AppError로 표현한다.
AppError에는 사용자에게 보여 줄 '원인(message)'과 '해결 힌트(hint)'가 들어 있어서,
CLI는 스택트레이스 대신 이 두 줄만 출력하면 된다 (decorators.handle_errors 참고).
"""
from __future__ import annotations


class AppError(Exception):
    """사용자에게 보여 줄 수 있는 오류의 기본 클래스."""

    exit_code: int = 1

    def __init__(self, message: str, hint: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.hint = hint


class ValidationError(AppError):
    """입력값이 규칙에 맞지 않을 때 (날짜 형식, 음수 금액 등)."""


class NotFoundError(AppError):
    """없는 id, 없는 카테고리 등을 찾을 때."""

    exit_code = 3


class StorageError(AppError):
    """저장 파일을 읽거나 쓰는 중 문제가 생겼을 때 (파일 손상 등)."""

    exit_code = 4
```

</details>

<details>
<summary><b>budget_app/__init__.py</b> — 패키지 정보 (3줄)</summary>

```python
"""나만의 용돈 기입장 — 파일 기반 콘솔 가계부 (표준 라이브러리만 사용)."""

__version__ = "1.0.0"
```

</details>

<details>
<summary><b>tests/test_budget_app.py</b> — 테스트 (178줄)</summary>

```python
"""표준 라이브러리 unittest 로 작성한 테스트.

실행: python -m unittest discover -s tests -v
"""
from __future__ import annotations

import contextlib
import io
import json
import tempfile
import tracemalloc
import unittest
from pathlib import Path
from unittest import mock

from budget_app.cli import main, normalize_argv
from budget_app.errors import NotFoundError, ValidationError
from budget_app.models import SearchCriteria, parse_amount, parse_date, parse_type
from budget_app.services import BudgetService, TransactionChanges


class ModelValidationTest(unittest.TestCase):
    def test_date(self) -> None:
        self.assertEqual(parse_date("2024-1-5"), "2024-01-05")
        for bad in ("2024-13-40", "2024/01/01", "", "2023-02-29"):
            with self.assertRaises(ValidationError):
                parse_date(bad)

    def test_amount(self) -> None:
        self.assertEqual(parse_amount("15,000"), 15000)
        for bad in ("0", "-1", "1.5", "abc", ""):
            with self.assertRaises(ValidationError):
                parse_amount(bad)

    def test_type(self) -> None:
        self.assertEqual(parse_type("E"), "expense")
        self.assertEqual(parse_type("수입"), "income")
        with self.assertRaises(ValidationError):
            parse_type("transfer")


class ServiceTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.service = BudgetService(self.dir)
        self.service.initialize()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def add(self, date: str, type_: str, category: str, amount: int, memo: str = "") -> str:
        return self.service.add_transaction(date=date, type=type_, category=category,
                                            amount=amount, memo=memo).id

    def test_three_files_and_defaults(self) -> None:
        for name in ("transactions.jsonl", "categories.jsonl", "budgets.jsonl"):
            self.assertTrue((self.dir / name).exists())
        self.assertIn("food", self.service.list_categories())

    def test_add_list_latest_first(self) -> None:
        a = self.add("2024-01-10", "expense", "food", 1000)
        b = self.add("2024-01-20", "expense", "food", 2000)
        c = self.add("2024-01-15", "income", "salary", 3000)
        self.assertEqual([t.id for t in self.service.recent(10)], [b, c, a])
        self.assertEqual(a, "TX-000001")

    def test_unknown_category_rejected(self) -> None:
        with self.assertRaises(NotFoundError):
            self.add("2024-01-10", "expense", "nope", 1000)

    def test_update_delete_missing_id(self) -> None:
        tx_id = self.add("2024-01-10", "expense", "food", 1000)
        _, after = self.service.update_transaction(tx_id, TransactionChanges(amount="5000"))
        self.assertEqual(after.amount, 5000)
        self.assertEqual(self.service.get_transaction(tx_id).amount, 5000)
        self.service.delete_transaction(tx_id)
        with self.assertRaises(NotFoundError):
            self.service.delete_transaction(tx_id)

    def test_search(self) -> None:
        self.add("2024-01-10", "expense", "food", 1000, "점심 김밥")
        self.add("2024-02-10", "expense", "food", 1000, "저녁")
        found = self.service.search(SearchCriteria(date_from="2024-01-01", date_to="2024-01-31",
                                                    keyword="김밥"))
        self.assertEqual(len(found), 1)

    def test_summary_and_budget(self) -> None:
        self.add("2024-01-01", "income", "salary", 100000)
        self.add("2024-01-02", "expense", "rent", 60000)
        self.add("2024-01-03", "expense", "food", 10000)
        self.service.set_budget("2024-01", 50000)
        s = self.service.monthly_summary("2024-01", top=1)
        self.assertEqual((s.income, s.expense, s.balance), (100000, 70000, 30000))
        self.assertEqual(s.top_categories, [("rent", 60000)])
        self.assertAlmostEqual(s.usage_rate or 0, 140.0)
        self.assertEqual(s.over_budget, 20000)
        self.assertEqual(self.service.monthly_summary("2024-02").count, 0)

    def test_category_in_use(self) -> None:
        self.add("2024-01-03", "expense", "food", 10000)
        with self.assertRaises(ValidationError):
            self.service.remove_category("food")
        moved = self.service.remove_category("food", replace_with="etc")
        self.assertEqual(moved, 1)
        self.assertNotIn("food", self.service.list_categories())

    def test_csv_roundtrip(self) -> None:
        self.add("2024-01-03", "expense", "food", 10000, "김밥, 라면")
        out = self.dir / "out.csv"
        self.assertEqual(self.service.export_csv(out, SearchCriteria(month="2024-01")), 1)
        result = self.service.import_csv(out)
        self.assertEqual((result.imported, len(result.skipped)), (1, 0))
        memos = [t.memo for t in self.service.recent(10)]
        self.assertEqual(memos, ["김밥, 라면", "김밥, 라면"])

    def test_export_requires_period(self) -> None:
        with self.assertRaises(ValidationError):
            self.service.export_csv(self.dir / "x.csv", SearchCriteria())

    def test_streaming_uses_little_memory(self) -> None:
        # 거래 5만 건을 파일에 직접 쓰고, list 상위 5건만 뽑을 때 메모리가 적게 드는지 확인
        path = self.dir / "transactions.jsonl"
        with path.open("w", encoding="utf-8") as f:
            for i in range(1, 50_001):
                f.write(json.dumps({"id": f"TX-{i:06d}", "type": "expense",
                                    "date": f"2024-{(i % 12) + 1:02d}-01", "amount": i,
                                    "category": "food", "memo": "x" * 50, "tags": []}) + "\n")
        tracemalloc.start()
        top = self.service.recent(5)
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        self.assertEqual(len(top), 5)
        self.assertLess(peak, 2 * 1024 * 1024)  # 파일 크기(~7MB)보다 훨씬 작다


class CliTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.data = ["--data-dir", self.tmp.name]

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def run_cli(self, *argv: str, stdin: str = "") -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
                mock.patch("sys.stdin", io.StringIO(stdin)):
            code = main([*argv, *self.data])
        return code, out.getvalue(), err.getvalue()

    def test_single_dash_options(self) -> None:
        self.assertEqual(normalize_argv(["list", "-limit", "3", "-q", "x"]),
                         ["list", "--limit", "3", "-q", "x"])

    def test_add_interactive_with_retry(self) -> None:
        code, out, err = self.run_cli("add", stdin="2024-13-40\n2024-01-15\nexpense\nfood\n0\n15000\n점심\nmeal\n")
        self.assertEqual(code, 0)
        self.assertIn("[저장 완료] id=TX-000001", out)
        self.assertIn("[오류]", err)
        self.assertNotIn("Traceback", err)

    def test_missing_id_exit_code(self) -> None:
        code, _, err = self.run_cli("delete", "--id", "TX-000777")
        self.assertNotEqual(code, 0)
        self.assertIn("없는 데이터", err)

    def test_corrupted_file_message(self) -> None:
        self.run_cli("category", "list")
        Path(self.tmp.name, "transactions.jsonl").write_text("{broken\n", encoding="utf-8")
        code, _, err = self.run_cli("list")
        self.assertEqual(code, 4)
        self.assertIn("손상", err)
        self.assertNotIn("Traceback", err)


if __name__ == "__main__":
    unittest.main()
```

</details>

<details>
<summary><b>sample_import.csv</b> — import 연습용 CSV (8줄)</summary>

```csv
date,type,category,amount,memo,tags
2024-01-01,income,salary,3000000,1월 월급,
2024-01-02,expense,rent,150000,월세,"house,monthly"
2024-01-10,expense,food,30000,장보기,grocery
2024-01-12,expense,transport,20000,교통카드 충전,
2024-01-20,expense,shopping,25000,겨울 장갑,
2024-01-25,expense,hobby,40000,등록 안 된 카테고리 예시,
2024-13-01,expense,food,5000,잘못된 날짜 예시,
```

</details>

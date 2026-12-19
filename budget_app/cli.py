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

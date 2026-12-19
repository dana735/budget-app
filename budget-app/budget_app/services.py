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

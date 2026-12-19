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

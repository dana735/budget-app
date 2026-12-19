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

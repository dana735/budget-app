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

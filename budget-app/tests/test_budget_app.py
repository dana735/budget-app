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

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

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

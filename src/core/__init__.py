"""
採点システムのコアロジックモジュール

このモジュールはC言語プログラムのコンパイル、実行、採点の
コア機能を提供します。
"""

from .compiler import all_compile
from .runner import get_all_run_data
from .scorer import (
    is_check_correct,
    get_all_scoring_data,
    save_scoring_results,
    save_all_scoring_results,
    resolve_file_reference
)

__all__ = [
    'all_compile',
    'get_all_run_data',
    'is_check_correct',
    'get_all_scoring_data',
    'save_scoring_results',
    'save_all_scoring_results',
    'resolve_file_reference'
]

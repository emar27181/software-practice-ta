"""
入出力処理モジュール

このモジュールはファイル操作とデータ読み込み機能を提供します。
"""

from .file_ops import get_base_dir, replace_whitespace_in_filenames
from .data_loader import (
    get_stdin_cases,
    resolve_stdout_reference,
    get_json_data,
    load_student_roster,
    get_ex_nums_from_answer_json
)

__all__ = [
    'get_base_dir',
    'replace_whitespace_in_filenames',
    'get_stdin_cases',
    'resolve_stdout_reference',
    'get_json_data',
    'load_student_roster',
    'get_ex_nums_from_answer_json'
]

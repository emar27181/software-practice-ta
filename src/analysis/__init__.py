"""
分析モジュール

このパッケージはレポート分析とPDF処理の機能を提供します。
"""

from .pdf_analyzer import (
    get_pdf_pages_count,
    all_get_pdf_pages_count,
    save_pdf_pages_count,
    print_pdf_pages_under_num
)

from .report_analyzer import (
    count_keyword_in_report_files,
    count_keyword_flexible,
    extract_consideration_by_task,
    analyze_report_quantitative,
    print_consideration_count,
    print_consideration_by_task
)

__all__ = [
    # PDF分析
    'get_pdf_pages_count',
    'all_get_pdf_pages_count',
    'save_pdf_pages_count',
    'print_pdf_pages_under_num',

    # レポート分析
    'count_keyword_in_report_files',
    'count_keyword_flexible',
    'extract_consideration_by_task',
    'analyze_report_quantitative',
    'print_consideration_count',
    'print_consideration_by_task'
]

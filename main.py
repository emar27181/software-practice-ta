"""
================================================================================
採点システム メイン実行スクリプト
================================================================================

すべての設定値は src/utils/config.py で管理されています。
実行前に config.py を編集してください。

使用方法:
1. src/utils/config_template.py を src/utils/config.py にコピー
2. config.py を編集して設定を変更
3. このスクリプトを実行: python main.py

================================================================================
"""

from src.utils.utils import (
    save_scoring, save_pdf_pages_count, print_pdf_pages_under_num,
    count_keyword_in_report_files, analyze_report_quantitative,
    print_consideration_by_task, print_consideration_count,
    export_report_data_to_excel, get_ex_nums_from_answer_json
)
from src.utils.scoring import save_all_scoring_results
from src.utils.config import (
    CHAP_NUM, EX_NUMS, CASE_NUMS,
    IS_COMPILE, IS_RUN, IS_SCORING, IS_SAVE_SCORING, IS_PRINT, TIMEOUT,
    IS_SAVE_ALL_SCORING,
    IS_ANALYZE_REPORT, IS_SAVE_PDF_PAGES_COUNT, IS_PRINT_PDF_PAGES_UNDER,
    PDF_PAGES_THRESHOLD, IS_COUNT_KEYWORD, KEYWORD_TO_COUNT, KEYWORD_MIN_COUNT,
    DIR_PATH
)
import os
from pathlib import Path


def main():
    """
    メイン処理

    config.pyの設定に基づいて以下の処理を実行します:
    - コンパイル
    - プログラム実行
    - 採点
    - 採点結果保存
    - レポート分析
    """
    # スクリプトファイルからプロジェクトルートを自動取得
    # main.py はプロジェクト直下にあるため、1階層上がプロジェクトルート
    project_root = Path(__file__).resolve().parent
    os.chdir(project_root)

    print("\n" + "="*80)
    print("📚 採点システム実行")
    print("="*80)
    print(f"ディレクトリ: {DIR_PATH}")
    print(f"章番号: {CHAP_NUM}")
    print("="*80 + "\n")

    # すべての設定値はutils/config.pyで管理されています

    # answer_chap{XX}.jsonから演習番号を自動取得
    ex_nums_from_json = get_ex_nums_from_answer_json(CHAP_NUM, DIR_PATH)

    # answer_chap{XX}.jsonから取得できた場合はそれを使用、できなかった場合はconfig.pyのEX_NUMSを使用
    ex_nums_to_use = ex_nums_from_json if ex_nums_from_json else EX_NUMS

    if not ex_nums_to_use:
        print("⚠️  演習番号が取得できませんでした。config.pyのEX_NUMSを確認してください。")
        return

    print(f"📝 使用する演習番号: {ex_nums_to_use}\n")

    # ========================================
    # 採点実行
    # ========================================
    save_scoring(
        chap_num=CHAP_NUM,
        ex_nums=ex_nums_to_use,
        is_compile=IS_COMPILE,
        is_run=IS_RUN,
        is_scoring=IS_SCORING,
        is_save_scoring=IS_SAVE_SCORING,
        case_nums=CASE_NUMS,
        is_print=IS_PRINT,
        timeout=TIMEOUT
    )

    # ========================================
    # 一括採点結果保存
    # ========================================
    if IS_SAVE_ALL_SCORING:
        print("\n" + "="*80)
        print("📊 一括採点結果保存")
        print("="*80)
        save_all_scoring_results(DIR_PATH, CHAP_NUM, ex_nums_to_use)

    # ========================================
    # レポート関連処理
    # ========================================

    # PDFページ数カウント
    if IS_SAVE_PDF_PAGES_COUNT:
        print("\n" + "="*80)
        print("📄 PDFページ数カウント")
        print("="*80)
        save_pdf_pages_count(CHAP_NUM, dir_path=DIR_PATH)

    # 指定ページ数以下のPDF表示
    if IS_PRINT_PDF_PAGES_UNDER:
        print("\n" + "="*80)
        print(f"📄 {PDF_PAGES_THRESHOLD}ページ以下のPDF表示")
        print("="*80)
        print_pdf_pages_under_num(CHAP_NUM, PDF_PAGES_THRESHOLD, dir_path=DIR_PATH)

    # キーワードカウント
    if IS_COUNT_KEYWORD:
        print("\n" + "="*80)
        print(f"🔍 キーワード '{KEYWORD_TO_COUNT}' のカウント")
        print("="*80)
        count_keyword_in_report_files(CHAP_NUM, KEYWORD_TO_COUNT, KEYWORD_MIN_COUNT, dir_path=DIR_PATH)

    # レポート定量分析
    if IS_ANALYZE_REPORT:
        print("\n" + "="*80)
        print("📊 レポート定量分析")
        print("="*80)
        analyze_report_quantitative(CHAP_NUM, dir_path=DIR_PATH)

    print("\n" + "="*80)
    print("✅ 処理完了")
    print("="*80 + "\n")


if __name__ == '__main__':
    main()

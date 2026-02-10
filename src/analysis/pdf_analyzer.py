"""
PDF分析モジュール

このモジュールはPDFファイルのページ数取得などPDF関連の分析機能を提供します。
"""

import os
from ..io.data_loader import get_base_dir, get_json_data
from ..export.json_exporter import save_json


def get_pdf_pages_count(pdf_path):
    """
    PDFファイルのページ数を取得する関数

    引数:
        pdf_path (str): PDFファイルのパス

    戻り値:
        int: ページ数（整数）

    例:
        >>> pages = get_pdf_pages_count("report.pdf")
        >>> print(f"ページ数: {pages}")
        ページ数: 5
    """
    try:
        from PyPDF2 import PdfReader
        reader = PdfReader(pdf_path)
        return len(reader.pages)
    except Exception as e:
        print(f"PDF読み込みエラー: {e}")
        return 0


def all_get_pdf_pages_count(pdf_dir):
    """
    指定ディレクトリ内のすべてのPDFファイルのページ数を取得する関数

    引数:
        pdf_dir (str): PDFファイルが格納されているディレクトリパス

    戻り値:
        list: 各PDFファイルの情報を含む辞書のリスト
              [{'file_name': str, 'pages_count': int, 'file_path': str}, ...]

    例:
        >>> data = all_get_pdf_pages_count("chap05/program/report")
        >>> for item in data:
        ...     print(f"{item['file_name']}: {item['pages_count']}ページ")
    """
    json_data = []
    for file_name in os.listdir(pdf_dir):
        if file_name.endswith('.pdf'):
            pdf_path = os.path.join(pdf_dir, file_name)
            pages_count = get_pdf_pages_count(pdf_path)

            personal_json_data = {
                "file_name": file_name,
                "pages_count": pages_count,
                "file_path": pdf_path
            }
            json_data.append(personal_json_data)

    return json_data


def save_pdf_pages_count(chap_num, dir_path=None):
    """
    指定章のPDFレポートのページ数を集計してJSONファイルに保存する関数

    引数:
        chap_num (str): 章番号（例: "05"）
        dir_path (str, optional): ベースディレクトリパス（省略時はconfig.pyから自動取得）

    例:
        >>> save_pdf_pages_count("05")
        src/scoring_2000X/chap05/data/output/result_chap05_report.json が保存されました．
    """
    if dir_path is None:
        dir_path = get_base_dir()

    input_dir_path = f'{dir_path}/chap{chap_num}/program/report'
    output_file_path = f'{dir_path}/chap{chap_num}/data/output/result_chap{chap_num}_report.json'

    data = all_get_pdf_pages_count(input_dir_path)
    save_json(output_file_path, data)


def print_pdf_pages_under_num(chap_num, print_threshold, dir_path=None):
    """
    指定されたディレクトリ内のPDFファイルのページ数が指定された数以下のファイル名を出力する関数

    引数:
        chap_num (str): 章番号（例: "05"）
        print_threshold (int): ページ数の上限
        dir_path (str, optional): ベースディレクトリパス（省略時はconfig.pyから自動取得）

    例:
        >>> print_pdf_pages_under_num("05", 3)
        src/scoring_2000X/chap05/program/report/student01.pdf: 2 ページ
        src/scoring_2000X/chap05/program/report/student02.pdf: 3 ページ
    """
    if dir_path is None:
        dir_path = get_base_dir()

    input_file_path = f'{dir_path}/chap{chap_num}/data/output/result_chap{chap_num}_report.json'

    json_data = get_json_data(input_file_path)
    for personal_json_data in json_data:
        if (personal_json_data['pages_count'] <= print_threshold):
            print(f"{personal_json_data['file_path']}: {personal_json_data['pages_count']} ページ")

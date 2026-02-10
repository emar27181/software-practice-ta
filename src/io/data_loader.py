"""
データ読み込みモジュール

このモジュールはJSON、テキストファイル、Excelファイルからの
データ読み込み機能を提供します。
"""

import os
import json


def get_base_dir():
    """
    設定ファイルから基準ディレクトリを取得する関数（循環インポート回避用）
    """
    from .file_ops import get_base_dir as _get_base_dir
    return _get_base_dir()


def get_json_data(file_path):
    """
    引数で受け取るパスのjsonファイルを読み込み，データを返す関数

    引数:
        file_path: jsonファイルのパス

    戻り値:
        data: jsonファイルのデータ（リストまたは辞書）
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        return data
    except FileNotFoundError:
        print(f"エラー: ファイルが見つかりません: {file_path}")
        return []
    except json.JSONDecodeError as e:
        print(f"エラー: JSONのパースに失敗しました: {file_path}")
        print(f"詳細: {e}")
        return []
    except Exception as e:
        print(f"予期しないエラーが発生しました: {e}")
        return []


def get_stdin_cases(chap_num, ex_num, dir_path=None):
    """
    引数で受け取る回の入力例を返す関数

    引数:
        chap_num: 回数（例: 05）
        ex_num: 問題番号（例: 03）
        dir_path: ベースディレクトリパス（省略時はconfig.pyから自動取得）
    戻り値:
        stdin_cases: 入力例のリスト
    """
    from ..config import DEBUG

    if dir_path is None:
        dir_path = get_base_dir()

    if DEBUG:
        print(f"=== chap_num = {chap_num}, ex_num = {ex_num} ===")
    input_file_path = f'{dir_path}/chap{chap_num}/data/input/answer_chap{chap_num}.json'
    data = get_json_data(input_file_path)

    stdin_cases = []

    for ex_data in data:
        # 型を統一して比較（数値と文字列の両方、先頭ゼロも対応）
        ex_data_value = ex_data['ex']
        ex_num_value = ex_num

        # 両方が数値に変換可能な場合は数値比較、それ以外は文字列比較
        try:
            ex_data_int = int(ex_data_value)
            ex_num_int = int(ex_num_value)
            is_match = (ex_data_int == ex_num_int)
            if DEBUG:
                print(f"Comparing (int): ex_data={ex_data_int} vs ex_num={ex_num_int} -> {is_match}")
        except ValueError:
            # 数値変換できない場合は文字列として比較
            is_match = (str(ex_data_value) == str(ex_num_value))
            if DEBUG:
                print(f"Comparing (str): ex_data='{ex_data_value}' vs ex_num='{ex_num_value}' -> {is_match}")

        if is_match:
            for stdin_case in ex_data['stdin_stdout_answers']:
                stdin_value = stdin_case['stdin']
                # ファイル参照の場合（@file:で始まる場合）
                if isinstance(stdin_value, str) and stdin_value.startswith('@file:'):
                    file_path = stdin_value[6:]  # @file:を削除
                    if not os.path.isabs(file_path):
                        # 相対パスの場合はchapter/data/inputディレクトリを基準とする
                        file_path = f'{dir_path}/chap{chap_num}/data/input/{file_path}'
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            stdin_cases.append(f.read())
                    except FileNotFoundError:
                        print(f"Warning: stdin file not found: {file_path}")
                        stdin_cases.append("")
                else:
                    stdin_cases.append(stdin_value)

    return stdin_cases


def resolve_stdout_reference(stdout_value, chap_num, dir_path=None):
    """
    stdout値がファイル参照の場合、ファイル内容を読み込む関数

    引数:
        stdout_value: stdout値（文字列またはファイル参照）
        chap_num: 回数（例: 05）
        dir_path: ベースディレクトリパス（省略時はconfig.pyから自動取得）
    戻り値:
        stdout_content: stdout内容（文字列）
    """
    if dir_path is None:
        dir_path = get_base_dir()

    if isinstance(stdout_value, str) and stdout_value.startswith('@file:'):
        file_path = stdout_value[6:]  # @file:を削除
        if not os.path.isabs(file_path):
            # 相対パスの場合はchapter/data/inputディレクトリを基準とする
            file_path = f'{dir_path}/chap{chap_num}/data/input/{file_path}'
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            print(f"Warning: stdout file not found: {file_path}")
            return ""
    return stdout_value


def load_student_roster(template_path=None, chap_num=None, dir_path=None):
    """
    出席表テンプレートから学生名簿を読み込む関数

    引数:
        template_path: テンプレートファイルのパス（省略時は自動生成）
        chap_num: 章番号（template_path省略時に使用）
        dir_path: ベースディレクトリパス（省略時はconfig.pyから自動取得）

    戻り値:
        dict: 出席番号をキーとした学生情報の辞書
    """
    if template_path is None:
        if dir_path is None:
            dir_path = get_base_dir()
        if chap_num is None:
            chap_num = "05"  # デフォルト値
        template_path = f'{dir_path}/chap{chap_num}/data/input/ソフトウェア実習_出席表_テンプレート_2025_秋.xlsx'
    import openpyxl

    if not os.path.exists(template_path):
        print(f"警告: テンプレートファイルが見つかりません: {template_path}")
        return {}

    wb = openpyxl.load_workbook(template_path)
    ws = wb.active

    roster = {}
    for i in range(3, ws.max_row + 1):  # 行3から開始（ヘッダーの次から）
        grade = ws.cell(row=i, column=1).value
        class_num = ws.cell(row=i, column=2).value
        attendance_num = ws.cell(row=i, column=3).value
        name = ws.cell(row=i, column=4).value
        kana_name = ws.cell(row=i, column=5).value

        if attendance_num is None:
            break

        # 出席番号を3桁のゼロパディング文字列に統一
        attendance_key = str(attendance_num).zfill(3)
        roster[attendance_key] = {
            'grade': str(grade) if grade else '',
            'class_num': str(class_num) if class_num else '',
            'attendance_num': attendance_key,
            'name': name if name else '',
            'kana_name': kana_name if kana_name else ''
        }

    print(f"✅ テンプレートから{len(roster)}名の学生名簿を読み込みました")
    return roster


def get_ex_nums_from_answer_json(chap_num, dir_path=None):
    """
    answer_chap{XX}.jsonからex番号リストを自動取得する関数

    引数:
        chap_num: 章番号（例: "05"）
        dir_path: ディレクトリパス（省略時はconfig.pyから自動取得）
    戻り値:
        ex_nums: ex番号のリスト（例: ["02", "03", "05", "06-linear", "06-binary"]）
    """
    if dir_path is None:
        dir_path = get_base_dir()

    input_file_path = f'{dir_path}/chap{chap_num}/data/input/answer_chap{chap_num}.json'

    try:
        with open(input_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # exキーのリストを取得（"-1"などの特殊なexを除外）
        ex_nums = []
        for ex_data in data:
            ex = str(ex_data.get('ex', ''))
            # "-1"などの負の数値や空文字列を除外
            if ex and not ex.startswith('-'):
                ex_nums.append(ex)

        print(f"✅ answer_chap{chap_num}.jsonから演習番号を取得: {ex_nums}")
        return ex_nums

    except FileNotFoundError:
        print(f"⚠️  {input_file_path} が見つかりません")
        return []
    except Exception as e:
        print(f"❌ answer_chap{chap_num}.jsonの読み込みに失敗: {e}")
        return []

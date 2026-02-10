"""
Excel出力モジュール

このモジュールはレポート分析データ、採点結果などをExcel形式で出力する機能を提供します。
excel_scoring.py、sheet_generator.py、utils.pyのExcel出力機能を統合しています。
"""

import os
import json
import csv
from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime

from ..io.data_loader import get_base_dir, get_json_data


def load_student_roster(template_path=None, chap_num=None, dir_path=None):
    """
    出席表テンプレートから学生名簿を読み込む関数

    引数:
        template_path (str, optional): テンプレートファイルのパス（省略時は自動生成）
        chap_num (str, optional): 章番号（template_path省略時に使用）
        dir_path (str, optional): ベースディレクトリパス（省略時はconfig.pyから自動取得）

    戻り値:
        dict: 出席番号をキーとした学生情報の辞書
              {'001': {'grade': '2', 'class_num': '15', 'attendance_num': '001',
                       'name': '山田太郎', 'kana_name': 'ヤマダタロウ'}, ...}

    例:
        >>> roster = load_student_roster(chap_num="05")
        ✅ テンプレートから70名の学生名簿を読み込みました
    """
    if template_path is None:
        if dir_path is None:
            dir_path = get_base_dir()
        if chap_num is None:
            chap_num = "05"  # デフォルト値
        template_path = f'{dir_path}/chap{chap_num}/data/input/ソフトウェア実習_出席表_テンプレート_2025_秋.xlsx'

    try:
        import openpyxl
    except ImportError:
        print("エラー: openpyxlモジュールがインストールされていません。")
        print("pip install openpyxl でインストールしてください。")
        return {}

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


def export_report_data_to_excel(chap_num, output_file=None, use_template=True,
                                  template_path=None, dir_path=None):
    """
    レポート分析データをExcelファイルに出力する関数（出席番号順）

    引数:
        chap_num (str): 章番号（例: "05"）
        output_file (str, optional): 出力ファイル名（Noneの場合は自動生成）
        use_template (bool): テンプレート名簿を使用するか（デフォルト: True）
        template_path (str, optional): テンプレートファイルのパス（Noneの場合は自動生成）
        dir_path (str, optional): ベースディレクトリパス（省略時はconfig.pyから自動取得）

    戻り値:
        str: 出力されたExcelファイルのパス（失敗時はNone）

    例:
        >>> path = export_report_data_to_excel("05", use_template=True)
        📊 名簿: 70名 (提出: 65名, 未提出: 5名)
        ✅ Excelファイルを出力しました: .../report_data_chap05.xlsx
    """
    if dir_path is None:
        dir_path = get_base_dir()

    try:
        import openpyxl
        from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
        from openpyxl.worksheet.table import Table, TableStyleInfo
    except ImportError:
        print("エラー: openpyxlモジュールがインストールされていません。")
        print("pip install openpyxl でインストールしてください。")
        return None

    # report_analysis_chap{XX}.jsonファイルのパスを生成
    input_file_path = f'{dir_path}/chap{chap_num}/data/output/report_analysis_chap{chap_num}.json'

    # JSONファイルが存在しない場合はエラーメッセージを表示
    if not os.path.exists(input_file_path):
        print(f"エラー: レポート分析ファイルが存在しません: {input_file_path}")
        print(f"先に IS_ANALYZE_REPORT = True を設定して analyze_report_quantitative() を実行してください。")
        return None

    # JSONファイルを読み込む
    try:
        with open(input_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"エラー: JSONファイルの読み込みに失敗しました: {e}")
        return None

    # 出力ディレクトリを作成
    output_dir = f'{dir_path}/chap{chap_num}/data/output'
    os.makedirs(output_dir, exist_ok=True)

    # 出力ファイル名を決定
    if output_file is None:
        output_file = f"{output_dir}/report_data_chap{chap_num}.xlsx"

    # ファイル名から情報を抽出してソート用のデータを作成
    students_data = []

    for report in data.get('reports', []):
        file_name = report.get('file_name', '不明')

        # ファイル名から情報を抽出
        # 例: 理工_2_15_002_157R247082_アズマ_ダイナ_1_...
        parts = file_name.split('_')

        if len(parts) >= 6:
            try:
                grade = parts[1]  # 2
                class_num = parts[2]  # 15
                attendance_num = parts[3]  # 002
                student_id = parts[4]  # 157R247082
                family_name = parts[5]  # アズマ
                given_name = parts[6] if len(parts) > 6 else ""  # ダイナ

                # 出席番号を整数に変換してソート用に使用
                attendance_int = int(attendance_num)
            except (ValueError, IndexError):
                # パースに失敗した場合はデフォルト値を使用
                grade = "不明"
                class_num = "不明"
                attendance_num = "999"
                attendance_int = 999
                student_id = "不明"
                family_name = "不明"
                given_name = ""
        else:
            # ファイル名のフォーマットが異なる場合
            grade = "不明"
            class_num = "不明"
            attendance_num = "999"
            attendance_int = 999
            student_id = "不明"
            family_name = file_name
            given_name = ""

        # 各種データを取得
        page_count = report.get('page_count', 0)
        keyword_counts = report.get('keyword_counts', {})

        # 各キーワードの出現回数を取得
        consideration_count = keyword_counts.get('考察', 0)
        kou_count = keyword_counts.get('考', 0)
        input_count = keyword_counts.get('入', 0)
        output_count = keyword_counts.get('出', 0)
        test_char_count = keyword_counts.get('試', 0)
        test_count = keyword_counts.get('テスト', 0)
        result_count = keyword_counts.get('結果', 0)
        explanation_count = keyword_counts.get('説明', 0)
        task_count = keyword_counts.get('課題', 0)

        students_data.append({
            'attendance_int': attendance_int,
            'attendance_num': attendance_num,
            'grade': grade,
            'class_num': class_num,
            'student_id': student_id,
            'family_name': family_name,
            'given_name': given_name,
            'page_count': page_count,
            'consideration_count': consideration_count,
            'kou_count': kou_count,
            'input_count': input_count,
            'output_count': output_count,
            'test_char_count': test_char_count,
            'test_count': test_count,
            'result_count': result_count,
            'explanation_count': explanation_count,
            'task_count': task_count,
            'file_name': file_name
        })

    # テンプレート名簿を使用する場合
    if use_template:
        # テンプレートから学生名簿を読み込み（テンプレートパスが指定されていない場合は自動生成）
        roster = load_student_roster(template_path=template_path, chap_num=chap_num, dir_path=dir_path)

        if roster:
            # レポート提出データを出席番号でマッピング
            report_data_map = {}
            for student in students_data:
                # 出席番号を3桁のゼロパディング文字列に統一
                key = str(student['attendance_num']).zfill(3)
                report_data_map[key] = student

            # テンプレートの全学生に対してデータを生成（年、組、番号の順でソート）
            merged_students_data = []
            sorted_keys = sorted(roster.keys(), key=lambda x: (
                int(roster[x]['grade']) if roster[x]['grade'].isdigit() else 999,
                int(roster[x]['class_num']) if roster[x]['class_num'].isdigit() else 999,
                int(x)
            ))
            for attendance_num in sorted_keys:
                roster_info = roster[attendance_num]

                if attendance_num in report_data_map:
                    # レポート提出済み: レポートデータを使用
                    report_info = report_data_map[attendance_num]
                    merged_students_data.append({
                        'attendance_int': int(attendance_num),
                        'attendance_num': attendance_num,
                        'grade': roster_info['grade'],
                        'class_num': roster_info['class_num'],
                        'student_id': report_info.get('student_id', ''),
                        'name': roster_info['name'],
                        'kana_name': roster_info['kana_name'],
                        'page_count': report_info.get('page_count', 0),
                        'consideration_count': report_info.get('consideration_count', 0),
                        'kou_count': report_info.get('kou_count', 0),
                        'input_count': report_info.get('input_count', 0),
                        'output_count': report_info.get('output_count', 0),
                        'test_char_count': report_info.get('test_char_count', 0),
                        'test_count': report_info.get('test_count', 0),
                        'result_count': report_info.get('result_count', 0),
                        'explanation_count': report_info.get('explanation_count', 0),
                        'task_count': report_info.get('task_count', 0),
                        'file_name': report_info.get('file_name', ''),
                        'submitted': True
                    })
                else:
                    # レポート未提出: 名簿情報のみ（キーワードカウントはNone）
                    merged_students_data.append({
                        'attendance_int': int(attendance_num),
                        'attendance_num': attendance_num,
                        'grade': roster_info['grade'],
                        'class_num': roster_info['class_num'],
                        'student_id': '',
                        'name': roster_info['name'],
                        'kana_name': roster_info['kana_name'],
                        'page_count': None,
                        'consideration_count': None,
                        'kou_count': None,
                        'input_count': None,
                        'output_count': None,
                        'test_char_count': None,
                        'test_count': None,
                        'result_count': None,
                        'explanation_count': None,
                        'task_count': None,
                        'file_name': '',
                        'submitted': False
                    })

            students_data = merged_students_data
            print(f"📊 名簿: {len(students_data)}名 (提出: {sum(1 for s in students_data if s['submitted'])}名, "
                  f"未提出: {sum(1 for s in students_data if not s['submitted'])}名)")
        else:
            # テンプレートが読み込めなかった場合は通常のソート
            students_data.sort(key=lambda x: (x['class_num'], x['attendance_int']))
    else:
        # テンプレート不使用の場合は出席番号でソート
        students_data.sort(key=lambda x: (x['class_num'], x['attendance_int']))

    # Excelワークブックを作成
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f"レポート分析_第{chap_num}章"

    # スタイル定義
    header_font = Font(bold=True, size=11, color="FFFFFF")
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center")
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    center_alignment = Alignment(horizontal="center", vertical="center")

    # ヘッダー行を作成
    headers = [
        "年", "組", "出席番号", "学籍番号", "氏名", "カナ氏名", "ページ数",
        "考察", "考", "入", "出", "試", "テスト", "結果", "説明", "課題",
        "元ファイル名"
    ]

    for col_idx, header in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = border

    # データ行を追加
    for row_idx, student in enumerate(students_data, start=2):
        # 氏名を取得（テンプレート使用時は'name'、それ以外は'family_name'と'given_name'を結合）
        if 'name' in student and student['name']:
            full_name = student['name']
        elif 'family_name' in student:
            full_name = student['family_name']
            if 'given_name' in student and student['given_name']:
                full_name += f"_{student['given_name']}"
        else:
            full_name = ""

        # カナ氏名を取得
        kana_name = student.get('kana_name', '')

        # 提出状況を確認
        is_submitted = student.get('submitted', True)

        # データを書き込み（未提出の場合はキーワードカウントを空欄にする）
        row_data = [
            student.get('grade', ''),
            student['class_num'],
            student['attendance_num'],
            student.get('student_id', ''),
            full_name,
            kana_name,
            student.get('page_count', 0) if is_submitted else '',
            student.get('consideration_count', 0) if is_submitted else '',
            student.get('kou_count', 0) if is_submitted else '',
            student.get('input_count', 0) if is_submitted else '',
            student.get('output_count', 0) if is_submitted else '',
            student.get('test_char_count', 0) if is_submitted else '',
            student.get('test_count', 0) if is_submitted else '',
            student.get('result_count', 0) if is_submitted else '',
            student.get('explanation_count', 0) if is_submitted else '',
            student.get('task_count', 0) if is_submitted else '',
            student.get('file_name', '')
        ]

        for col_idx, value in enumerate(row_data, start=1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.border = border

            # 数値列は中央揃え（年、組、出席番号、ページ数、各キーワードカウント）
            if col_idx in [1, 2, 3, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]:
                cell.alignment = center_alignment

            # 背景色の設定
            if is_submitted:
                # 提出済みの学生：問題がある箇所を赤背景
                # 1. ページ数〜課題の列（7-16）で値が0
                # 2. 元ファイル名の列（17）で値が空
                if (col_idx in [7, 8, 9, 10, 11, 12, 13, 14, 15, 16] and value == 0) or \
                   (col_idx == 17 and not value):
                    cell.fill = PatternFill(start_color="FFCCCC", end_color="FFCCCC", fill_type="solid")
            else:
                # 未提出の学生：キーワードカウント列（7-16）は背景色なし（白）
                if col_idx in [7, 8, 9, 10, 11, 12, 13, 14, 15, 16]:
                    cell.fill = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")

    # 列幅を自動調整
    column_widths = {
        'A': 6,   # 年
        'B': 6,   # 組
        'C': 10,  # 出席番号
        'D': 12,  # 学籍番号
        'E': 18,  # 氏名
        'F': 22,  # カナ氏名
        'G': 10,  # ページ数
        'H': 8,   # 考察
        'I': 8,   # 考
        'J': 8,   # 入
        'K': 8,   # 出
        'L': 8,   # 試
        'M': 8,   # テスト
        'N': 8,   # 結果
        'O': 8,   # 説明
        'P': 8,   # 課題
        'Q': 50,  # 元ファイル名
    }

    for col, width in column_widths.items():
        ws.column_dimensions[col].width = width

    # フリーズペイン（ヘッダー行を固定）
    ws.freeze_panes = 'A2'

    # テーブルとして設定
    # テーブルの範囲を決定（A1からデータの最終行・最終列まで）
    table_ref = f"A1:Q{len(students_data) + 1}"  # ヘッダー行を含む

    # テーブルを作成
    table = Table(displayName="ReportData", ref=table_ref)

    # テーブルスタイルを設定
    style = TableStyleInfo(
        name="TableStyleMedium9",  # Excelの標準テーブルスタイル
        showFirstColumn=False,
        showLastColumn=False,
        showRowStripes=True,
        showColumnStripes=False
    )
    table.tableStyleInfo = style

    # テーブルをワークシートに追加
    ws.add_table(table)

    # ファイルを保存
    try:
        wb.save(output_file)
        print(f"✅ Excelファイルを出力しました: {output_file}")
        print(f"📊 データ件数: {len(students_data)}名")
        return output_file
    except Exception as e:
        print(f"❌ Excelファイルの保存に失敗しました: {e}")
        return None


class SheetGenerator:
    """
    採点結果のシート生成クラス

    utils/sheet_generator.pyの機能を統合しています。
    """

    def __init__(self, base_dir: str):
        """
        初期化

        引数:
            base_dir (str): ベースディレクトリパス
        """
        self.base_dir = Path(base_dir)
        self.output_dir = self.base_dir / "reports"
        self.output_dir.mkdir(exist_ok=True)

    def generate_summary_sheet(self, final_summary: Dict[str, Any]) -> str:
        """
        最終サマリーからシートを生成

        引数:
            final_summary (dict): 最終サマリーデータ

        戻り値:
            str: 生成されたCSVファイルのパス
        """
        session_id = final_summary['session_id']

        # CSV形式のサマリーシート生成
        csv_file = self.output_dir / f"summary_sheet_{session_id}.csv"
        self._generate_csv_summary(final_summary, str(csv_file))

        # 詳細JSON レポート生成
        json_file = self.output_dir / f"detailed_report_{session_id}.json"
        self._generate_json_report(final_summary, str(json_file))

        # 学生別結果シート生成
        student_csv = self.output_dir / f"student_results_{session_id}.csv"
        self._generate_student_results_sheet(final_summary, str(student_csv))

        return str(csv_file)

    def _generate_csv_summary(self, final_summary: Dict[str, Any], output_file: str) -> None:
        """CSVサマリーシートの生成"""
        with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)

            # ヘッダー情報
            writer.writerow(['=== 採点サマリー ==='])
            writer.writerow(['セッションID', final_summary['session_id']])
            writer.writerow(['実行日時', final_summary['timestamp']])
            writer.writerow(['章番号', final_summary['config_summary']['chapter']])
            writer.writerow(['対象課題', ', '.join(final_summary['config_summary']['exercises'])])
            writer.writerow([])

            # 実行サマリー
            exec_summary = final_summary['execution_summary']
            writer.writerow(['=== 実行結果サマリー ==='])
            writer.writerow(['総課題数', exec_summary['total_exercises']])
            writer.writerow(['成功課題数', exec_summary['successful_exercises']])
            writer.writerow(['失敗課題数', exec_summary['failed_exercises']])
            writer.writerow(['総実行時間（秒）', f"{exec_summary['total_duration']:.2f}"])
            writer.writerow([])

            # 安全性サマリー
            safety_summary = final_summary['safety_summary']
            writer.writerow(['=== 安全性チェック結果 ==='])
            writer.writerow(['事前チェック', '成功' if safety_summary['pre_check_success'] else '失敗'])
            writer.writerow(['事後検証', '成功' if safety_summary['post_validation_success'] else '失敗'])
            writer.writerow(['警告数', safety_summary['total_warnings']])
            writer.writerow(['エラー数', safety_summary['total_errors']])
            writer.writerow([])

            # 課題別詳細
            writer.writerow(['=== 課題別実行結果 ==='])
            writer.writerow(['課題番号', 'ステータス', 'コンパイル', '実行', '採点', '実行時間（秒）'])

            detailed_results = final_summary['detailed_results']
            for ex_num, exercise_result in detailed_results['exercises'].items():
                status = '成功' if exercise_result.get('success', False) else '失敗'

                stages = exercise_result.get('stages', {})
                compile_status = '○' if stages.get('compile', {}).get('success', False) else '×'
                run_status = '○' if stages.get('run', {}).get('success', False) else '×'
                score_status = '○' if stages.get('scoring', {}).get('success', False) else '×'

                total_duration = sum(
                    stage.get('duration_seconds', 0)
                    for stage in stages.values()
                )

                writer.writerow([
                    ex_num, status, compile_status, run_status, score_status, f"{total_duration:.2f}"
                ])

    def _generate_json_report(self, final_summary: Dict[str, Any], output_file: str) -> None:
        """詳細JSONレポートの生成"""
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(final_summary, f, indent=4, ensure_ascii=False)

    def _generate_student_results_sheet(self, final_summary: Dict[str, Any], output_file: str) -> None:
        """学生別結果シートの生成"""
        try:
            with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)

                # ヘッダー
                writer.writerow(['学生名', '学籍番号', '課題番号', '採点結果',
                                'ファイル名', 'コンパイル結果', '実行結果'])

                # 詳細結果から学生データを抽出
                config_summary = final_summary['config_summary']

                for ex_num in config_summary['exercises']:
                    # 実行結果ファイルを読み込んで学生別データを取得
                    self._extract_student_data_for_exercise(writer, ex_num, final_summary)

        except Exception as e:
            # 学生データが取得できない場合は空のシートを作成
            with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(['学生別結果の詳細データが取得できませんでした'])
                writer.writerow(['エラー', str(e)])

    def _extract_student_data_for_exercise(self, writer, ex_num: str,
                                            final_summary: Dict[str, Any]) -> None:
        """課題ごとの学生データを抽出してCSVに書き込み"""
        try:
            # 結果ファイルパスを構築
            config_summary = final_summary['config_summary']
            chapter = config_summary['chapter']

            result_file_path = self.base_dir / f"chap{chapter}/data/output/result_chap{chapter}_ex{ex_num}.json"

            if result_file_path.exists():
                with open(result_file_path, 'r', encoding='utf-8') as f:
                    result_data = json.load(f)

                for student_result in result_data:
                    # ファイル名から学生情報を抽出
                    file_name = student_result.get('file_name', '')
                    student_info = self._parse_student_info_from_filename(file_name)

                    # 採点結果を判定（簡易版）
                    score_result = self._determine_score_result(student_result)

                    writer.writerow([
                        student_info['name'],
                        student_info['student_id'],
                        ex_num,
                        score_result,
                        file_name,
                        student_result.get('compile_status', '不明'),
                        student_result.get('run_status', '不明')
                    ])
            else:
                writer.writerow(['', '', ex_num, 'データなし', '', '', ''])

        except Exception as e:
            writer.writerow(['', '', ex_num, f'エラー: {e}', '', '', ''])

    def _parse_student_info_from_filename(self, filename: str) -> Dict[str, str]:
        """ファイル名から学生情報を抽出"""
        try:
            # ファイル名を分割
            parts = filename.replace('.c', '').split('_')

            if len(parts) >= 6:
                return {
                    'name': f"{parts[4]} {parts[5]}",
                    'student_id': parts[3] if len(parts) > 3 else '不明'
                }
            else:
                return {
                    'name': filename.replace('.c', ''),
                    'student_id': '不明'
                }
        except Exception:
            return {
                'name': filename.replace('.c', ''),
                'student_id': '不明'
            }

    def _determine_score_result(self, student_result: Dict[str, Any]) -> str:
        """学生の採点結果を判定（簡易版）"""
        try:
            # stdout_casesが全て成功しているかチェック
            stdin_stdout_cases = student_result.get('stdin_stdout_cases', [])

            if not stdin_stdout_cases:
                return '実行なし'

            # 何らかの出力があれば部分点、詳細な採点は別途実装
            has_output = any(
                case.get('stdout', '').strip()
                for case in stdin_stdout_cases
            )

            return '出力あり' if has_output else '出力なし'

        except Exception:
            return '判定不可'

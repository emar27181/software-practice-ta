"""
Excel出力時の採点機能

result_chap{XX}_ex{YY}.jsonとanswer_chap{XX}.jsonを直接比較して
正誤判定を行い、Excel用のデータを生成する
"""

import os
import json
from pathlib import Path
from .scoring import is_check_correct


def get_scoring_results_for_excel(dir_path, chap_num, ex_nums, year='2025b'):
    """
    Excel出力用に、result JSONとanswer JSONを直接比較して採点結果を取得

    Args:
        dir_path (str): ディレクトリパス
        chap_num (str): 章番号 (例: "05")
        ex_nums (list): 演習番号リスト (例: ["01", "02", "03"])
        year (str): 年度 (デフォルト: '2025b')

    Returns:
        dict: {file_name: {ex_num: is_correct, ...}, ...}
    """
    print(f"\n{'='*80}")
    print(f"📊 Excel用採点結果を取得しています...")
    print(f"{'='*80}\n")

    # 学生ごとの採点結果を格納
    scoring_results = {}

    # answer JSONを読み込む
    answer_file_path = f'{dir_path}/chap{chap_num}/data/input/answer_chap{chap_num}.json'

    if not os.path.exists(answer_file_path):
        print(f"⚠️  正答例ファイルが見つかりません: {answer_file_path}")
        return scoring_results

    try:
        with open(answer_file_path, 'r', encoding='utf-8') as f:
            answer_data = json.load(f)
    except Exception as e:
        print(f"❌ 正答例ファイルの読み込みに失敗: {e}")
        return scoring_results

    # 各演習ごとに採点
    for ex_num in ex_nums:
        result_file_path = f'{dir_path}/chap{chap_num}/data/output/result_chap{chap_num}_ex{ex_num}.json'

        if not os.path.exists(result_file_path):
            print(f"⚠️  ex{ex_num}: 実行結果ファイルが見つかりません（スキップ）")
            continue

        try:
            # result JSONを読み込む
            with open(result_file_path, 'r', encoding='utf-8') as f:
                result_data = json.load(f)

            # この演習の正答例を取得
            stdin_stdout_answers = None
            check_type = "is_contained"

            for answer_info in answer_data:
                ex_data_value = answer_info.get("ex", "")

                # 型を統一して比較
                try:
                    ex_data_int = int(ex_data_value)
                    ex_num_int = int(ex_num)
                    is_match = (ex_data_int == ex_num_int)
                except ValueError:
                    is_match = (str(ex_data_value) == str(ex_num))

                if is_match:
                    stdin_stdout_answers = answer_info.get("stdin_stdout_answers", [])
                    check_type = answer_info.get("check_type", "is_contained")
                    break

            if not stdin_stdout_answers:
                print(f"⚠️  ex{ex_num}: 正答例が見つかりません（スキップ）")
                continue

            # 各学生の結果を採点
            correct_count = 0
            total_count = 0

            for student_result in result_data:
                file_name = student_result.get('file_name', '')
                stdin_stdout_cases = student_result.get('stdin_stdout_cases', [])

                if file_name not in scoring_results:
                    scoring_results[file_name] = {}

                # この学生のこの演習は正解か
                is_all_correct = True

                # 各テストケースで正誤判定
                for answer_case in stdin_stdout_answers:
                    stdin_answer = answer_case.get('stdin', '')
                    stdout_answer = answer_case.get('stdout', '')

                    # ファイル参照の解決
                    if isinstance(stdout_answer, str) and stdout_answer.startswith('@file:'):
                        stdout_file_path = stdout_answer[6:]
                        # shaks12関連ファイルの特別処理
                        if stdout_file_path in ['shaks12_result.txt']:
                            stdout_file_path = f'{dir_path}/chap{chap_num}/data/input/{stdout_file_path}'

                        try:
                            with open(stdout_file_path, 'r', encoding='utf-8') as f:
                                stdout_answer = f.read()
                        except Exception as e:
                            print(f"⚠️  ファイル読み込み失敗: {stdout_file_path}")
                            stdout_answer = ""

                    # 対応する実行結果を探す
                    found_match = False
                    for result_case in stdin_stdout_cases:
                        if result_case.get('stdin', '') == stdin_answer:
                            stdout_result = result_case.get('stdout', '')

                            # ファイル参照の解決
                            if isinstance(stdout_result, str) and stdout_result.startswith('@file:'):
                                stdout_file_path = stdout_result[6:]
                                try:
                                    with open(stdout_file_path, 'r', encoding='utf-8') as f:
                                        stdout_result = f.read()
                                except:
                                    stdout_result = ""

                            # 正誤判定
                            is_correct = is_check_correct(stdout_result, stdout_answer, check_type)

                            if not is_correct:
                                is_all_correct = False

                            found_match = True
                            break

                    if not found_match:
                        # 実行結果が見つからない場合は不正解
                        is_all_correct = False

                # 結果を格納
                scoring_results[file_name][ex_num] = is_all_correct

                total_count += 1
                if is_all_correct:
                    correct_count += 1

            # 統計を表示
            if total_count > 0:
                correct_rate = (correct_count / total_count) * 100
                print(f"✅ ex{ex_num}: {correct_count}/{total_count}名正解 ({correct_rate:.1f}%)")
            else:
                print(f"⚠️  ex{ex_num}: 採点対象なし")

        except Exception as e:
            print(f"❌ ex{ex_num}: 採点処理でエラー - {e}")

    print(f"\n{'='*80}")
    print(f"✅ Excel用採点結果の取得が完了しました")
    print(f"📊 採点済み学生数: {len(scoring_results)}名")
    print(f"📊 採点済み演習数: {len(ex_nums)}個")
    print(f"{'='*80}\n")

    return scoring_results


def create_scoring_summary_from_results(dir_path, chap_num, ex_nums, year='2025b'):
    """
    result JSONから直接採点結果サマリーを作成

    Args:
        dir_path (str): ディレクトリパス
        chap_num (str): 章番号
        ex_nums (list): 演習番号リスト
        year (str): 年度

    Returns:
        dict: scoring_summary形式のデータ
    """
    scoring_results = get_scoring_results_for_excel(dir_path, chap_num, ex_nums, year)

    # scoring_summary形式に変換（学籍番号をキーに使用）
    # 同じ学生が複数のファイルで登場する場合は演習結果をマージ
    scoring_summary = {}
    for file_name, exercises in scoring_results.items():
        # ファイル名から学籍番号を抽出: 理工_2_15_002_157R247082_アズマ_ダイナ_1_ex01
        parts = file_name.split('_')
        if len(parts) >= 5:
            student_id = parts[4]  # 157R247082

            # すでにこの学生のデータがない場合は初期化
            if student_id not in scoring_summary:
                scoring_summary[student_id] = {}

            # 演習結果を追加（マージ）
            for ex_num, is_correct in exercises.items():
                scoring_summary[student_id][ex_num] = {
                    'is_correct': is_correct,
                    'test_cases_passed': 1 if is_correct else 0,
                    'total_test_cases': 1,
                    'score': 1 if is_correct else 0
                }

    return scoring_summary

import json
import os
from datetime import datetime
from pathlib import Path
from .utils import get_json_data, resolve_stdout_reference, print_colored_text, get_base_dir
from .config import IS_PRINT_ALL_NAMES, DEBUG

def resolve_file_reference(value, chap_num=None, dir_path=None):
    """
    ファイル参照を解決する関数

    Args:
        value: 値（文字列またはファイル参照）
        chap_num: 章番号（オプション）
        dir_path: ベースディレクトリパス（省略時はconfig.pyから自動取得）

    Returns:
        str: 解決された値
    """
    if dir_path is None:
        dir_path = get_base_dir()

    if isinstance(value, str) and value.startswith('@file:'):
        file_path = value[6:]  # @file:を削除

        # shaks12関連ファイルの特別処理
        if file_path in ['shaks12.txt', 'shaks12_result.txt']:
            if chap_num:
                # chap_numが文字列の場合は数値に変換してからフォーマット
                chap_num_int = int(chap_num) if isinstance(chap_num, str) else chap_num
                file_path = f"{dir_path}/chap{chap_num_int:02d}/data/input/{file_path}"
            else:
                # フォールバック: assetsディレクトリから探す
                file_path = f"../../assets/shaks12/{file_path}"
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                # print(f"file_path: {file_path}")
                return f.read()
        except FileNotFoundError:
            print(f"Warning: file not found: {file_path}")
            return ""
        except Exception as e:
            print(f"Error reading file {file_path}: {e}")
            return ""
    return value


# def is_check_correct(result, answer, check_type):
#     if check_type == "is_contained":
#         return answer in result

def is_check_correct(result, answer, check_type):
    def normalize_like_diff_w(text):
        """diff -w相当の正規化：空白文字の違いを無視"""
        import re
        # 1. 行末の空白を削除
        lines = text.splitlines()
        lines = [line.rstrip() for line in lines]
        # 2. 連続する空白文字を単一スペースに変換
        normalized_lines = []
        for line in lines:
            normalized_line = re.sub(r'\s+', ' ', line).strip()
            normalized_lines.append(normalized_line)
        return '\n'.join(normalized_lines)

    if check_type == "is_contained":
        # 文字レベルでの順序検知（スペース・改行を除いた文字が順序通りに出現するかチェック）
        norm_answer = normalize_like_diff_w(answer)
        norm_result = normalize_like_diff_w(result)
        
        # スペースと改行を除去して文字列を作成（大文字小文字も統一）
        import re
        answer_chars = re.sub(r'\s+', '', norm_answer).lower()  # 答えから空白類を除去し小文字に変換
        result_chars = re.sub(r'\s+', '', norm_result).lower()  # 結果から空白類を除去し小文字に変換
        
        if not answer_chars:
            return True  # 空の答えは常にマッチ
        
        # 答えの各文字が順序通りに結果に含まれているかチェック
        current_pos = 0
        for char in answer_chars:
            # 現在位置以降で文字を検索
            found_pos = result_chars.find(char, current_pos)
            if found_pos == -1:
                return False  # 文字が見つからない
            current_pos = found_pos + 1
        
        return True  # すべての文字が順序通りに見つかった
    elif check_type == "exact_match":
        # diff -w相当の比較で完全一致チェック（大文字小文字を区別しない）
        norm_answer = normalize_like_diff_w(answer).lower()
        norm_result = normalize_like_diff_w(result).lower()
        # print(f"norm_answer: {norm_answer}")
        # print(f"norm_result: {norm_result}")
        
        return norm_answer == norm_result
    else:
        # デフォルトは完全一致（大文字小文字を区別しない）
        norm_answer = normalize_like_diff_w(answer).lower()
        norm_result = normalize_like_diff_w(result).lower()
        return norm_answer == norm_result
    print(f"result: {result}(result)")


def get_all_scoring_data(dir_path, chap_num, ex_num, case_nums=None):
    """ 引数で受け取る回の課題の各入力ケースごとに正解比較を行う関数

    Args:
        chap_num (_type_): _description_
        ex_num (_type_): _description_
        case_nums (list, optional): 採点対象のテストケース番号. Defaults to None.
    
    Returns:
        list: 採点結果データのリスト
    """

    print(f"=== 第{chap_num}回 課題{ex_num} ===============")

    # === 標準入出力の正解ペアを取得 ===================================
    input_answer_file_path = f'{dir_path}/chap{chap_num}/data/input/answer_chap{chap_num}.json'
    input_result_file_path = f'{dir_path}/chap{chap_num}/data/output/result_chap{chap_num}_ex{ex_num.zfill(2)}.json'
    answer_data = get_json_data(input_answer_file_path)
    result_data = get_json_data(input_result_file_path)
    stdin_stdout_answers = []  # 入力とそれに対する正解を保存するリスト
    check_type = "is_contained"  # デフォルトの比較方式

    for answer_info in answer_data:
        # 型を統一して比較（数値と文字列の両方、先頭ゼロも対応）
        ex_data_value = answer_info["ex"]
        ex_num_value = ex_num
        
        # 両方が数値に変換可能な場合は数値比較、それ以外は文字列比較
        try:
            ex_data_int = int(ex_data_value)
            ex_num_int = int(ex_num_value)
            is_match = (ex_data_int == ex_num_int)
        except ValueError:
            # 数値変換できない場合は文字列として比較
            is_match = (str(ex_data_value) == str(ex_num_value))
        
        if is_match:
            stdin_stdout_answers = answer_info["stdin_stdout_answers"]
            # 比較方式を取得（設定されていない場合はデフォルト値を使用）
            check_type = answer_info.get("check_type", "is_contained")
            break

    # テストケース番号が指定されている場合、対象のテストケースのみにフィルタリング
    if case_nums is not None and len(case_nums) > 0:
        filtered_stdin_stdout_answers = []
        for case_num in case_nums:
            # 空文字列はスキップ
            if not case_num or case_num.strip() == "":
                continue
                
            if case_num.isdigit():
                # 数字の場合はインデックスとして扱う（1-indexedから0-indexedに変換）
                idx = int(case_num) - 1
                if 0 <= idx < len(stdin_stdout_answers):
                    filtered_stdin_stdout_answers.append(stdin_stdout_answers[idx])
            else:
                # 文字列の場合はパターンマッチング（空文字列でない場合のみ）
                for i, answer in enumerate(stdin_stdout_answers):
                    if case_num in str(answer.get('stdin', '')) or case_num in f"test{i+1}":
                        filtered_stdin_stdout_answers.append(answer)
        
        # フィルタ結果があるか、元のcase_numsに有効な値があった場合のみフィルタリング適用
        if filtered_stdin_stdout_answers or any(c and c.strip() for c in case_nums):
            stdin_stdout_answers = filtered_stdin_stdout_answers

    if (DEBUG):
        print(f"~~~ 課題{ex_num}の比較方式: {check_type} ~~~")
        if case_nums is not None:
            print(f"~~~ 対象テストケース: {case_nums} (実際に採点対象: {len(stdin_stdout_answers)}個) ~~~")

    # === 採点結果を保存するリスト ===================================
    scoring_data = []
    num_correct = 0

    # === 人ごとに出力結果を採点 =======================================
    for result_info in result_data:
        
        if (IS_PRINT_ALL_NAMES):
            print(f"\n=== {result_info['file_name']} ============ ")
        stdin_stdout_cases = result_info['stdin_stdout_cases']
        
        # 学生の採点結果を初期化
        student_result = {
            'file_name': result_info['file_name'],
            'student_id': result_info.get('student_id', ''),
            'student_name': result_info.get('student_name', ''),
            'student_class': result_info.get('student_class', ''),
            'is_correct': True,  # 全てのテストケースが正解かどうか
            'test_cases': []
        }
        
        # 各入力ごとに出力結果を正解と比較
        for stdin_stdout_answer in stdin_stdout_answers:
            stdin = stdin_stdout_answer['stdin']
            stdout_answer = resolve_stdout_reference(stdin_stdout_answer['stdout'], chap_num, dir_path)
            # if (DEBUG):
            #     print(f"===[stdin]===\n{stdin}\n===[stdout_answer]===\n{stdout_answer}\n"+"="*20)

            # 入力ケースが一致する場合，正解と比較
            for stdin_stdout_case in stdin_stdout_cases:
                # ファイル参照を解決してから比較
                case_stdin = resolve_file_reference(stdin_stdout_case['stdin'], chap_num, dir_path)
                case_stdout = resolve_file_reference(stdin_stdout_case['stdout'], chap_num, dir_path)
                
                if (stdin_stdout_case['stdin'] == stdin):
                    stdout_result = case_stdout
                    if (DEBUG):
                        print(f"===[stdin]===\n{stdin[:100]}...\n===[stdout_answer (first 200chars)]===\n{stdout_answer[:200]}...\n===[stdout_result (first 200chars)]===")
                        
                        print(f"{stdout_result[:200]}...\n"+"="*20)
                    # JSONファイルで設定された比較方式を使用
                    is_correct = is_check_correct(stdout_result, stdout_answer, check_type)
                    if (DEBUG):
                        print(f"比較結果: {is_correct}, 比較方式: {check_type}")
                    # テストケース結果を記録
                    test_case_result = {
                        'stdin': stdin,
                        'stdout_answer': stdout_answer,
                        'stdout_result': stdout_result,
                        'stderr_result': stdin_stdout_case.get('stderr', ''),
                        'is_correct': is_correct,
                        'execution_time': stdin_stdout_case.get('execution_time', None)
                    }
                    student_result['test_cases'].append(test_case_result)

                    if (not is_correct):
                        student_result['is_correct'] = False
        
        # 学生の結果を追加
        scoring_data.append(student_result)
        if student_result['is_correct']:
            num_correct += 1
        else:
            # 不一致の学生の場合、詳細表示（学生ごとに一度だけ）
            def count_lines(text):
                return (text.count('\n') + 1)

            def format_output_for_display(text):
                """20行を超える場合は先頭5行と末尾5行のみ表示"""
                lines = text.splitlines()
                if len(lines) <= 20:
                    return text
                else:
                    first_5 = '\n'.join(lines[:5])
                    last_5 = '\n'.join(lines[-5:])
                    return f"{first_5}\n... ({len(lines) - 10}行省略) ...\n{last_5}"

            if (not IS_PRINT_ALL_NAMES):
                print(f"=== {result_info['file_name']} ============= ")
            print(f"【ファイル名】")
            print_colored_text(f"{dir_path}/chap{chap_num}/program/ex{ex_num.zfill(2)}/{result_info['file_name']}.c",  (200, 0, 0))
            
            # 不一致のテストケースをすべて表示
            for i, test_case in enumerate(student_result['test_cases']):
                if not test_case['is_correct']:
                    print(f"\n【テストケース {i+1} - 不一致】")
                    print(f"【入力 (stdin)】\n{test_case['stdin']}")
                    
                    # 対応するstdoutファイルパスを探して表示
                    corresponding_stdout_path = None
                    for stdin_stdout_case in stdin_stdout_cases:
                        if stdin_stdout_case['stdin'] == test_case['stdin']:
                            stdout_value = stdin_stdout_case.get('stdout', '')
                            if isinstance(stdout_value, str) and stdout_value.startswith('@file:'):
                                corresponding_stdout_path = stdout_value[6:]  # @file:を削除
                            break
                    
                    if corresponding_stdout_path:
                        print(f"【実際の出力ファイル】")
                        print_colored_text(f"{corresponding_stdout_path}", (200, 0, 0))
                    
                    print(f"\n【想定される出力", end="")
                    print_colored_text("(あくまで一例)", (200, 0, 0))
                    print(f"(stdout_answer)】(行数: {count_lines(test_case['stdout_answer'])}) (比較方式: {check_type})\n{format_output_for_display(test_case['stdout_answer'])}")
                    print(f"\n【実際の出力 (stdout_result)】(行数: {count_lines(test_case['stdout_result'])}) \n")
                    print_colored_text(format_output_for_display(test_case['stdout_result']), (200, 0, 0))
                    print("")
            print("="*60 + "\n")

    print(f"正解した学生: {num_correct} / {len(scoring_data)}")
    correct_rate = (num_correct / len(scoring_data)) * 100 if scoring_data else 0
    print(f"正解率: {correct_rate:.1f}%")

    return scoring_data


def save_scoring_results(dir_path, chap_num, ex_num, scoring_data=None):
    """
    採点結果をJSON形式で保存する
    
    Args:
        chap_num (str): 章番号 (例: "05")
        ex_num (str): 課題番号 (例: "01")
        scoring_data (list, optional): 採点データ。Noneの場合は新規取得
    
    Returns:
        str: 保存されたファイルのパス
    """
    if scoring_data is None:
        scoring_data = get_all_scoring_data(dir_path, chap_num, ex_num)

    # 出力ディレクトリの準備
    output_dir = Path(f"{dir_path}/chap{chap_num}/data/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 採点時刻を取得（メタデータとファイル名の両方で使用）
    timestamp = datetime.now()
    
    # 採点結果の整理
    results = {
        "metadata": {
            "chapter": chap_num,
            "exercise": ex_num,
            "timestamp": timestamp.isoformat(),
            "total_students": len(scoring_data),
            "correct_count": sum(1 for item in scoring_data if item.get('is_correct', False)),
            "correct_rate": round((sum(1 for item in scoring_data if item.get('is_correct', False)) / len(scoring_data)) * 100, 1) if scoring_data else 0.0
        },
        "results": []
    }
    
    # 各学生の結果を整理
    for item in scoring_data:
        student_result = {
            "file_name": item.get('file_name', ''),
            "student_info": {
                "id": item.get('student_id', ''),
                "name": item.get('student_name', ''),
                "class": item.get('student_class', '')
            },
            "scoring": {
                "is_correct": item.get('is_correct', False),
                "score": 1 if item.get('is_correct', False) else 0,
                "max_score": 1,
                "test_cases_passed": sum(1 for tc in item.get('test_cases', []) if tc.get('is_correct', False)),
                "total_test_cases": len(item.get('test_cases', []))
            },
            "test_cases": item.get('test_cases', []),
            "file_info": {
                "file_path": f"{dir_path}/chap{chap_num}/program/ex{ex_num.zfill(2)}/{item.get('file_name', '')}.c"
            }
        }
        results["results"].append(student_result)
    
    # ファイル名の生成（採点結果専用・採点時刻付き）
    timestamp_str = timestamp.strftime("%Y%m%d_%H%M")
    output_file = output_dir / f"scoring_result_chap{chap_num}_ex{ex_num.zfill(2)}_{timestamp_str}.json"
    
    # JSONファイルとして保存
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 採点結果を保存しました: {output_file}")
    print(f"📊 総学生数: {results['metadata']['total_students']}")
    print(f"📊 正解者数: {results['metadata']['correct_count']}")
    print(f"📊 正解率: {results['metadata']['correct_rate']}%")
    
    return str(output_file)


def save_all_scoring_results(dir_path, chap_num, ex_nums):
    """
    指定された章の複数課題の採点結果を一括保存
    
    Args:
        chap_num (str): 章番号 (例: "05")
        ex_nums (list): 課題番号リスト (例: ["01", "02", "03"])
    
    Returns:
        list: 保存されたファイルパスのリスト
    """
    saved_files = []
    
    print(f"🎯 第{chap_num}章の採点結果保存を開始...")
    
    for ex_num in ex_nums:
        print(f"\n📝 ex{ex_num} の採点結果を処理中...")
        try:
            file_path = save_scoring_results(dir_path, chap_num, ex_num)
            saved_files.append(file_path)
        except Exception as e:
            print(f"❌ ex{ex_num} の保存に失敗: {e}")
    
    print(f"\n🎉 第{chap_num}章の採点結果保存完了!")
    print(f"📁 保存されたファイル数: {len(saved_files)}")
    
    return saved_files


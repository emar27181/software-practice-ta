import subprocess
import os
import json
import datetime
import re

DEBUG = True 
DEBUG = False 

def save_json(filepath, data):
    json_data = []

    for personal_data in data:
        json_data.append(personal_data)

    # パスが存在しない場合は作成
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    with open(filepath, 'w', encoding='utf-8') as file:
        json.dump(json_data, file, indent=4, ensure_ascii=False,)

    print(f"{filepath} が保存されました．")

def get_base_dir():
    """
    設定ファイルから基準ディレクトリを取得する関数
    config.pyのDIR_PATHを参照する

    戻り値:
        str: 基準ディレクトリパス（例: 'src/scoring_2025a'）
    """
    try:
        from .config import DIR_PATH
        return DIR_PATH
    except ImportError:
        # configがない場合はカレントディレクトリから推測
        import os
        cwd = os.getcwd()
        # src/scoring_XXXXパターンを探す
        if 'src/scoring_' in cwd:
            import re
            match = re.search(r'(src/scoring_[^/]+)', cwd)
            if match:
                return match.group(1)
        # デフォルトフォールバック
        return 'src/scoring_2000X'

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
    if dir_path is None:
        dir_path = get_base_dir()

    if(DEBUG ):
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
            if(DEBUG):
                print(f"Comparing (int): ex_data={ex_data_int} vs ex_num={ex_num_int} -> {is_match}")
        except ValueError:
            # 数値変換できない場合は文字列として比較
            is_match = (str(ex_data_value) == str(ex_num_value))
            if(DEBUG):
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

def get_pdf_pages_count(pdf_path):
    """ PDFファイルのページ数を取得する関数

    引数:
        pdf_path: PDFファイルのパス

    戻り値:
        ページ数（整数）
    """
    try:
        from PyPDF2 import PdfReader
        reader = PdfReader(pdf_path)
        return len(reader.pages)
    except Exception as e:
        print(f"PDF読み込みエラー: {e}")
        return 0
    
def all_get_pdf_pages_count(pdf_dir):
    json_data = []
    for file_name in os.listdir(pdf_dir):
        if file_name.endswith('.pdf'):
            pdf_path = os.path.join(pdf_dir, file_name)
            pages_count = get_pdf_pages_count(pdf_path)
            # print(f"{file_name} のページ数: {pages_count}")
            
            personal_json_data = {
                "file_name": file_name,
                "pages_count": pages_count,
                "file_path": pdf_path
            }
            json_data.append(personal_json_data)
    
    return json_data

def save_pdf_pages_count(chap_num, dir_path=None):
    if dir_path is None:
        dir_path = get_base_dir()
    input_dir_path = f'{dir_path}/chap{chap_num}/program/report'
    output_file_path = f'{dir_path}/chap{chap_num}/data/output/result_chap{chap_num}_report.json'
    data = all_get_pdf_pages_count(input_dir_path)
    save_json(output_file_path, data)
    
def print_pdf_pages_under_num(chap_num, print_threshold, dir_path=None):
    """ 指定されたディレクトリ内のPDFファイルのページ数が指定された数以下のファイル名を出力する関数

    引数:
        chap_num: 章番号
        print_threshold: ページ数の上限
        dir_path: ベースディレクトリパス（省略時はconfig.pyから自動取得）
    """
    if dir_path is None:
        dir_path = get_base_dir()
    input_file_path = f'{dir_path}/chap{chap_num}/data/output/result_chap{chap_num}_report.json'
    
    json_data = get_json_data(input_file_path)
    for personal_json_data in json_data:
        if (personal_json_data['pages_count'] <= print_threshold):
            print(f"{personal_json_data['file_path']}: {personal_json_data['pages_count']} ページ")

def get_json_data(file_path):
    """ 引数で受け取るパスのjsonファイルを読み込み，データを返す関数

    引数:
        file_path: jsonファイルのパス

    戻り値:
        data: jsonファイルのデータ
    """

    # ファイルの読み込み
    try:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
            return []

        with open(file_path, 'r') as f:
            data = json.load(f)
            print(f"{file_path} が正常に読み込まれました．")
            return data
    except FileNotFoundError as e:
        print(f"エラー: {e}")
        return []
    except json.JSONDecodeError as e:
        print(f"JSONデコードエラー: {e}. ファイルの内容を確認してください。")
        return []
    except Exception as e:
        print(f"予期しないエラーが発生しました: {e}")
        return []


def all_compile(c_dir):
    # programディレクトリ内のすべての.cファイルを共有ライブラリにコンパイル
    for filename in os.listdir(c_dir):
        if filename.endswith('.c'):
            filepath = os.path.join(c_dir, filename)
            libname = os.path.splitext(filename)[0].replace('\u3000', '_')  # 全角スペース（\u3000）を削除, 拡張子を除いたファイル名
            # .soファイルを作成
            subprocess.run(['gcc', '-o', f'{c_dir}/{libname}.o', filepath])
            print(f"{filepath} is compiled.")


def get_all_run_data(lib_dir, stdin_cases, debug, timeout=60):
    stdout_log = []

    # ディレクトリ内のすべての実行ファイルをロードして関数を呼び出す
    for file_name in os.listdir(lib_dir):
        if file_name.endswith('.o'):
            print(f"=== {file_name} ============")
            stdout_cases = []
            stdin_stdout_cases = []
            dir_path = os.path.join(lib_dir, file_name)  # dir_pathをループ外で定義
            
            for i, stdin in enumerate(stdin_cases):
                if (debug):
                    print(f"-[stdin]-------\n{stdin}")

                # サブプロセスで実行ファイルを実行し、標準入力を渡す
                try:
                    result = subprocess.run(dir_path, input=stdin, capture_output=True, text=True, timeout=timeout)
                    stdout_output = result.stdout
                    execution_status = "completed"
                    if (debug):
                        print(f"-[stdout]-------\n{stdout_output}")
                except subprocess.TimeoutExpired:
                    stdout_output = f"[TIMEOUT ERROR] プログラムが{timeout}秒でタイムアウトしました。実行が終わりませんでした。"
                    execution_status = "timeout"
                    if (debug):
                        print(f"-[stdout]-------\n{stdout_output}")
                except Exception as e:
                    stdout_output = f"[EXECUTION ERROR] 実行中にエラーが発生しました: {str(e)}"
                    execution_status = "error"
                    if (debug):
                        print(f"-[stdout]-------\n{stdout_output}")
                
                stdout_cases.append(stdout_output)
                
                # stdin/stdoutをファイルに書き出すかどうかを判断
                stdin_value = stdin
                stdout_value = stdout_output
                
                # stdinとstdoutの合計サイズが大きい場合は外部ファイルに保存
                if len(stdin) + len(stdout_output) > 1000:  # 1KB以上の場合は外部ファイルに保存
                    # 外部ファイルディレクトリを作成
                    # lib_dirから章番号を抽出 (例: src/scoring_2025a/chap09/program/ex06-binary -> chap09)
                    path_parts = lib_dir.split('/')
                    chap_part = None
                    for part in path_parts:
                        if part.startswith('chap'):
                            chap_part = part
                            break
                    
                    ex_name = os.path.basename(lib_dir)
                    if chap_part:
                        # chap09/data/output/result_chap09_ex06-binary の形式
                        # lib_dirからベースディレクトリを抽出
                        path_match = re.search(r'(src/scoring_[^/]+)', lib_dir)
                        if path_match:
                            base_dir_from_path = path_match.group(1)
                        else:
                            base_dir_from_path = get_base_dir()
                        output_base_dir = os.path.join(base_dir_from_path, chap_part, 'data', 'output')
                        external_dir = os.path.join(output_base_dir, f"result_{chap_part}_{ex_name}")
                    else:
                        # フォールバック：従来の方式
                        parent_dir = os.path.dirname(lib_dir)
                        output_base_dir = os.path.join(parent_dir, "data", "output")
                        external_dir = os.path.join(output_base_dir, f"result_{ex_name}")
                    
                    os.makedirs(external_dir, exist_ok=True)
                    
                    # ファイル名を生成（学生名を含む）
                    clean_file_name = file_name.removesuffix('.o')
                    
                    # stdinファイルに書き出し
                    if len(stdin) > 500:  # 500バイト以上の場合は外部ファイルに保存
                        # ex06-linear, ex06-binaryの場合は固定のshaks12.txtを使用
                        if ex_name in ["ex06-linear", "ex06-binary"]:
                            stdin_value = "@file:shaks12.txt"
                        else:
                            stdin_file_path = os.path.join(external_dir, f"{clean_file_name}_case{i+1:02d}_stdin.txt")
                            with open(stdin_file_path, 'w', encoding='utf-8') as f:
                                f.write(stdin)
                            stdin_value = f"@file:{stdin_file_path}"
                    
                    # stdoutファイルに書き出し
                    if len(stdout_output) > 500:  # 500バイト以上の場合は外部ファイルに保存
                        stdout_file_path = os.path.join(external_dir, f"{clean_file_name}_case{i+1:02d}_stdout.txt")
                        with open(stdout_file_path, 'w', encoding='utf-8') as f:
                            f.write(stdout_output)
                        stdout_value = f"@file:{stdout_file_path}"
                
                stdin_stdout_cases.append({
                    "stdin": stdin_value,
                    "stdout": stdout_value,
                    "stdout_lines_count": len(stdout_output.splitlines()),
                    "execution_status": execution_status,
                })

            stdout_log.append({
                "dir_path": "/".join(dir_path.split("/")[:-1]),
                "file_name": file_name.removesuffix('.o'),
                "stdin_stdout_cases": stdin_stdout_cases,
            })
    return stdout_log

import os

def replace_whitespace_in_filenames(target_dir):
    for dirpath, dirnames, filenames in os.walk(target_dir):
        for filename in filenames:
            # 空白が含まれているか確認（全角・半角）
            if " " in filename or "　" in filename:
                new_filename = filename.replace(" ", "_").replace("　", "_")
                old_path = os.path.join(dirpath, filename)
                new_path = os.path.join(dirpath, new_filename)
                
                # 重複チェック
                if not os.path.exists(new_path):
                    os.rename(old_path, new_path)
                    print(f"✅ Renamed: {filename} → {new_filename}")
                else:
                    print(f"⚠️  Skipped (already exists): {new_filename}")


def print_colored_text(text, color_rgb):
    r, g, b = color_rgb
    print(f"\033[38;2;{r};{g};{b}m{text}\033[0m", end='')
    
def count_keyword_in_report_files(chap_num, keyword, count_threshold, test_dir=None, dir_path=None):
    """ 指定された章のレポートファイルでキーワードの出現回数を数え、count_threshold以下のファイルのみ表示する関数

    引数:
        chap_num: 回数（例: 05）
        keyword: 検索するキーワード
        count_threshold: 表示する出現回数の上限
        test_dir: テスト用ディレクトリ（省略可）
        dir_path: ベースディレクトリパス（省略時はconfig.pyから自動取得）
    """
    if dir_path is None:
        dir_path = get_base_dir()
    report_dir_path = test_dir if test_dir else f'{dir_path}/chap{chap_num}/program/report'
    
    if not os.path.exists(report_dir_path):
        print(f"エラー: レポートディレクトリが存在しません: {report_dir_path}")
        return
    
    results = []
    text_files_processed = 0
    
    for filename in os.listdir(report_dir_path):
        file_path = os.path.join(report_dir_path, filename)
        
        # ディレクトリをスキップ
        if os.path.isdir(file_path):
            continue
        
        # サポートされていないバイナリファイルをスキップ（PDFは処理対象）
        if filename.lower().endswith(('.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx', '.jpg', '.jpeg', '.png', '.gif', '.bmp')):
            continue
            
        try:
            # PDFファイルの場合
            if filename.lower().endswith('.pdf'):
                try:
                    from PyPDF2 import PdfReader
                    reader = PdfReader(file_path)
                    content = ""
                    for page in reader.pages:
                        content += page.extract_text() + "\n"
                    
                    count = content.count(keyword)
                    text_files_processed += 1
                    
                    if count <= count_threshold:
                        results.append({
                            'file_name': filename,
                            'file_path': file_path,
                            'count': count
                        })
                except Exception as e:
                    print(f"PDF読み込みエラー ({filename}): {e}")
            else:
                # テキストファイルの場合
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    count = content.count(keyword)
                    text_files_processed += 1
                    
                    if count <= count_threshold:
                        results.append({
                            'file_name': filename,
                            'file_path': file_path,
                            'count': count
                        })
                    
        except UnicodeDecodeError:
            try:
                # UTF-8で読み込めない場合はShift-JISを試す
                with open(file_path, 'r', encoding='shift-jis') as f:
                    content = f.read()
                    count = content.count(keyword)
                    text_files_processed += 1
                    
                    if count <= count_threshold:
                        results.append({
                            'file_name': filename,
                            'file_path': file_path,
                            'count': count
                        })
            except Exception as e:
                print(f"ファイル読み込みエラー ({filename}): {e}")
                
        except Exception as e:
            print(f"ファイル処理エラー ({filename}): {e}")
    
    # 結果を出力
    if text_files_processed > 0:
        print(f"\n処理されたファイル数: {text_files_processed}（PDF・テキストファイル含む）")
    else:
        print(f"\n注意: 処理可能なファイルが見つかりませんでした。")
    
    if results:
        print(f"\nキーワード '{keyword}' の出現回数が{count_threshold}以下のファイル:")
        print("-" * 60)
        for result in results:
            print(f"{result['count']}回: {result['file_path']}")
    else:
        print(f"\nキーワード '{keyword}' の出現回数が{count_threshold}以下のファイルはありませんでした。")
    
    return results

def count_keyword_flexible(content, keyword):
    """
    キーワードの柔軟なカウント（全角・半角、スペース対応）

    引数:
        content: 検索対象のテキスト
        keyword: キーワード（例: "考察", "課題1"）

    戻り値:
        int: 出現回数
    """
    # "課題1"〜"課題9"のパターン
    if keyword.startswith("課題") and len(keyword) == 3:
        digit = keyword[2]  # "1"〜"9"
        # 全角数字に変換
        full_width_digit = chr(ord(digit) - ord('0') + ord('０'))

        # 正規表現パターン: "課題[\s　]*[1１]" のように半角・全角数字、スペースあり/なし
        pattern = f'課題[\s　]*[{digit}{full_width_digit}]'
        matches = re.findall(pattern, content)
        return len(matches)
    else:
        # "考察"などの通常のキーワード
        return content.count(keyword)

def extract_consideration_by_task(content, task_num):
    """
    レポートから特定の課題の考察テキストを抽出する

    引数:
        content: レポート全文のテキスト
        task_num: 課題番号（1〜9）

    戻り値:
        str: 考察テキスト（見つからない場合は空文字列）
    """
    # 課題番号の全角・半角、スペース対応パターン
    full_width_num = chr(ord(str(task_num)) - ord('0') + ord('０'))
    task_pattern = f'課題[\s　]*[{task_num}{full_width_num}]'

    # 課題セクションを探す
    task_match = re.search(task_pattern, content, re.IGNORECASE)
    if not task_match:
        return ""

    # 課題開始位置から後のテキストを取得
    task_start = task_match.start()
    after_task = content[task_start:]

    # 次の課題の位置を探す（課題1〜9）
    # 注意: 文中の「課題X」（例: 「課題4のプログラムが...」）を除外するため、
    # 行頭または番号付きセクション（X.X 課題Y）のみを探す
    next_task_pattern = r'(?:^|\n)[\s　]*(?:\d+\.)?[\s　]*課題[\s　]*[1-9１-９]'
    next_task_matches = list(re.finditer(next_task_pattern, after_task, re.MULTILINE))

    # 最初のマッチ（自分自身）を除いて、次の課題（自分より大きい番号）を探す
    next_task_pos = None
    for match in next_task_matches[1:]:  # 最初のマッチ（自分自身）をスキップ
        # マッチした課題番号を取得
        matched_num_str = re.search(r'課題[\s　]*([1-9１-９])', match.group())
        if matched_num_str:
            matched_num = matched_num_str.group(1)
            # 全角数字を半角に変換
            if matched_num in '１２３４５６７８９':
                matched_num = str(ord(matched_num) - ord('１') + 1)
            else:
                matched_num = matched_num

            # 自分の番号より大きい、または等しい次の課題を見つけた場合
            if int(matched_num) > task_num or (int(matched_num) == task_num + 1):
                next_task_pos = match.start()
                break

    if next_task_pos is not None:
        task_section = after_task[:next_task_pos]
    else:
        # 次の課題がない場合は、残り全部
        task_section = after_task

    # 課題5（フィボナッチ数列の再帰が遅い理由）専用の特別処理
    if task_num == 5:
        # 課題5では「考察」見出しがなく、直接理由が説明されることが多い
        # より広範囲で「課題4」や「遅くなる理由」を探す

        # まず「課題4のプログラムが遅くなる理由」や類似のパターンを探す
        reason_patterns = [
            r'課題[\s　]*[4４][のプログラム]*.*遅[いくなる].*理由',
            r'遅くなる理由',
            r'なぜ遅[いくなる]',
        ]

        for reason_pattern in reason_patterns:
            reason_match = re.search(reason_pattern, task_section, re.IGNORECASE | re.DOTALL)
            if reason_match:
                # マッチの終了位置から説明文を抽出
                reason_end = reason_match.end()
                # マッチ後の改行と空白をスキップ
                remaining_text = task_section[reason_end:]
                start_of_explanation = len(remaining_text) - len(remaining_text.lstrip('\n \u3000'))
                after_reason = remaining_text[start_of_explanation:]

                # プログラムコード開始位置を探す
                code_patterns = [
                    r'(?:^|\n)[\s　]*プログラム[\s　]*(?:\n|$)',
                    r'(?:^|\n)[\s　]*#include',
                    r'(?:^|\n)[\s　]*\d+\.[\s　]+#',
                    r'(?:^|\n)[\s　]*int\s+\w+\s*\(',
                ]

                code_start_pos = len(after_reason)  # デフォルトは最後まで
                for code_pattern in code_patterns:
                    code_match = re.search(code_pattern, after_reason, re.MULTILINE)
                    if code_match:
                        code_start_pos = min(code_start_pos, code_match.start())

                # 説明文を抽出
                explanation_text = after_reason[:code_start_pos].strip()

                # 説明文が十分な長さであればそれを返す
                if len(explanation_text) >= 80:
                    return explanation_text

    # 「考察」を探す（複数パターンを優先度順に試す）
    # 注意: 「テストと考察」「実行結果と考察」のような複合見出しは除外する
    # パターン1: 単独の「考察」見出し（行頭、番号なし、「と」の直後でない）
    # パターン2: 番号付きだが単独の「考察」見出し（「1.3 考察」など）
    # パターン3: 柔軟なパターン（最後の手段）
    consideration_patterns = [
        # 優先度1: 行頭の単独「考察」（「と考察」を除外）
        r'(?:^|\n)(?!.*と)[\s　]*考察[\s　]*[：:]*[\s　]*(?=\n)',
        # 優先度2: 「実行結果」の後の「考察」見出し
        r'実行結果[^\n]*\n[^\n]*\n[\s　]*考察[\s　]*[：:]*[\s　]*',
        # 優先度3: 単独行の「考察」（前後が改行）
        r'(?:^|\n)[\s　]*考察[\s　]*[：:]*[\s　]*(?:\n|$)',
        # 優先度4: 番号付き単独「考察」（「と考察」でないこと）
        r'(?:^|\n)[\s　]*\d+\.?\d*[\s　]+(?!.*と)考察[\s　]*[：:]*[\s　]*',
        # 優先度5: 柔軟なパターン（「考」を含む）
        r'(?:^|\n)[\s　]*考[察案]?[\s　]*[：:]*[\s　]*',
    ]

    consideration_match = None
    for pattern in consideration_patterns:
        # すべてのマッチを探して、「と考察」「および考察」などの複合語を除外
        matches = list(re.finditer(pattern, task_section, re.IGNORECASE | re.MULTILINE))
        for match in matches:
            # マッチした部分の前10文字をチェック
            match_start = match.start()
            before_text = task_section[max(0, match_start-10):match_start]
            # 「と」「および」「や」の直後でないことを確認
            if not re.search(r'[とおよびや][\s　]*$', before_text):
                consideration_match = match
                break
        if consideration_match:
            break

    if consideration_match:
        # 「考察」キーワードがある場合
        consideration_start = consideration_match.end()
        after_consideration = task_section[consideration_start:]

        # 「考察」の後が空（見出しのみ）かチェック
        # 改行のみまたは空白のみの場合は、見出しとみなして実行結果の後を探す
        first_content = after_consideration.lstrip()
        if not first_content or len(first_content) < 10:
            # 考察が見出しのみの場合は、下記の「実行結果」チェックに進む
            consideration_match = None

    if not consideration_match:
        # 「考察」キーワードがない場合は、「実行結果」の後を探す
        result_match = re.search(r'実行結果[\s　]*', task_section, re.IGNORECASE)

        if result_match:
            # 「実行結果」がある場合、その後から考察を探す
            after_result = task_section[result_match.end():]
            after_consideration = after_result
        else:
            # 「考察」も「実行結果」もない場合
            # 課題番号の直後が考察かもしれないが、最初に「内容」「目的」などがあるかチェック
            first_newline = task_section.find('\n')
            if first_newline == -1:
                return ""

            # 課題番号の直後のテキスト
            after_task_title = task_section[first_newline+1:].lstrip()

            # 最初の行で「内容」「目的」「説明」などで始まるか確認
            # ただし、「X.X」のような番号付き見出しは除外
            first_line = after_task_title.split('\n')[0] if after_task_title else ""

            # セクション番号（X.X、X.X.X）で始まる場合は見出しとみなす
            is_numbered_heading = re.match(r'^[\d\.]+\s+', first_line)

            if not is_numbered_heading and re.match(r'^(課題)*内容|^目的|^説明|^コードの内容', first_line, re.IGNORECASE):
                # 番号なしで説明セクションで始まる場合は、考察なしとする
                return ""
            else:
                # 番号付き見出しか、説明セクションでない場合は、課題番号直後を考察とみなす
                after_consideration = after_task_title

    # 次のセクション（「課題」「内容」「コードの内容」など）までを考察とする
    # ただし、見出し形式（行頭または番号付き）のみを検出し、文中の単語は無視する
    # 「課題X」のような番号付きまたは行頭の「課題」、「まとめ」などの見出しを検出
    # 単独の数字見出し（「3.」など）も検出
    section_keywords = r'(^課題[\s　]*[0-9０-９]|^まとめ|^[\d\.]+[\s　]+[^\n]*の内容|^[\d\.]+[\s　]+内容|^実行結果|^[\d\.]+[\s　]+プログラム|^\d+\.\d+[\s　]+考察|^\d+\.[\s　]*$)'
    next_section_match = re.search(section_keywords, after_consideration, re.MULTILINE)

    if next_section_match:
        consideration_text = after_consideration[:next_section_match.start()]
    else:
        # 次のセクションがない場合、段落の終わりまで（2つ以上の連続改行まで）
        # ただし、考察が長い場合は全体を取得する
        paragraph_end = re.search(r'\n\s*\n\s*\n', after_consideration)
        if paragraph_end:
            # 段落区切りがある場合でも、その後に考察が続いている可能性があるため
            # 段落区切りの後も少し確認する
            first_part = after_consideration[:paragraph_end.end()]
            remaining = after_consideration[paragraph_end.end():].lstrip()

            # 残りの部分が新しいセクションで始まっていない場合は、考察の続きとみなす
            if remaining and not re.match(r'^(課題|まとめ|実行結果|プログラム|コード)', remaining):
                consideration_text = after_consideration
            else:
                consideration_text = first_part
        else:
            consideration_text = after_consideration

    # クリーンアップ：先頭・末尾の空白を削除、複数の改行を整理
    consideration_text = consideration_text.strip()
    consideration_text = re.sub(r'\n\s*\n', '\n', consideration_text)

    # 抽出結果が短すぎる場合（20文字未満）は、正確に抽出できなかったとみなす
    if len(consideration_text) < 20:
        return ""

    return consideration_text

def analyze_report_quantitative(chap_num, dir_path=None):
    """
    レポートファイルの定量的分析を実行し、JSON形式で保存する関数

    分析項目:
    - ページ数
    - "考察"の出現回数
    - "課題1"〜"課題9"の出現回数（全角・半角数字、スペースあり/なし対応）

    引数:
        chap_num: 回数（例: "05"）
        dir_path: ベースディレクトリパス（省略時はconfig.pyから自動取得）

    戻り値:
        str: 保存されたJSONファイルのパス
    """
    if dir_path is None:
        dir_path = get_base_dir()
    report_dir_path = f'{dir_path}/chap{chap_num}/program/report'
    output_dir_path = f'{dir_path}/chap{chap_num}/data/output'
    output_file_path = f'{output_dir_path}/report_analysis_chap{chap_num}.json'

    if not os.path.exists(report_dir_path):
        print(f"エラー: レポートディレクトリが存在しません: {report_dir_path}")
        return None

    # 出力ディレクトリを作成
    os.makedirs(output_dir_path, exist_ok=True)

    results = []

    # ファイルリストを取得して総数を表示
    file_list = sorted(os.listdir(report_dir_path))
    total_files = len(file_list)
    print(f"📂 レポート分析を開始します... 全{total_files}ファイル")

    for idx, filename in enumerate(file_list, 1):
        file_path = os.path.join(report_dir_path, filename)

        # ディレクトリをスキップ
        if os.path.isdir(file_path):
            continue

        # サポートされていないバイナリファイルをスキップ
        if filename.lower().endswith(('.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx',
                                       '.jpg', '.jpeg', '.png', '.gif', '.bmp')):
            continue

        # ファイル名から拡張子を除去
        file_name_without_ext = os.path.splitext(filename)[0]

        analysis_data = {
            'dir_path': report_dir_path,
            'file_name': file_name_without_ext,
            'full_file_name': filename,
            'file_path': file_path,
            'page_count': 0,
            'keyword_counts': {
                '考察': 0,
                '考': 0,
                '入': 0,
                '出': 0,
                '試': 0,
                'テスト': 0,
                '結果': 0,
                '説明': 0,
                '課題': 0,
                '課題1': 0,
                '課題2': 0,
                '課題3': 0,
                '課題4': 0,
                '課題5': 0,
                '課題6': 0,
                '課題7': 0,
                '課題8': 0,
                '課題9': 0
            },
            'considerations': {
                '課題1': '',
                '課題2': '',
                '課題3': '',
                '課題4': '',
                '課題5': '',
                '課題6': '',
                '課題7': '',
                '課題8': '',
                '課題9': ''
            }
        }

        try:
            # PDFファイルの場合
            if filename.lower().endswith('.pdf'):
                try:
                    from PyPDF2 import PdfReader
                    reader = PdfReader(file_path)
                    analysis_data['page_count'] = len(reader.pages)

                    # 全ページのテキストを抽出
                    content = ""
                    for page in reader.pages:
                        content += page.extract_text() + "\n"

                    # キーワード出現回数をカウント（全角・半角、スペース対応）
                    for keyword in analysis_data['keyword_counts'].keys():
                        analysis_data['keyword_counts'][keyword] = count_keyword_flexible(content, keyword)

                    # 各課題の考察テキストを抽出
                    for task_num in range(1, 10):
                        consideration_text = extract_consideration_by_task(content, task_num)
                        analysis_data['considerations'][f'課題{task_num}'] = consideration_text

                except Exception as e:
                    print(f"PDF読み込みエラー ({filename}): {e}")
                    analysis_data['error'] = str(e)

            # テキストファイルの場合
            else:
                try:
                    # UTF-8で読み込み
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()

                        # ページ数は推定（1ページ約2000文字と仮定）
                        analysis_data['page_count'] = max(1, len(content) // 2000)

                        # キーワード出現回数をカウント（全角・半角、スペース対応）
                        for keyword in analysis_data['keyword_counts'].keys():
                            analysis_data['keyword_counts'][keyword] = count_keyword_flexible(content, keyword)

                        # 各課題の考察テキストを抽出
                        for task_num in range(1, 10):
                            consideration_text = extract_consideration_by_task(content, task_num)
                            analysis_data['considerations'][f'課題{task_num}'] = consideration_text

                except UnicodeDecodeError:
                    # UTF-8で読み込めない場合はShift-JISを試す
                    try:
                        with open(file_path, 'r', encoding='shift-jis') as f:
                            content = f.read()
                            analysis_data['page_count'] = max(1, len(content) // 2000)

                            # キーワード出現回数をカウント（全角・半角、スペース対応）
                            for keyword in analysis_data['keyword_counts'].keys():
                                analysis_data['keyword_counts'][keyword] = count_keyword_flexible(content, keyword)

                            # 各課題の考察テキストを抽出
                            for task_num in range(1, 10):
                                consideration_text = extract_consideration_by_task(content, task_num)
                                analysis_data['considerations'][f'課題{task_num}'] = consideration_text

                    except Exception as e:
                        print(f"ファイル読み込みエラー ({filename}): {e}")
                        analysis_data['error'] = str(e)

        except Exception as e:
            print(f"ファイル処理エラー ({filename}): {e}")
            analysis_data['error'] = str(e)

        results.append(analysis_data)

        # 進行状況を表示
        print(f"[{idx}/{total_files}] {filename} の読み込みが完了しました")

    # JSONファイルとして保存
    with open(output_file_path, 'w', encoding='utf-8') as f:
        json.dump({
            'metadata': {
                'chapter': chap_num,
                'total_files': len(results),
                'analysis_date': datetime.datetime.now().isoformat()
            },
            'reports': results
        }, f, ensure_ascii=False, indent=2)

    print(f"✅ レポート分析結果を保存しました: {output_file_path}")
    print(f"📊 分析ファイル数: {len(results)}")

    # 統計情報を表示
    total_pages = sum(r['page_count'] for r in results if 'error' not in r)
    avg_pages = total_pages / len(results) if results else 0
    print(f"📄 総ページ数: {total_pages}, 平均ページ数: {avg_pages:.1f}")

    # "考察"の統計
    consideration_counts = [r['keyword_counts']['考察'] for r in results if 'error' not in r]
    if consideration_counts:
        avg_consideration = sum(consideration_counts) / len(consideration_counts)
        print(f"💭 「考察」平均出現回数: {avg_consideration:.1f}")

    return output_file_path

def print_consideration_count(chap_num, count_threshold=None, dir_path=None):
    """
    レポート内の考察回数を表示する関数

    引数:
        chap_num: 章番号（例: "05"）
        count_threshold: 考察回数の閾値（この値未満のみ表示、Noneの場合は全員表示）
        dir_path: ベースディレクトリパス（省略時はconfig.pyから自動取得）
    """
    if dir_path is None:
        dir_path = get_base_dir()
    # report_analysis_chap{XX}.jsonファイルのパスを生成
    input_file_path = f'{dir_path}/chap{chap_num}/data/output/report_analysis_chap{chap_num}.json'

    # JSONファイルが存在しない場合はエラーメッセージを表示
    if not os.path.exists(input_file_path):
        print(f"エラー: レポート分析ファイルが存在しません: {input_file_path}")
        print(f"先に IS_ANALYZE_REPORT = True を設定して analyze_report_quantitative() を実行してください。")
        return

    # JSONファイルを読み込む（メッセージ非表示版）
    try:
        with open(input_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"エラー: JSONファイルの読み込みに失敗しました: {e}")
        return

    # ヘッダーを表示
    print(f"\n{'='*80}")
    if count_threshold is not None:
        print(f"考察回数が{count_threshold}回未満の学生一覧（章: {chap_num}）")
    else:
        print(f"全学生の考察回数一覧（章: {chap_num}）")
    print(f"{'='*80}\n")

    # 考察回数でソートするためのリストを作成
    consideration_data = []

    for report in data.get('reports', []):
        file_name = report.get('file_name', '不明')
        keyword_counts = report.get('keyword_counts', {})
        consideration_count = keyword_counts.get('考察', 0)

        # 閾値が指定されている場合はフィルタリング
        if count_threshold is None or consideration_count < count_threshold:
            consideration_data.append({
                'file_name': file_name,
                'count': consideration_count
            })

    # 考察回数でソート（昇順）
    consideration_data.sort(key=lambda x: x['count'])

    # 結果を表示
    if consideration_data:
        print(f"{'考察回数':<10} {'氏名'}")
        print(f"{'-'*80}")
        for item in consideration_data:
            print(f"{item['count']:>8}回  {item['file_name']}")

        # 統計情報を表示
        print(f"\n{'='*80}")
        print(f"統計情報:")
        print(f"  表示された学生数: {len(consideration_data)}名")
        if consideration_data:
            total = sum(item['count'] for item in consideration_data)
            avg = total / len(consideration_data)
            min_count = consideration_data[0]['count']
            max_count = consideration_data[-1]['count']
            print(f"  平均考察回数: {avg:.2f}回")
            print(f"  最小値: {min_count}回")
            print(f"  最大値: {max_count}回")
        print(f"{'='*80}\n")
    else:
        if count_threshold is not None:
            print(f"考察回数が{count_threshold}回未満の学生はいませんでした。")
        else:
            print(f"データが見つかりませんでした。")
        print(f"{'='*80}\n")


def print_consideration_by_task(chap_num, task_num, dir_path=None):
    """
    指定された課題の考察だけを表示する関数（設定ファイルでカスタマイズ可能）

    引数:
        chap_num: 章番号（例: "05"）
        task_num: 課題番号（1〜9）または課題番号のリスト（例: [1, 2, 5]）
        dir_path: ベースディレクトリパス（省略時はconfig.pyから自動取得）
    """
    if dir_path is None:
        dir_path = get_base_dir()
    from .config import (
        IS_PRINT_CONSIDERATION_COUNT,
        CONSIDERATION_COUNT_THRESHOLD,
        IS_SHOW_EMPTY_CONSIDERATION,
        MAX_CONSIDERATION_LENGTH,
        MIN_CONSIDERATION_LENGTH,
        CONSIDERATION_DISPLAY_FORMAT,
        STUDENT_NAME_FORMAT,
        IS_USE_COLOR,
        IS_SAVE_CONSIDERATION_TO_FILE,
        CONSIDERATION_OUTPUT_FILE,
        CONSIDERATION_SEPARATOR,
        IS_SHOW_HEADER_FOOTER
    )

    # report_analysis_chap{XX}.jsonファイルのパスを生成
    input_file_path = f'{dir_path}/chap{chap_num}/data/output/report_analysis_chap{chap_num}.json'

    # JSONファイルが存在しない場合はエラーメッセージを表示
    if not os.path.exists(input_file_path):
        print(f"エラー: レポート分析ファイルが存在しません: {input_file_path}")
        print(f"先に IS_ANALYZE_REPORT = True を設定して analyze_report_quantitative() を実行してください。")
        return

    # JSONファイルを読み込む（メッセージ非表示版）
    try:
        with open(input_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"エラー: JSONファイルの読み込みに失敗しました: {e}")
        return

    # task_numがリストかどうかをチェック
    if isinstance(task_num, list):
        task_nums = task_num
    else:
        task_nums = [task_num]

    # 出力内容を蓄積するバッファ（ファイル保存用）
    output_buffer = []

    def add_output(text):
        """出力とバッファへの追加を同時に行う"""
        print(text)
        output_buffer.append(text)

    def format_student_name(file_name):
        """学生名を指定されたフォーマットで整形"""
        if STUDENT_NAME_FORMAT == "full":
            return file_name
        elif STUDENT_NAME_FORMAT == "number":
            # 学籍番号を抽出（例: 157R247082）
            match = re.search(r'_(\d{3}R\d{6})_', file_name)
            return match.group(1) if match else file_name
        else:  # "short"
            # カタカナ名を抽出（例: アズマ_ダイナ）
            parts = file_name.split('_')
            if len(parts) >= 6:
                return f"{parts[4]}_{parts[5]}"
            return file_name

    def colorize(text, color_code):
        """カラー表示が有効な場合のみ色を適用"""
        if IS_USE_COLOR:
            return f"\033[{color_code}m{text}\033[0m"
        return text

    # 各課題番号について処理
    for task_num_single in task_nums:
        task_key = f'課題{task_num_single}'

        # ヘッダーを表示
        if IS_SHOW_HEADER_FOOTER:
            add_output(f"\n{CONSIDERATION_SEPARATOR}")
            add_output(f"課題{task_num_single}の考察一覧（章: {chap_num}）")
            add_output(CONSIDERATION_SEPARATOR + "\n")

        # 考察が存在する学生の数をカウント
        count_with_consideration = 0
        count_without_consideration = 0

        # 考察データを収集
        consideration_items = []

        for report in data.get('reports', []):
            file_name = report.get('file_name', '不明')
            considerations = report.get('considerations', {})
            consideration_text = considerations.get(task_key, '')
            keyword_counts = report.get('keyword_counts', {})
            total_consideration_count = keyword_counts.get('考察', 0)

            # 最小文字数フィルター（空白を除いた文字数）
            consideration_length = len(consideration_text.strip())
            is_valid_consideration = consideration_length >= MIN_CONSIDERATION_LENGTH

            # 考察回数の閾値フィルター
            if IS_PRINT_CONSIDERATION_COUNT and CONSIDERATION_COUNT_THRESHOLD is not None:
                if total_consideration_count >= CONSIDERATION_COUNT_THRESHOLD:
                    continue

            # 考察が有効かどうかを判定
            if is_valid_consideration and consideration_text.strip():
                # 最大文字数制限
                display_text = consideration_text.strip()
                is_truncated = False
                if MAX_CONSIDERATION_LENGTH is not None and len(display_text) > MAX_CONSIDERATION_LENGTH:
                    display_text = display_text[:MAX_CONSIDERATION_LENGTH] + "..."
                    is_truncated = True

                consideration_items.append({
                    'file_name': file_name,
                    'text': display_text,
                    'length': consideration_length,
                    'total_count': total_consideration_count,
                    'is_truncated': is_truncated
                })
                count_with_consideration += 1
            else:
                count_without_consideration += 1
                if IS_SHOW_EMPTY_CONSIDERATION:
                    consideration_items.append({
                        'file_name': file_name,
                        'text': '',
                        'length': 0,
                        'total_count': total_consideration_count,
                        'is_truncated': False
                    })

        # 表示フォーマットに応じて出力
        if CONSIDERATION_DISPLAY_FORMAT == "csv":
            # CSV形式
            add_output("学生名,課題番号,文字数,考察")
            for item in consideration_items:
                student_name = format_student_name(item['file_name'])
                text_escaped = item['text'].replace('\n', '\\n').replace(',', '，')
                add_output(f"{student_name},{task_num_single},{item['length']},{text_escaped}")

        elif CONSIDERATION_DISPLAY_FORMAT == "simple":
            # シンプル表示（学生名のみ）
            for item in consideration_items:
                student_name = format_student_name(item['file_name'])
                if item['text']:
                    add_output(colorize(f"✓ {student_name}", "32"))  # 緑色
                else:
                    add_output(colorize(f"✗ {student_name} (考察なし)", "90"))  # グレー

        elif CONSIDERATION_DISPLAY_FORMAT == "summary":
            # 要約表示（学生名 + 文字数 + 冒頭）
            for item in consideration_items:
                student_name = format_student_name(item['file_name'])
                if item['text']:
                    preview = item['text'][:50].replace('\n', ' ') + "..." if len(item['text']) > 50 else item['text'].replace('\n', ' ')
                    count_info = f"(考察回数: {item['total_count']}回)" if IS_PRINT_CONSIDERATION_COUNT else ""
                    add_output(colorize(f"【{student_name}】", "36") + f" {item['length']}文字 {count_info}")
                    add_output(f"  {preview}\n")
                else:
                    add_output(colorize(f"【{student_name}】", "90") + " (考察なし)\n")

        else:  # "detailed"（デフォルト）
            # 詳細表示（学生名 + 考察全文）
            for item in consideration_items:
                student_name = format_student_name(item['file_name'])
                if item['text']:
                    header = f"【{student_name}】"
                    if IS_PRINT_CONSIDERATION_COUNT:
                        header += f" (考察回数: {item['total_count']}回, 文字数: {item['length']})"
                    add_output(colorize(header, "36"))  # シアン色
                    add_output(f"{item['text']}")
                    if item['is_truncated']:
                        add_output(colorize("  [... 省略されました]", "33"))  # 黄色
                    add_output(f"\n{'-'*80}\n")
                else:
                    add_output(colorize(f"【{student_name}】", "90") + " (考察なし)\n")

        # 集計結果を表示
        if IS_SHOW_HEADER_FOOTER:
            add_output(CONSIDERATION_SEPARATOR)
            add_output("集計結果:")
            add_output(f"  考察あり: {colorize(str(count_with_consideration), '32')}名")
            add_output(f"  考察なし: {colorize(str(count_without_consideration), '90')}名")
            add_output(f"  合計: {count_with_consideration + count_without_consideration}名")
            if CONSIDERATION_COUNT_THRESHOLD is not None:
                add_output(f"  (考察回数 {CONSIDERATION_COUNT_THRESHOLD}回未満のみ表示)")
            add_output(CONSIDERATION_SEPARATOR + "\n")

    # ファイル保存
    if IS_SAVE_CONSIDERATION_TO_FILE:
        # 出力ファイル名を決定
        if CONSIDERATION_OUTPUT_FILE is not None:
            output_file = CONSIDERATION_OUTPUT_FILE
        else:
            # 自動生成
            task_nums_str = '_'.join(map(str, task_nums))
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"consideration_chap{chap_num}_task{task_nums_str}_{timestamp}.txt"

        # ファイルに書き込み
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                # ANSI色コードを除去してファイルに保存
                for line in output_buffer:
                    # ANSI色コードを削除
                    clean_line = re.sub(r'\033\[\d+m', '', line)
                    f.write(clean_line + '\n')
            print(colorize(f"\n📝 考察表示結果をファイルに保存しました: {output_file}", "32"))
        except Exception as e:
            print(colorize(f"\n⚠️  ファイル保存エラー: {e}", "31"))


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


def export_report_data_to_excel(chap_num, output_file=None, use_template=True, template_path=None, dir_path=None):
    """
    レポート分析データをExcelファイルに出力する関数（出席番号順）

    引数:
        chap_num: 章番号（例: "05"）
        output_file: 出力ファイル名（Noneの場合は自動生成）
        use_template: テンプレート名簿を使用するか（デフォルト: True）
        template_path: テンプレートファイルのパス（Noneの場合は自動生成）
        dir_path: ベースディレクトリパス（省略時はconfig.pyから自動取得）

    戻り値:
        str: 出力されたExcelファイルのパス
    """
    if dir_path is None:
        dir_path = get_base_dir()
    import openpyxl
    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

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
            print(f"📊 名簿: {len(students_data)}名 (提出: {sum(1 for s in students_data if s['submitted'])}名, 未提出: {sum(1 for s in students_data if not s['submitted'])}名)")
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
    from openpyxl.worksheet.table import Table, TableStyleInfo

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


# def export_report_data_to_csv(chap_num, output_file=None):
#     """
#     レポート分析データをCSVファイルに出力する関数（出席番号順）
#
#     引数:
#         chap_num: 章番号（例: "05"）
#         output_file: 出力ファイル名（Noneの場合は自動生成）
#
#     戻り値:
#         str: 出力されたCSVファイルのパス
#     """
#     import csv
#
#     # report_analysis_chap{XX}.jsonファイルのパスを生成
#     input_file_path = f'src/scoring_2025b/chap{chap_num}/data/output/report_analysis_chap{chap_num}.json'
#
#     # JSONファイルが存在しない場合はエラーメッセージを表示
#     if not os.path.exists(input_file_path):
#         print(f"エラー: レポート分析ファイルが存在しません: {input_file_path}")
#         print(f"先に IS_ANALYZE_REPORT = True を設定して analyze_report_quantitative() を実行してください。")
#         return None
#
#     # JSONファイルを読み込む
#     try:
#         with open(input_file_path, 'r', encoding='utf-8') as f:
#             data = json.load(f)
#     except Exception as e:
#         print(f"エラー: JSONファイルの読み込みに失敗しました: {e}")
#         return None
#
#     # 出力ファイル名を決定
#     if output_file is None:
#         timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
#         output_file = f"report_data_chap{chap_num}_{timestamp}.csv"
#
#     # ファイル名から情報を抽出してソート用のデータを作成
#     students_data = []
#
#     for report in data.get('reports', []):
#         file_name = report.get('file_name', '不明')
#
#         # ファイル名から情報を抽出
#         # 例: 理工_2_15_002_157R247082_アズマ_ダイナ_1_...
#         parts = file_name.split('_')
#
#         if len(parts) >= 6:
#             try:
#                 grade = parts[1]  # 2
#                 class_num = parts[2]  # 15
#                 attendance_num = parts[3]  # 002
#                 student_id = parts[4]  # 157R247082
#                 family_name = parts[5]  # アズマ
#                 given_name = parts[6] if len(parts) > 6 else ""  # ダイナ
#
#                 # 出席番号を整数に変換してソート用に使用
#                 attendance_int = int(attendance_num)
#             except (ValueError, IndexError):
#                 # パースに失敗した場合はデフォルト値を使用
#                 grade = "不明"
#                 class_num = "不明"
#                 attendance_num = "999"
#                 attendance_int = 999
#                 student_id = "不明"
#                 family_name = "不明"
#                 given_name = ""
#         else:
#             # ファイル名のフォーマットが異なる場合
#             grade = "不明"
#             class_num = "不明"
#             attendance_num = "999"
#             attendance_int = 999
#             student_id = "不明"
#             family_name = file_name
#             given_name = ""
#
#         # 各種データを取得
#         page_count = report.get('page_count', 0)
#         keyword_counts = report.get('keyword_counts', {})
#
#         # 各キーワードの出現回数を取得
#         consideration_count = keyword_counts.get('考察', 0)
#         kou_count = keyword_counts.get('考', 0)
#         test_count = keyword_counts.get('テスト', 0)
#         result_count = keyword_counts.get('結果', 0)
#         explanation_count = keyword_counts.get('説明', 0)
#         task_count = keyword_counts.get('課題', 0)
#
#         considerations = report.get('considerations', {})
#
#         # 課題1〜9の考察文字数を取得
#         task_consideration_lengths = []
#         for i in range(1, 10):
#             task_key = f'課題{i}'
#             consideration_text = considerations.get(task_key, '')
#             length = len(consideration_text.strip())
#             task_consideration_lengths.append(length)
#
#         # 氏名を結合
#         full_name = family_name
#         if given_name:
#             full_name += f"_{given_name}"
#
#         # 合計考察文字数を計算
#         total_consideration_length = sum(task_consideration_lengths)
#
#         students_data.append({
#             'attendance_int': attendance_int,
#             'attendance_num': attendance_num,
#             'class_num': class_num,
#             'student_id': student_id,
#             'full_name': full_name,
#             'page_count': page_count,
#             'consideration_count': consideration_count,
#             'kou_count': kou_count,
#             'test_count': test_count,
#             'result_count': result_count,
#             'explanation_count': explanation_count,
#             'task_count': task_count,
#             'task_lengths': task_consideration_lengths,
#             'total_consideration_length': total_consideration_length,
#             'file_name': file_name
#         })
#
#     # 出席番号でソート
#     students_data.sort(key=lambda x: (x['class_num'], x['attendance_int']))
#
#     # CSVファイルに書き込み
#     try:
#         with open(output_file, 'w', encoding='utf-8-sig', newline='') as f:
#             writer = csv.writer(f)
#
#             # ヘッダー行
#             headers = [
#                 "出席番号", "組", "学籍番号", "氏名", "ページ数",
#                 "考察", "考", "テスト", "結果", "説明", "課題",
#                 "課題1", "課題2", "課題3", "課題4", "課題5", "課題6", "課題7", "課題8", "課題9",
#                 "合計考察文字数", "元ファイル名"
#             ]
#             writer.writerow(headers)
#
#             # データ行
#             for student in students_data:
#                 row = [
#                     student['attendance_num'],
#                     student['class_num'],
#                     student['student_id'],
#                     student['full_name'],
#                     student['page_count'],
#                     student['consideration_count'],
#                     student['kou_count'],
#                     student['test_count'],
#                     student['result_count'],
#                     student['explanation_count'],
#                     student['task_count'],
#                 ]
#                 # 課題1〜9の考察文字数を追加
#                 row.extend(student['task_lengths'])
#                 # 合計と元ファイル名を追加
#                 row.append(student['total_consideration_length'])
#                 row.append(student['file_name'])
#
#                 writer.writerow(row)
#
#         print(f"✅ CSVファイルを出力しました: {output_file}")
#         print(f"📊 データ件数: {len(students_data)}名")
#         return output_file
#     except Exception as e:
#         print(f"❌ CSVファイルの保存に失敗しました: {e}")
#         return None


def edit_here():
    print("Please edit here.")


def save_scoring(chap_num, ex_nums, is_compile, is_run, is_scoring, is_save_scoring=False, case_nums=None, is_print=True, timeout=60):
    """
    採点を実行する関数

    引数:
        chap_num: 章番号
        ex_nums: 演習番号のリスト
        is_compile: コンパイルを実行するか
        is_run: プログラムを実行するか
        is_scoring: 採点を実行するか
        is_save_scoring: 採点結果を保存するか
        case_nums: テストケース番号のリスト
        is_print: 実行結果を表示するか
        timeout: タイムアウト秒数
    """
    from .config import DIR_PATH
    from .scoring import get_all_scoring_data, save_scoring_results

    # ===============================
    # 採点の実行
    # ===============================
    for ex_num in ex_nums:
        # 入力ファイルのパスを指定
        input_dir_path = f'{DIR_PATH}/chap{chap_num}/program/ex{ex_num.zfill(2)}'
        output_file_path = f'{DIR_PATH}/chap{chap_num}/data/output/result_chap{chap_num}_ex{ex_num.zfill(2)}.json'

        # ディレクトリが存在しない場合はスキップ
        if not os.path.isdir(input_dir_path):
            print(f"⚠️  スキップ: {input_dir_path} が見つかりません")
            continue

        stdin_cases = get_stdin_cases(chap_num, ex_num, dir_path=DIR_PATH)

        # テストケース番号が指定されている場合はフィルタリング
        if case_nums is not None and len(case_nums) > 0:
            filtered_stdin_cases = []
            for case_num in case_nums:
                # 空文字列はスキップ
                if not case_num or case_num.strip() == "":
                    continue

                if case_num.isdigit():
                    # 数字の場合はインデックスとして扱う（1-indexedから0-indexedに変換）
                    idx = int(case_num) - 1
                    if 0 <= idx < len(stdin_cases):
                        filtered_stdin_cases.append(stdin_cases[idx])
                else:
                    # 文字列の場合はパターンマッチング（空文字列でない場合のみ）
                    for i, case in enumerate(stdin_cases):
                        if case_num in str(case) or case_num in f"test{i+1}":
                            filtered_stdin_cases.append(case)

            # フィルタ結果があるか、元のcase_numsに有効な値があった場合のみフィルタリング適用
            if filtered_stdin_cases or any(c and c.strip() for c in case_nums):
                stdin_cases = filtered_stdin_cases

        # 確認用出力
        print(f"=== CHAP_NUM: {chap_num}, EX_NUM: {ex_num} ===")
        # print(f"stdin_cases: {stdin_cases}")

        # 一斉コンパイル
        if (is_compile):
            replace_whitespace_in_filenames(f'{DIR_PATH}/chap{chap_num}/program/ex{ex_num.zfill(2)}')
            all_compile(input_dir_path)

        # 一斉実行して結果を保存
        if (is_run):
            save_json(output_file_path, get_all_run_data(input_dir_path, stdin_cases, False, timeout))

        # 実行結果(result_chapXX_exXX.json)を基に採点
        if (is_scoring):
            scoring_data = get_all_scoring_data(DIR_PATH, chap_num, ex_num, case_nums)

            # 採点結果をJSONファイルとして保存 (オプション)
            if (is_save_scoring):
                save_scoring_results(chap_num, ex_num, scoring_data)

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

"""
C言語プログラムの実行処理モジュール

このモジュールはコンパイル済みのプログラムを実行し、
標準入出力を管理します。
"""

import subprocess
import os
import re


def get_all_run_data(lib_dir, stdin_cases, debug, timeout=60):
    """
    指定ディレクトリ内のすべての実行ファイルを実行し、結果を収集する

    引数:
        lib_dir (str): 実行ファイル（.oファイル）が格納されているディレクトリパス
        stdin_cases (list): 標準入力のテストケースリスト
        debug (bool): デバッグ出力を有効にするかどうか
        timeout (int): 実行タイムアウト時間（秒）、デフォルトは60秒

    戻り値:
        list: 各実行ファイルの実行結果を含む辞書のリスト
              各辞書は以下のキーを持つ:
              - dir_path: 実行ファイルのディレクトリパス
              - file_name: 実行ファイル名（拡張子なし）
              - stdin_stdout_cases: 各テストケースの実行結果リスト

    処理:
        - ディレクトリ内の.oファイルを検索
        - 各ファイルを各テストケースで実行
        - 標準出力、エラー、タイムアウトを記録
        - 大きな入出力は外部ファイルに保存（@file:形式で参照）

    例外処理:
        - TimeoutExpired: プログラムがタイムアウトした場合
        - Exception: その他の実行時エラー
    """
    stdout_log = []

    # get_base_dir をインポート（循環インポート回避のため、必要時のみインポート）
    from ..io.file_ops import get_base_dir

    # ディレクトリ内のすべての実行ファイルをロードして関数を呼び出す
    for file_name in os.listdir(lib_dir):
        if file_name.endswith('.o'):
            print(f"=== {file_name} ============")
            stdout_cases = []
            stdin_stdout_cases = []
            dir_path = os.path.join(lib_dir, file_name)  # dir_pathをループ外で定義

            for i, stdin in enumerate(stdin_cases):
                if debug:
                    print(f"-[stdin]-------\n{stdin}")

                # サブプロセスで実行ファイルを実行し、標準入力を渡す
                try:
                    result = subprocess.run(
                        dir_path,
                        input=stdin,
                        capture_output=True,
                        text=True,
                        timeout=timeout
                    )
                    stdout_output = result.stdout
                    execution_status = "completed"
                    if debug:
                        print(f"-[stdout]-------\n{stdout_output}")
                except subprocess.TimeoutExpired:
                    stdout_output = (
                        f"[TIMEOUT ERROR] プログラムが{timeout}秒でタイムアウトしました。"
                        "実行が終わりませんでした。"
                    )
                    execution_status = "timeout"
                    if debug:
                        print(f"-[stdout]-------\n{stdout_output}")
                except Exception as e:
                    stdout_output = f"[EXECUTION ERROR] 実行中にエラーが発生しました: {str(e)}"
                    execution_status = "error"
                    if debug:
                        print(f"-[stdout]-------\n{stdout_output}")

                stdout_cases.append(stdout_output)

                # stdin/stdoutをファイルに書き出すかどうかを判断
                stdin_value = stdin
                stdout_value = stdout_output

                # stdinとstdoutの合計サイズが大きい場合は外部ファイルに保存
                if len(stdin) + len(stdout_output) > 1000:  # 1KB以上の場合は外部ファイルに保存
                    # 外部ファイルディレクトリを作成
                    # lib_dirから章番号を抽出 (例: src/scoring_2000X/chap09/program/ex06-binary -> chap09)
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
                        output_base_dir = os.path.join(
                            base_dir_from_path,
                            chap_part,
                            'data',
                            'output'
                        )
                        external_dir = os.path.join(
                            output_base_dir,
                            f"result_{chap_part}_{ex_name}"
                        )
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
                            stdin_file_path = os.path.join(
                                external_dir,
                                f"{clean_file_name}_case{i+1:02d}_stdin.txt"
                            )
                            with open(stdin_file_path, 'w', encoding='utf-8') as f:
                                f.write(stdin)
                            stdin_value = f"@file:{stdin_file_path}"

                    # stdoutファイルに書き出し
                    if len(stdout_output) > 500:  # 500バイト以上の場合は外部ファイルに保存
                        stdout_file_path = os.path.join(
                            external_dir,
                            f"{clean_file_name}_case{i+1:02d}_stdout.txt"
                        )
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

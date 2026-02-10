"""
C言語プログラムのコンパイル処理モジュール

このモジュールは学生が提出したC言語プログラムのコンパイルを管理します。
"""

import subprocess
import os


def all_compile(c_dir):
    """
    指定ディレクトリ内のすべての.cファイルをコンパイルする

    引数:
        c_dir (str): コンパイル対象の.cファイルが格納されているディレクトリパス

    処理:
        - .cファイルを.oファイル（実行ファイル）にコンパイル
        - ファイル名の全角スペースをアンダースコアに変換
        - コンパイル結果を標準出力に表示

    例:
        >>> all_compile('src/scoring_2000X/chap05/program/ex01')
        src/scoring_2000X/chap05/program/ex01/student01.c is compiled.
        src/scoring_2000X/chap05/program/ex01/student02.c is compiled.
    """
    # programディレクトリ内のすべての.cファイルを実行ファイルにコンパイル
    for filename in os.listdir(c_dir):
        if filename.endswith('.c'):
            filepath = os.path.join(c_dir, filename)
            # 全角スペース（\u3000）をアンダースコアに変換, 拡張子を除いたファイル名を取得
            libname = os.path.splitext(filename)[0].replace('\u3000', '_')
            # .oファイルを作成
            subprocess.run(['gcc', '-o', f'{c_dir}/{libname}.o', filepath])
            print(f"{filepath} is compiled.")

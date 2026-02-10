"""
ファイル操作モジュール

このモジュールはファイルシステム操作を管理します。
"""

import os
import re


def get_base_dir():
    """
    設定ファイルから基準ディレクトリを取得する関数
    config.pyのDIR_PATHを参照する

    戻り値:
        str: 基準ディレクトリパス（例: 'src/scoring_2000X'）
    """
    try:
        from ..config import DIR_PATH
        return DIR_PATH
    except ImportError:
        # configがない場合はカレントディレクトリから推測
        cwd = os.getcwd()
        # scoringディレクトリを探す
        scoring_path = os.path.join(cwd, 'scoring')
        if os.path.isdir(scoring_path):
            return 'scoring'
        # デフォルトフォールバック
        return 'scoring'


def replace_whitespace_in_filenames(target_dir):
    """
    ディレクトリ内のファイル名に含まれる空白をアンダースコアに置換する関数

    引数:
        target_dir (str): 対象ディレクトリパス

    処理:
        - 半角スペース、全角スペースをアンダースコアに変換
        - 重複ファイル名がある場合はスキップ
        - 処理結果を標準出力に表示

    例:
        >>> replace_whitespace_in_filenames('src/scoring_2000X/chap05/program/ex01')
        ✅ Renamed: student 01.c → student_01.c
        ✅ Renamed: テスト　02.c → テスト_02.c
    """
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

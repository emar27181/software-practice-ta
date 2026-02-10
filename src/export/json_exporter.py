"""
JSON出力モジュール

このモジュールはデータをJSON形式でファイルに保存する機能を提供します。
"""

import os
import json


def save_json(filepath, data):
    """
    データをJSON形式でファイルに保存する関数

    引数:
        filepath (str): 保存先のファイルパス
        data (list): 保存するデータ（辞書のリスト）

    例:
        >>> data = [{'name': 'student1', 'score': 85}, {'name': 'student2', 'score': 92}]
        >>> save_json('results.json', data)
        results.json が保存されました．
    """
    json_data = []

    for personal_data in data:
        json_data.append(personal_data)

    # パスが存在しない場合は作成
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    with open(filepath, 'w', encoding='utf-8') as file:
        json.dump(json_data, file, indent=4, ensure_ascii=False,)

    print(f"{filepath} が保存されました．")

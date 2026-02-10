"""
JSON操作ユーティリティ
"""
import json
import os
from typing import Any, List, Dict

class JsonUtils:
    """JSON操作ユーティリティクラス"""
    
    @staticmethod
    def save_json(filepath: str, data: Any) -> None:
        """データをJSONファイルに保存
        
        Args:
            filepath: 保存先ファイルパス
            data: 保存するデータ
        """
        # ディレクトリが存在しない場合は作成
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        json_data = []
        if isinstance(data, list):
            json_data = data
        else:
            json_data = [data]
        
        with open(filepath, 'w', encoding='utf-8') as file:
            json.dump(json_data, file, indent=4, ensure_ascii=False)
        
        print(f"JSON保存完了: {filepath}")
    
    @staticmethod
    def load_json(filepath: str) -> List[Dict[str, Any]]:
        """JSONファイルからデータを読み込み
        
        Args:
            filepath: 読み込み元ファイルパス
            
        Returns:
            読み込んだデータ
        """
        if not os.path.exists(filepath):
            print(f"警告: ファイルが存在しません: {filepath}")
            return []
        
        try:
            with open(filepath, 'r', encoding='utf-8') as file:
                data = json.load(file)
                print(f"JSON読み込み完了: {filepath}")
                return data if isinstance(data, list) else [data]
                
        except json.JSONDecodeError as e:
            print(f"JSONデコードエラー: {filepath} - {str(e)}")
            return []
        except Exception as e:
            print(f"ファイル読み込みエラー: {filepath} - {str(e)}")
            return []
    
    @staticmethod
    def merge_json_files(input_filepaths: List[str], output_filepath: str) -> None:
        """複数のJSONファイルをマージして保存
        
        Args:
            input_filepaths: 入力ファイルパスのリスト
            output_filepath: 出力ファイルパス
        """
        merged_data = []
        
        for filepath in input_filepaths:
            data = JsonUtils.load_json(filepath)
            merged_data.extend(data)
        
        JsonUtils.save_json(output_filepath, merged_data)
        print(f"JSONマージ完了: {len(input_filepaths)}個のファイルを統合")
    
    @staticmethod
    def filter_json_data(input_filepath: str, 
                        output_filepath: str, 
                        filter_func) -> None:
        """JSONデータをフィルタリングして保存
        
        Args:
            input_filepath: 入力ファイルパス
            output_filepath: 出力ファイルパス
            filter_func: フィルタ関数（引数：データ要素、戻り値：bool）
        """
        data = JsonUtils.load_json(input_filepath)
        filtered_data = [item for item in data if filter_func(item)]
        
        JsonUtils.save_json(output_filepath, filtered_data)
        print(f"JSONフィルタ完了: {len(data)} -> {len(filtered_data)}個に絞り込み")
    
    @staticmethod
    def validate_json_structure(filepath: str, required_keys: List[str]) -> bool:
        """JSONファイルの構造を検証
        
        Args:
            filepath: 検証対象ファイルパス
            required_keys: 必須キーのリスト
            
        Returns:
            構造が正しい場合True
        """
        data = JsonUtils.load_json(filepath)
        
        if not data:
            return False
        
        for item in data:
            if not isinstance(item, dict):
                print(f"構造エラー: 辞書型ではない要素が存在: {type(item)}")
                return False
            
            for key in required_keys:
                if key not in item:
                    print(f"構造エラー: 必須キー '{key}' が存在しません")
                    return False
        
        print(f"JSON構造検証OK: {filepath}")
        return True
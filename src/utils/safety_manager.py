"""
安全性管理モジュール - PROJECT_RULES.mdの安全性要件を実装
"""
import os
import hashlib
import re
import logging
from typing import Dict, List, Set, Any
from pathlib import Path
from datetime import datetime

from configs.scoring_config import ScoringConfig

class SafetyManager:
    """安全性管理クラス
    
    PROJECT_RULES.mdの要件：
    - 危険関数の使用チェック
    - ファイルハッシュ記録
    - タイムスタンプ記録
    - 改ざん検出
    """
    
    # 危険関数のリスト（PROJECT_RULES.mdより）
    DANGEROUS_FUNCTIONS = {
        'system', 'fork', 'exec', 'execl', 'execv', 'execve', 'execvp', 'execvpe',
        'popen', 'tmpnam', 'gets', 'sprintf', 'vsprintf', 'strcpy', 'strcat',
        'scanf', '__builtin_return_address', 'longjmp', 'setjmp'
    }
    
    # 潜在的に危険な関数（警告レベル）
    WARNING_FUNCTIONS = {
        'malloc', 'free', 'realloc', 'calloc', 'fopen', 'fwrite', 'fread',
        'fgets', 'fputs', 'fprintf', 'fscanf', 'remove', 'rename'
    }
    
    def __init__(self, base_dir: str):
        self.base_dir = Path(base_dir)
        self.logger = logging.getLogger(__name__)
        
    def calculate_file_hash(self, file_path: str, algorithm: str = 'sha256') -> str:
        """ファイルのハッシュ値を計算
        
        Args:
            file_path: ファイルパス
            algorithm: ハッシュアルゴリズム（sha256, md5, sha1）
            
        Returns:
            ハッシュ値（16進数文字列）
        """
        try:
            hash_func = getattr(hashlib, algorithm)()
            
            with open(file_path, 'rb') as f:
                # 大きなファイルに対応するため、チャンク単位で読み込み
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_func.update(chunk)
            
            return hash_func.hexdigest()
            
        except Exception as e:
            self.logger.error(f"ハッシュ計算エラー ({file_path}): {e}")
            raise
    
    def create_file_integrity_record(self, file_path: str) -> Dict[str, Any]:
        """ファイルの整合性記録を作成
        
        Args:
            file_path: ファイルパス
            
        Returns:
            整合性記録（ハッシュ、タイムスタンプ、サイズ等）
        """
        try:
            path_obj = Path(file_path)
            stat_info = path_obj.stat()
            
            record = {
                'file_path': str(path_obj.absolute()),
                'filename': path_obj.name,
                'hash_sha256': self.calculate_file_hash(file_path, 'sha256'),
                'hash_md5': self.calculate_file_hash(file_path, 'md5'),
                'file_size': stat_info.st_size,
                'modified_timestamp': datetime.fromtimestamp(stat_info.st_mtime).isoformat(),
                'accessed_timestamp': datetime.fromtimestamp(stat_info.st_atime).isoformat(),
                'record_created': datetime.now().isoformat()
            }
            
            return record
            
        except Exception as e:
            self.logger.error(f"整合性記録作成エラー ({file_path}): {e}")
            raise
    
    def verify_file_integrity(self, file_path: str, original_record: Dict[str, Any]) -> Dict[str, Any]:
        """ファイル整合性の検証
        
        Args:
            file_path: 検証対象ファイルパス
            original_record: 元の整合性記録
            
        Returns:
            検証結果
        """
        try:
            current_record = self.create_file_integrity_record(file_path)
            
            verification_result = {
                'file_path': file_path,
                'verification_timestamp': datetime.now().isoformat(),
                'integrity_status': 'verified',
                'changes_detected': [],
                'original_record': original_record,
                'current_record': current_record
            }
            
            # ハッシュ値の比較
            if current_record['hash_sha256'] != original_record['hash_sha256']:
                verification_result['integrity_status'] = 'modified'
                verification_result['changes_detected'].append('content_modified')
            
            # ファイルサイズの比較
            if current_record['file_size'] != original_record['file_size']:
                verification_result['changes_detected'].append('size_changed')
            
            # 更新時刻の比較
            if current_record['modified_timestamp'] != original_record['modified_timestamp']:
                verification_result['changes_detected'].append('timestamp_changed')
            
            return verification_result
            
        except Exception as e:
            return {
                'file_path': file_path,
                'verification_timestamp': datetime.now().isoformat(),
                'integrity_status': 'error',
                'error': str(e),
                'changes_detected': ['verification_failed']
            }
    
    def scan_dangerous_functions(self, config: ScoringConfig) -> Dict[str, List[str]]:
        """危険関数の使用をスキャン
        
        Args:
            config: 採点設定
            
        Returns:
            ファイルごとの危険関数リスト
        """
        dangerous_files = {}
        
        try:
            for ex_num in config.ex_nums:
                program_dir = config.get_program_dir(ex_num)
                
                if not os.path.exists(program_dir):
                    continue
                
                # Cファイルをスキャン
                c_files = list(Path(program_dir).glob("*.c"))
                
                for c_file in c_files:
                    found_functions = self._scan_file_for_functions(str(c_file))
                    
                    if found_functions:
                        dangerous_files[str(c_file)] = found_functions
            
            if dangerous_files:
                self.logger.warning(f"危険関数が検出されました: {dangerous_files}")
            else:
                self.logger.info("危険関数は検出されませんでした")
            
            return dangerous_files
            
        except Exception as e:
            self.logger.error(f"危険関数スキャンエラー: {e}")
            raise
    
    def _scan_file_for_functions(self, file_path: str) -> List[str]:
        """単一ファイルの関数使用をスキャン
        
        Args:
            file_path: スキャン対象ファイル
            
        Returns:
            検出された危険関数のリスト
        """
        found_functions = []
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # コメントを除去（簡易版）
            content = re.sub(r'/\*.*?\*/', '', content, flags=re.DOTALL)
            content = re.sub(r'//.*', '', content)
            
            # 危険関数をチェック
            for func in self.DANGEROUS_FUNCTIONS:
                # 関数呼び出しのパターンをチェック
                pattern = r'\b' + re.escape(func) + r'\s*\('
                if re.search(pattern, content):
                    found_functions.append(f"DANGER: {func}")
            
            # 警告レベル関数をチェック
            for func in self.WARNING_FUNCTIONS:
                pattern = r'\b' + re.escape(func) + r'\s*\('
                if re.search(pattern, content):
                    found_functions.append(f"WARNING: {func}")
            
            return found_functions
            
        except Exception as e:
            self.logger.error(f"ファイルスキャンエラー ({file_path}): {e}")
            return [f"SCAN_ERROR: {e}"]
    
    def create_integrity_snapshot(self, config: ScoringConfig) -> Dict[str, Any]:
        """プログラムファイルの整合性スナップショットを作成
        
        Args:
            config: 採点設定
            
        Returns:
            整合性スナップショット
        """
        snapshot = {
            'snapshot_timestamp': datetime.now().isoformat(),
            'config_summary': {
                'chapter': config.chap_num,
                'exercises': config.ex_nums
            },
            'files': {}
        }
        
        try:
            for ex_num in config.ex_nums:
                program_dir = config.get_program_dir(ex_num)
                
                if not os.path.exists(program_dir):
                    continue
                
                # 全ファイル（.c, .h, .o等）をスナップショット
                all_files = list(Path(program_dir).glob("*"))
                
                for file_path in all_files:
                    if file_path.is_file():
                        try:
                            integrity_record = self.create_file_integrity_record(str(file_path))
                            snapshot['files'][str(file_path)] = integrity_record
                        except Exception as e:
                            self.logger.warning(f"ファイル記録失敗 ({file_path}): {e}")
            
            return snapshot
            
        except Exception as e:
            self.logger.error(f"整合性スナップショット作成エラー: {e}")
            raise
    
    def verify_integrity_snapshot(self, snapshot: Dict[str, Any]) -> Dict[str, Any]:
        """整合性スナップショットの検証
        
        Args:
            snapshot: 元のスナップショット
            
        Returns:
            検証結果
        """
        verification_result = {
            'verification_timestamp': datetime.now().isoformat(),
            'original_snapshot_timestamp': snapshot['snapshot_timestamp'],
            'overall_status': 'verified',
            'files_verified': 0,
            'files_modified': 0,
            'files_missing': 0,
            'files_added': 0,
            'detailed_results': {}
        }
        
        try:
            # 元のスナップショットのファイルを検証
            for file_path, original_record in snapshot['files'].items():
                if os.path.exists(file_path):
                    file_verification = self.verify_file_integrity(file_path, original_record)
                    verification_result['detailed_results'][file_path] = file_verification
                    
                    if file_verification['integrity_status'] == 'verified':
                        verification_result['files_verified'] += 1
                    else:
                        verification_result['files_modified'] += 1
                        verification_result['overall_status'] = 'modified'
                else:
                    verification_result['detailed_results'][file_path] = {
                        'status': 'missing',
                        'original_record': original_record
                    }
                    verification_result['files_missing'] += 1
                    verification_result['overall_status'] = 'modified'
            
            return verification_result
            
        except Exception as e:
            verification_result['overall_status'] = 'error'
            verification_result['error'] = str(e)
            return verification_result
    
    def generate_safety_report(self, 
                              config: ScoringConfig,
                              integrity_snapshot: Dict[str, Any],
                              dangerous_functions: Dict[str, List[str]]) -> Dict[str, Any]:
        """安全性レポートの生成
        
        Args:
            config: 採点設定
            integrity_snapshot: 整合性スナップショット
            dangerous_functions: 危険関数スキャン結果
            
        Returns:
            安全性レポート
        """
        report = {
            'report_timestamp': datetime.now().isoformat(),
            'chapter': config.chap_num,
            'exercises': config.ex_nums,
            'safety_summary': {
                'total_files_checked': len(integrity_snapshot['files']),
                'dangerous_functions_detected': len(dangerous_functions),
                'integrity_status': 'clean' if not dangerous_functions else 'warnings_detected'
            },
            'integrity_snapshot': integrity_snapshot,
            'dangerous_functions': dangerous_functions,
            'recommendations': []
        }
        
        # 推奨事項の生成
        if dangerous_functions:
            report['recommendations'].append(
                "危険関数が検出されました。実行前にコードレビューを推奨します。"
            )
        
        if len(integrity_snapshot['files']) == 0:
            report['recommendations'].append(
                "プログラムファイルが見つかりませんでした。ファイル配置を確認してください。"
            )
        
        return report
"""
シート生成モジュール - 採点結果の表形式出力
"""
import os
import csv
import json
from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime

class SheetGenerator:
    """採点結果のシート生成クラス"""
    
    def __init__(self, base_dir: str):
        self.base_dir = Path(base_dir)
        self.output_dir = self.base_dir / "reports"
        self.output_dir.mkdir(exist_ok=True)
    
    def generate_summary_sheet(self, final_summary: Dict[str, Any]) -> str:
        """最終サマリーからシートを生成"""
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
                writer.writerow(['学生名', '学籍番号', '課題番号', '採点結果', 'ファイル名', 'コンパイル結果', '実行結果'])
                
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
    
    def _extract_student_data_for_exercise(self, writer, ex_num: str, final_summary: Dict[str, Any]) -> None:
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
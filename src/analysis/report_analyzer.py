"""
レポート分析モジュール

このモジュールはレポートファイルのキーワード検索、考察抽出、定量分析などの機能を提供します。
"""

import os
import json
import re
import datetime
from ..io.data_loader import get_base_dir, get_json_data


def count_keyword_in_report_files(chap_num, keyword, count_threshold, test_dir=None, dir_path=None):
    """
    指定された章のレポートファイルでキーワードの出現回数を数え、count_threshold以下のファイルのみ表示する関数

    引数:
        chap_num (str): 回数（例: "05"）
        keyword (str): 検索するキーワード
        count_threshold (int): 表示する出現回数の上限
        test_dir (str, optional): テスト用ディレクトリ（省略可）
        dir_path (str, optional): ベースディレクトリパス（省略時はconfig.pyから自動取得）

    戻り値:
        list: キーワードが閾値以下で出現したファイルのリスト
              [{'file_name': str, 'file_path': str, 'count': int}, ...]

    例:
        >>> results = count_keyword_in_report_files("05", "考察", 2)
        処理されたファイル数: 70（PDF・テキストファイル含む）
        キーワード '考察' の出現回数が2以下のファイル:
        ...
    """
    if dir_path is None:
        dir_path = get_base_dir()

    report_dir_path = test_dir if test_dir else f'{dir_path}/chap{chap_num}/program/report'

    if not os.path.exists(report_dir_path):
        print(f"エラー: レポートディレクトリが存在しません: {report_dir_path}")
        return []

    results = []
    text_files_processed = 0

    for filename in os.listdir(report_dir_path):
        file_path = os.path.join(report_dir_path, filename)

        # ディレクトリをスキップ
        if os.path.isdir(file_path):
            continue

        # サポートされていないバイナリファイルをスキップ（PDFは処理対象）
        if filename.lower().endswith(('.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx',
                                       '.jpg', '.jpeg', '.png', '.gif', '.bmp')):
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
        content (str): 検索対象のテキスト
        keyword (str): キーワード（例: "考察", "課題1"）

    戻り値:
        int: 出現回数

    例:
        >>> count = count_keyword_flexible("課題 1の考察", "課題1")
        >>> print(count)
        1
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
        content (str): レポート全文のテキスト
        task_num (int): 課題番号（1〜9）

    戻り値:
        str: 考察テキスト（見つからない場合は空文字列）

    例:
        >>> text = extract_consideration_by_task(report_content, 1)
        >>> if text:
        ...     print(f"課題1の考察: {text[:100]}...")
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
    - 各課題の考察テキスト抽出

    引数:
        chap_num (str): 回数（例: "05"）
        dir_path (str, optional): ベースディレクトリパス（省略時はconfig.pyから自動取得）

    戻り値:
        str: 保存されたJSONファイルのパス

    例:
        >>> output_path = analyze_report_quantitative("05")
        📂 レポート分析を開始します... 全70ファイル
        [1/70] student01.pdf の読み込みが完了しました
        ...
        ✅ レポート分析結果を保存しました: .../report_analysis_chap05.json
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
        chap_num (str): 章番号（例: "05"）
        count_threshold (int, optional): 考察回数の閾値（この値未満のみ表示、Noneの場合は全員表示）
        dir_path (str, optional): ベースディレクトリパス（省略時はconfig.pyから自動取得）

    例:
        >>> print_consideration_count("05", 3)
        考察回数が3回未満の学生一覧（章: 05）
        ...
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
        chap_num (str): 章番号（例: "05"）
        task_num (int or list): 課題番号（1〜9）または課題番号のリスト（例: [1, 2, 5]）
        dir_path (str, optional): ベースディレクトリパス（省略時はconfig.pyから自動取得）

    例:
        >>> print_consideration_by_task("05", 1)
        課題1の考察一覧（章: 05）
        ...
        >>> print_consideration_by_task("05", [1, 2, 5])
        課題1の考察一覧（章: 05）
        ...
        課題2の考察一覧（章: 05）
        ...
    """
    if dir_path is None:
        dir_path = get_base_dir()

    try:
        from ..config import (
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
    except ImportError:
        # デフォルト設定を使用
        IS_PRINT_CONSIDERATION_COUNT = False
        CONSIDERATION_COUNT_THRESHOLD = None
        IS_SHOW_EMPTY_CONSIDERATION = False
        MAX_CONSIDERATION_LENGTH = None
        MIN_CONSIDERATION_LENGTH = 20
        CONSIDERATION_DISPLAY_FORMAT = "detailed"
        STUDENT_NAME_FORMAT = "full"
        IS_USE_COLOR = True
        IS_SAVE_CONSIDERATION_TO_FILE = False
        CONSIDERATION_OUTPUT_FILE = None
        CONSIDERATION_SEPARATOR = "=" * 80
        IS_SHOW_HEADER_FOOTER = True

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

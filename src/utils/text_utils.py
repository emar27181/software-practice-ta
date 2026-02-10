"""
テキスト処理ユーティリティ

このモジュールは色付きテキスト出力などのテキスト処理機能を提供します。
"""


def print_colored_text(text, color_rgb):
    """
    RGB値を指定してカラーテキストを出力する関数

    引数:
        text (str): 表示するテキスト
        color_rgb (tuple): RGB値のタプル (r, g, b)
                           各値は0-255の整数

    例:
        >>> print_colored_text("エラー", (255, 0, 0))  # 赤色
        >>> print_colored_text("成功", (0, 255, 0))    # 緑色
        >>> print_colored_text("警告", (255, 255, 0))  # 黄色
    """
    r, g, b = color_rgb
    print(f"\033[38;2;{r};{g};{b}m{text}\033[0m", end='')

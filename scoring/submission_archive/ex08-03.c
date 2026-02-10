/*
 * 大文字→小文字変換プログラム
 * 
 * 機能: 標準入力から読み込んだテキストの大文字を小文字に変換して出力
 * 
 * 処理流れ:
 * 1. 標準入力から一文字ずつ読み込み
 * 2. 大文字（A-Z）の場合：小文字（a-z）に変換して出力
 * 3. それ以外の文字：そのまま出力
 * 4. EOFまで繰り返し
 * 
 * 変換方式: 
 * ASCIIコードの特性を利用
 * 大文字 + ('a' - 'A') = 小文字
 * 例: 'A' + 32 = 'a'
 */

#include <stdio.h>
#include <stdlib.h>

/**
 * 文字が大文字かどうかを判定する関数
 * @param c 判定対象の文字
 * @return 大文字の場合1、そうでなければ0
 */
int is_uppercase(int c) {
    return ('A' <= c && c <= 'Z');
}

/**
 * 大文字を小文字に変換する関数
 * @param c 変換対象の文字
 * @return 小文字に変換された文字
 */
int to_lowercase(int c) {
    return c + ('a' - 'A');
}

int main(void) {
    int c;  // 入力文字を格納する変数
    
    // 標準入力から文字を一文字ずつ処理
    while ((c = getchar()) != EOF) {
        if (is_uppercase(c)) {
            // 大文字の場合：小文字に変換して出力
            putchar(to_lowercase(c));
        } else {
            // それ以外の文字：そのまま出力
            putchar(c);
        }
    }
    
    return 0;
}
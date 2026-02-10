/*
 * 文字フィルタープログラム
 * 
 * 機能: 入力から英字（a-z, A-Z）のみを抽出し、
 *       英字以外の文字は改行文字に置き換えて出力する
 * 
 * 処理流れ:
 * 1. 標準入力から一文字ずつ読み込み
 * 2. 英字の場合：そのまま出力
 * 3. 英字以外の場合：改行文字として出力
 * 4. EOFまで繰り返し
 */

#include <stdio.h>
#include <stdlib.h>

/**
 * 文字が英字かどうかを判定する関数
 * @param c 判定対象の文字
 * @return 英字の場合1、そうでなければ0
 */
int is_alphabetic(int c) {
    return (('a' <= c && c <= 'z') || ('A' <= c && c <= 'Z'));
}

int main(void) {
    int c;  // 入力文字を格納する変数
    
    // 標準入力から文字を一文字ずつ処理
    while ((c = getchar()) != EOF) {
        if (is_alphabetic(c)) {
            // 英字の場合：そのまま出力
            putchar(c);
        } else {
            // 英字以外の場合：改行文字として出力
            putchar('\n');
        }
    }
    
    return 0;
}

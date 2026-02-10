/*
 * 空行除去プログラム
 * 
 * 機能: 標準入力から読み込んだテキストの連続した空行を削除し、
 *       1つの空行のみを残す処理を行う
 * 
 * 処理流れ:
 * 1. 最初の文字を読み込み、空行でなければ出力
 * 2. 前の文字と現在の文字を比較
 * 3. 連続した改行文字（空行）の場合：出力しない
 * 4. それ以外の場合：出力
 * 5. EOFまで繰り返し
 */

#include <stdio.h>
#include <stdlib.h>

int main(void) {
    int current_char;   // 現在読み込んだ文字
    int previous_char;  // 前に読み込んだ文字
    
    // 最初の文字を読み込み
    current_char = getchar();
    
    // 入力が空の場合は終了
    if (current_char == EOF) {
        return 0;
    }
    
    // 最初の文字が改行でなければ出力
    if (current_char != '\n') {
        putchar(current_char);
    }
    
    // 前の文字として保存
    previous_char = current_char;
    
    // 次の文字から処理開始
    while ((current_char = getchar()) != EOF) {
        // 連続した改行文字（空行）をチェック
        if (previous_char == '\n' && current_char == '\n') {
            // 連続した空行の場合：出力せずスキップ
            previous_char = current_char;
        } else {
            // 通常の文字または単独の改行：出力
            putchar(current_char);
            previous_char = current_char;
        }
    }
    
    return 0;
}
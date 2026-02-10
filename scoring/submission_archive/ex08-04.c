/*
 * 行ソートプログラム
 * 
 * 機能: 標準入力から複数行のテキストを読み込み、
 *       辞書順（アルファベット順）にソートして出力する
 * 
 * 処理流れ:
 * 1. 標準入力から文字を読み込み、bufferに格納
 * 2. 改行文字を見つけると文字列を終端し、行ポインタを設定
 * 3. 全ての行を読み込み後、qsort()で辞書順ソート
 * 4. ソート済みの行を順次出力
 * 
 * データ構造:
 * - buffer: 全文字データを格納する配列
 * - line: 各行の先頭アドレスを格納するポインタ配列
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_CHARACTER 10000000  // 最大文字数
#define MAX_LINE 10000000       // 最大行数

// グローバル変数
char buffer[MAX_CHARACTER];     // 読み込み文字を保存する配列
char *line[MAX_LINE];          // 各行の先頭ポインタを保存する配列
int char_count = 0;            // 読み込んだ文字数
int line_count = 0;            // 読み込んだ行数

/**
 * qsort用の比較関数
 * 文字列を辞書順で比較する
 * @param a 比較対象の文字列ポインタA
 * @param b 比較対象の文字列ポインタB
 * @return 比較結果（負の数：a<b, 0：a==b, 正の数：a>b）
 */
int compare_line(const void *a, const void *b) {
    return strcmp(*(char **)a, *(char **)b);
}

int main(void) {
    int c;  // 入力文字を格納する変数
    
    // 最初の行ポインタを設定
    line[line_count] = &buffer[char_count];
    line_count++;
    
    // 標準入力から文字を読み込み
    while ((c = getchar()) != EOF) {
        if (c == '\n') {
            // 改行文字の場合：文字列を終端し、次の行を準備
            buffer[char_count] = '\0';
            char_count++;
            
            // 次の行のポインタを設定（EOF直前でない場合）
            line[line_count] = &buffer[char_count];
            line_count++;
        } else {
            // 通常文字の場合：bufferに格納
            buffer[char_count] = c;
            char_count++;
        }
    }
    
    // 最後の行が改行で終わらない場合の処理
    if (char_count > 0 && buffer[char_count - 1] != '\0') {
        buffer[char_count] = '\0';
    }
    
    // 空の最後の行を除外
    if (line_count > 0 && strlen(line[line_count - 1]) == 0) {
        line_count--;
    }
    
    // 行を辞書順でソート
    qsort(line, line_count, sizeof(char *), compare_line);
    
    // ソート済みの行を出力
    for (int i = 0; i < line_count; i++) {
        printf("%s", line[i]);
        if (i < line_count - 1) {
            printf("\n");
        }
    }
    
    return 0;
}


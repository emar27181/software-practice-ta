/*
 * 単語出現回数カウントプログラム（未ソート版）
 * 
 * 機能: 標準入力から単語を読み込み、隣接する同じ単語の出現回数をカウントして出力
 * 
 * 注意: このプログラムは入力が事前にソートされていることを前提としている
 *       同じ単語が離れた位置にある場合は正しくカウントされない
 * 
 * 処理流れ:
 * 1. 標準入力から行（単語）を読み込み、bufferとlineに格納
 * 2. 隣接する行を比較し、同じ文字列の連続する個数をカウント
 * 3. 異なる文字列が現れたら、カウント結果を出力してリセット
 * 4. 全ての行を処理するまで繰り返し
 * 
 * 出力形式: "    出現回数 単語"
 * 
 * データ構造:
 * - buffer: 全文字データを格納する配列
 * - line: 各行（単語）の先頭アドレスを格納するポインタ配列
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

int main(void) {
    int c;              // 入力文字を格納する変数
    int line_head = 0;  // 現在処理中の単語グループの先頭インデックス
    int count = 1;      // 現在の単語の出現回数
    
    // 最初の行ポインタを設定
    line[line_count] = &buffer[char_count];
    line_count++;
    
    // 標準入力から文字を読み込み、行ごとに分割
    while ((c = getchar()) != EOF) {
        if (c == '\n') {
            // 改行文字の場合：現在の行を終端し、次の行を準備
            buffer[char_count] = '\0';
            char_count++;
            
            // 次の行のポインタを設定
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
    
    // 隣接する行を比較して単語の出現回数をカウント
    for (int k = 0; k < line_count - 1; k++) {
        // 現在の行と次の行を比較
        if (strcmp(line[k], line[k + 1]) == 0) {
            // 同じ単語が隣接している場合：カウントを増加
            count++;
        } else {
            // 異なる単語が現れた場合：現在の単語のカウント結果を出力
            printf("%5d %s\n", count, line[line_head]);
            
            // 次の単語グループの処理準備
            line_head += count;
            count = 1;
        }
    }
    
    // 最後の単語グループの出力
    if (line_count > 0) {
        printf("%5d %s\n", count, line[line_head]);
    }
    
    return 0;
}
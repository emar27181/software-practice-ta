/*課題04-01*/
/*
基本仕様を実現せよ。ファイル名を複数個指定してよいのがサンプルとの違いであ
る。オプションの処理はまだ考えなくてよいが,オプションを認識して,それを無
視する仕掛けは用意する必要がある。たとえば,ファイル名が一つもないことの判
断を if (argc == 1) とするのは間違いである。
コマンド引数のうち,ハイフンで始まらないものはファイル名の指定である。こうし
て指定されたファイルの内容を順番に標準出力に出力する。ファイル名が一つも指定
されていない場合は,標準入力から入力したものを出力する(引数なしの ./mycat
として起動した時に,端末からの入力がそのまま出力されることを確認すること)。
なお,コマンド引数 i 番の先頭の文字を取り出すには argv[i][0] と書けばよい。
*/

#include <stdio.h>
#include <stdlib.h>

void print_file(FILE *fp) {
  int c;

  c = getc(fp);
  while (c != EOF) {
    putc(c, stdout);
    c = getc(fp);
  }
}

int main(int argc, char *argv[]) {
  FILE *fp;

  //"./a.out"のみの入力なので標準入出力を実行して終了"
  if (argc == 1) {
    print_file(stdin);
    exit(1);
  }

  //"./a.out"以外の入力があった場合
  for (int i = 1; i < argc; i++) {
    fp = fopen(argv[i], "r");

    // argv[i]がファイルの名前だった場合、ファイルの内容の出力
    if (fp != NULL) {
      print_file(fp);
    }

    // 意味のない文字列が入っていたのでエラー出力
    else if (fp == NULL) {
      fprintf(stderr, "%s: %s: No such file or directory\n", argv[0], argv[i]);
      exit(1);
    }
    // print_file(fp);
    fclose(fp);
  }
  return (0);
}
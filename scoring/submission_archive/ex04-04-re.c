// リファクタ済み: 簡易catコマンド実装（-n:行番号, -hN: N行目から, -tN:
// N行目まで）
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// オプションを保持する構造体
typedef struct {
  int n_option; // -n: 行番号を表示
  int h_option; // -h: 行の開始指定があるか
  int t_option; // -t: 行の終了指定があるか
  int h_num;    // -hで指定された開始行番号
  int t_num;    // -tで指定された終了行番号
} Options;

// コマンド引数を表示（デバッグ用関数）
void conf_print(int argc, char *argv[]) {
  printf("argc = %d\n", argc);
  for (int i = 0; i < argc; i++) {
    printf("argv[%d]: %s\n", i, argv[i]);
  }
  printf("-------------------------\n\n");
}

// ファイルを1文字ずつ読み取り出力する関数
// - オプションに応じて表示範囲や行番号を制御する
// - lineは現在の行番号、check_stdioが1なら標準入力からの読み取り
int print_file(FILE *fp, const Options *opt, int line, int check_stdio) {
  int c = 0;        // 読み込んだ1文字
  int new_line = 1; // 改行直後なら1（行頭かどうかを判断）

  while ((c = getc(fp)) != EOF) {
    // -hと-tの条件を両方満たしている場合のみ出力する
    if ((opt->h_option == 0 || opt->h_num <= line) &&
        (opt->t_option == 0 || line <= opt->t_num)) {

      // -nオプション有効かつ行頭なら行番号を出力
      if (opt->n_option && new_line) {
        printf("%6d\t", line);
      }

      putchar(c); // 文字をそのまま出力
    }

    new_line = (c == '\n'); // 改行なら次の文字は行頭とする
    if (new_line)
      line++; // 行番号を加算
  }

  return line; // 処理後の行番号を返す（次ファイルに引き継ぐ）
}

int main(int argc, char *argv[]) {
  FILE *fp;
  int line = 1;        // 全体での現在行番号
  int check_print = 0; // ファイルが1つでも出力されたかの判定
  int check_stdio = 0; // 標準入力からの読み取りかどうか
  Options opt = {0};   // オプション初期化（すべて0）

  // 引数が1つ（= 自分自身のみ）なら標準入力から読み取る
  if (argc == 1) {
    check_stdio = 1;
    print_file(stdin, &opt, line, check_stdio);
    return 0;
  }

  // 引数を1つずつ処理
  for (int i = 1; i < argc; i++) {
    // -n: 行番号を表示
    if (strcmp(argv[i], "-n") == 0) {
      opt.n_option = 1;
    }
    // -hN: N行目から表示
    else if (strncmp(argv[i], "-h", 2) == 0) {
      opt.h_option = 1;
      opt.h_num = atoi(argv[i] + 2); // 3文字目以降を整数に変換
    }
    // -tN: N行目まで表示
    else if (strncmp(argv[i], "-t", 2) == 0) {
      opt.t_option = 1;
      opt.t_num = atoi(argv[i] + 2);
    }
    // -で始まるけど無効なオプション
    else if (argv[i][0] == '-') {
      fprintf(stderr, "%s: %s: invalid option. use -n, -h, or -t\n", argv[0],
              argv[i]);
      return 1;
    }
    // ファイルを開けたら読み込み処理
    else if ((fp = fopen(argv[i], "r")) != NULL) {
      line = print_file(fp, &opt, line, 0);
      fclose(fp);
      check_print = 1;
    }
    // ファイルが存在しない場合のエラー処理
    else {
      fprintf(stderr, "%s: %s: No such file or directory\n", argv[0], argv[i]);
      return 1;
    }
  }

  // ファイル出力が1つもされなかったら、標準入力を使う
  if (!check_print) {
    print_file(stdin, &opt, line, 1);
  }

  return 0;
}

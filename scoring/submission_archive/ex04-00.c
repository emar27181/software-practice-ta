/* cat コマンドの簡易版,オプションの指定なし,ファイル名は最大 1 個 */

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

  if (argc == 1)
    print_file(stdin);
  else {
    fp = fopen(argv[1], "r");
    if (fp == NULL) {
      fprintf(stderr, "%s: %s: No such file or directory\n", argv[0], argv[1]);
      exit(1);
    }
    print_file(fp);
    fclose(fp);
  }
  return (0);
}
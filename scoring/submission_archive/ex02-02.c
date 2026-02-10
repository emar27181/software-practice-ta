#include <stdio.h>

// strcpyと同じ動作をする関数
char *strcpy1(char *dest, const char *src) {
  char *start; // start: 配列destの先頭のポインタ
  start = dest;

  // while(*src != NULL) //これは間違い
  // srcの末尾に行くまでdestへ要素をコピー
  while (*src != '\0') {
    *dest = *src; // destの配列にsrcの要素をコピー
    dest++;
    src++;
  }

  *dest = '\0'; // destの末尾にヌル文字を追加
  dest++;

  return (start);
}

int main(void) {
  char src1[] = "ABC";
  char dest1[10];
  char src2[] = "ABC";
  char dest2[] = "XYZ";

  strcpy1(dest1, src1);
  strcpy1(dest2, src2);

  printf("dest1 = %s\n", dest1);
  printf("src1 = %s\n", src1);
  printf("dest2 = %s\n", dest2);
  printf("src2 = %s\n", src2);
}
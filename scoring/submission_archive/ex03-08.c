#include <stdio.h>
#include <stdlib.h>
// N: 保存する配列の最大個数(=読み取れる数値の最大個数)
#define N 100

int main(int argc, char *argv[]) {

  FILE *f;

  // a: 入力値1
  // b: 入力値2
  // r: fscanfによって代入できた変数の個数を保存する変数
  int a, b, r;

  // ファイルの展開
  f = fopen(argv[1], "r");

  // エラー出力
  if (f == NULL) {
    fprintf(stderr, "%s cannnot be opened\n", argv[1]);
    exit(1);
  }

  while ((r = fscanf(f, "%d,%d", &a, &b)) != EOF) {

    printf("num of load input: %d\n", r);

    // 2つの値が正しく代入できた場合
    if (r == 2) {
      printf("a = %d, b = %d, a + b = %d\n", a, b, a + b);
    }

    // 2つの値が正しく代入できなかった場合
    else {
      printf("error\n");
      break;
    }

    // 改行
    printf("\n");
  }

  fclose(f);
  return (0);
}

// テスト出力
/*
"10,31"
>>
num of load input: 2
a = 10, b = 31, a + b = 41

"10, 31"
>>
num of load input: 2
a = 10, b = 31, a + b = 41

" 10, 31"
>>
num of success: 2
a = 10, b = 31, a + b = 41

"10. 31"
>>
num of load input: 1
error

"10,31,3"
num of success: 2
a = 10, b = 31, a + b = 41

num of success: 0
error

"ten, thirtyone"
>>
num of success: 0
error

"10, thirtyone"
>>
num of success: 1
error

"10,31 3, -4 4, 10 ,10,10"
>>
num of success: 2
a = 10, b = 31, a + b = 41

num of success: 2
a = 3, b = -4, a + b = -1

num of success: 2
a = 4, b = 10, a + b = 14

num of success: 0
error

*/
#include <stdio.h>

int partition(int n, int x) {
  // n: 分割される数字
  // x: 分割する数字の最大値(1<=x<=n)

  // 分割される数字が1以下, または分割する数字が1のとき
  if (n <= 1 || x == 1) {
    if (n < 0) {
      return 0;
    } else if (n == 0) {
      return 1;
    } else if (n == 1) {
      return 1;
    } else if (x == 1) {
      return 1;
    }
  }

  // 分割数の計算
  else {
    //printf("partition(%d, %d) + partition(%d, %d)\n", n - x, x, n, x - 1);
    return (partition(n - x, x) + partition(n, x - 1));
  }

  return n;
}

int main(void) {
  int a = 10;
  printf("partition(%d, %d) = %d\n", a, a, partition(a, a));

  return 0;
}
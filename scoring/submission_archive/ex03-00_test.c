#include <stdio.h>

int main(void) {
  FILE *f;
  int r = 0, x = 0, y = 0, z = 0;

  f = fopen("./sample.txt", "r");
  r = fscanf(f, "%d %d %d", &x, &y, &z); // 正しいコード(&yの後ろに","が抜けているだけ)
  // r = fscanf(f, "%d %d %d", &x, &y & z); // 教科書の誤植のコード
  
  printf("r = %d \n", r);
  printf("x = %d, y = %d, z = %d\n", x, y, z);

  return 0;
}
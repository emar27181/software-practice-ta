#include <stdio.h>

int strlen1(const char *s) {
  int count = 0;

  // while (*s != NULL) {
  while (*s != '\0') {
    count++;
    s++;
  }

  return (count);
}

int main(void) {
  char str1[] = "ABCDE";
  char str2[] = "";
  printf("str1 length = %d\n", strlen1(str1));
  printf("str2 length = %d\n", strlen1(str2));

  return (0);
}
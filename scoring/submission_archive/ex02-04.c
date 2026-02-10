#include <stdio.h>

char *strcat1(char *dest, const char *src) {
  char *start;
  start = dest;

  while (*dest != '\0') {
    dest++;
  }

  while (*src != '\0') {
    *dest = *src;
    dest++;
    src++;
  }

  return (start);
}

int main(void) {
  char dest[20] = "";
  printf("result1 = %s\n", strcat1(dest, "abc"));
  printf("result2 = %s\n", strcat1(dest, "def"));
  printf("result3 = %s\n", strcat1(dest, ""));

  return (0);
}
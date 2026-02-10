#include <stdio.h>
#include <string.h>

int strcmp1(const char *str1, const char *str2) {
  /*確認用出力*/
  // printf("*str1: %c(%d), *str2: %c(%d)\n", *str1, *str1, *str2, *str2);

  while (*str1 != '\0' || *str2 != '\0') {
    // 先にどちらかの文字列が終端になった場合(ex: (ab, abc))
    /*文字数がstr1のほうが短い*/
    if (*str1 == '\0')
      return (-1);

    /*文字数がstr1のほうが長い*/
    if (*str2 == '\0')
      return (1);

    /*この時点では2つの配列は一致*/
    if (*str1 == *str2) {
      str1++;
      str2++;
      strcmp1(str1, str2);
    }

    // どちらかの文字列の文字が小さかった場合(ex: (ab, bb))
    /*str1の方が辞書順で前*/
    else if (*str1 < *str2) {
      return (-1);
    }

    /*str1の方が辞書順で後*/
    else if (*str1 > *str2) {
      return (1);
    }
  }

  /*2つの配列が完全に一致*/
  return (0);
}

int main(void) {
  printf("answer1: %d\n", strcmp("AB", "AB"));
  printf("answer2: %d\n", strcmp("AB", "BB"));
  printf("answer3: %d\n", strcmp("AB", "ABC"));
  printf("answer4: %d\n", strcmp("AB", "AA"));
  printf("answer5: %d\n", strcmp("ABC", "AB"));

  printf("\n");

  printf("result1: %d\n", strcmp1("AB", "AB"));
  printf("result2: %d\n", strcmp1("AB", "BB"));
  printf("result3: %d\n", strcmp1("AB", "ABC"));
  printf("result4: %d\n", strcmp1("AB", "AA"));
  printf("result5: %d\n", strcmp1("ABC", "AB"));

  return (0);
}

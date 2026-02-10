#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// #define M 30000
#define TABLE_SIZE 50000
#define MAX_CHAR 10000000
#define MAX_WORD 1024

long long int count_s = 0;

struct item {
  char *id;
  int info;
};
struct cell {
  char *id;
  int info;
  struct cell *next;
};
struct cell *hashtable[M];

struct cell table[TABLE_SIZE];
struct item table2[TABLE_SIZE];
int next_cell;

int char_top = 0;
char char_heap[MAX_CHAR];
int compare_item(const void *a, const void *b) {
  return (strcmp(((struct cell *)a)->id, ((struct cell *)b)->id));
}
char *save_string(char *s) {
  int result;

  result = char_top;
  for (;;) {
    if (char_top >= MAX_CHAR) {
      printf("string buffer overflow\n");
      exit(1);
    }
    char_heap[char_top] = *s;
    char_top++;
    if (*s == 0)
      break;
    s++;
  }
  return (&char_heap[result]);
}

struct cell *new_cell(void) {
  struct cell *p;

  if (next_cell >= TABLE_SIZE) {
    printf("table overfow\n");
    exit(1);
  }
  p = &table[next_cell];
  next_cell++;
  return (p);
}

int hash(char *v) {
  int x;
  x = 0;
  while (*v != 0)
    x = 256 * x + (*v++);
  x = x % M;
  if (x < 0)
    x = (-x);
  return (x);
}

void initialize_table(void) {
  int i;
  for (i = 0; i < M; i++)
    hashtable[i] = NULL;
  next_cell = 0;
}

void insert_table(char *id, int info) {
  //*リストを指すためのポインタを宣言する。
  struct cell *p;
  //*リストのデータを格納するためのポインタを宣言する。
  char *q;
  int h;
  //*文字列idをコピーし、そのコピーを指すポインタをpに格納する。
  q = save_string(id);
  //*メモリ領域を確保する。
  p = new_cell();
  //*データの挿入
  //*文字列を連結リストに入れる。
  p->id = q;
  //*データの付随情報を入れる。
  p->info = info;
  h = hash(id);
  //*登録した最新のデータを連結リストの先頭につなげる。
  p->next = hashtable[h];
  //*連結リストの先頭の再定義を行う。
  hashtable[h] = p;
}

struct cell *search_table(char *id) {
  int h;
  struct cell *p;

  h = hash(id);
  p = hashtable[h];
  while (p != NULL) {
    count_s++;
    if (strcmp(id, p->id) == 0)
      return (p);
    p = p->next;
  }
  return (NULL);
}
//*文字列とその文字列の出現回数を出力する関数print_table
void print_table(void) {
  //*リストを指すためのポインタを宣言する。
  struct cell *p;
  //*table2の要素数を数える変数count、
  //*table2の出力の際に用いる変数iを宣言する。
  int count = 0, i;
  for (i = 0; i < M; i++) {
    p = hashtable[i];
    //*配列tableの中身のある要素だけ取り出し、table2にコピーする。
    while (p != NULL) {
      //*pの指すデータをtable2にコピーする。
      table2[count].id = p->id;
      //*pの指す付随情報をtable2にコピーする。
      table2[count].info = p->info;
      //*pがリストの次を指すようにする。
      p = p->next;
      //*table2の要素数のカウントを1だけ増加させる。
      count++;
    }
  }
  //*配列tableをアルファベット順にソートする。
  qsort(table2, count, sizeof(struct item), compare_item);
  //*配列tableの文字列とその付随情報を1ずつ出力する。
  for (i = 0; i < count; i++)
    printf("%5d %s\n", table2[i].info, table2[i].id);
}
int main(void) {
  struct cell *p;
  int c, i;
  char word[MAX_WORD + 1];
  initialize_table();
  c = getchar();
  while (c != EOF)
    if (!((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z')))
      c = getchar();
    else {
      i = 0;
      while ((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z')) {
        if (c >= 'A' && c <= 'Z')
          c += 'a' - 'A';
        if (i >= MAX_WORD) {
          printf("too long word\n");
          exit(1);
        }
        word[i] = c;
        i++;
        c = getchar();
      }
      word[i] = 0;
      p = search_table(word);
      if (p == NULL)
        insert_table(word, 1);
      else
        p->info++;
    }
  print_table();
  /*printf("%lld\n", count_s);*/
  return (0);
}
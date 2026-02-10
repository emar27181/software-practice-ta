// 線形探索を使った人物データベース管理システム
// 人物名と生年の組み合わせを管理し、検索や追加が可能

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define TABLE_SIZE 1000000  // テーブルの最大サイズ
#define MAX_CHAR 10000000   // 文字列保存領域の最大サイズ

// 人物データを格納する構造体
struct item
{
  char *id;   // 人物名へのポインタ
  int info;   // 生年
};

struct item table[TABLE_SIZE];  // 人物データを格納するテーブル
int count;                       // テーブル内の要素数

int char_top = 0;               // 文字列保存領域の使用位置
char char_heap[MAX_CHAR];       // 文字列を保存する配列

// 文字列を配列 char_heap に保存し、そのアドレスを返す関数
char *save_string(char *s)
{
  int result;

  result = char_top;  // 保存開始位置を記録
  for (;;)
  {
    // バッファオーバーフローチェック
    if (char_top >= MAX_CHAR)
    {
      printf("string buffer overflow\n");
      exit(1);
    }
    char_heap[char_top] = *s;  // 文字をコピー
    char_top++;
    if (*s == 0)  // 文字列終端に到達
      break;
    s++;
  }
  return (&char_heap[result]);  // 保存した文字列の先頭アドレスを返す
}

// テーブルを初期化する関数
void initialize_table(void)
{
  count = 0;  // 要素数を0に設定
}

// テーブルに新しい要素を追加する関数
void insert_table(char *id, int info)
{
  // テーブルサイズの上限チェック
  if (count > TABLE_SIZE)
  {
    printf("代入個数がtableの最大個数を超過しています\n");
    exit(1);
  }

  // 新しい要素をテーブルの末尾に追加
  table[count].id = save_string(id);  // 文字列を保存してアドレスを代入
  table[count].info = info;           // 生年を代入

  // 要素数をインクリメント
  count++;

  // デバッグ用：現在のテーブル内容を表示
  for (int t = 0; t < count; t++)
  {
    printf("table[%d].id = %s, table[%d].info = %d\n", t, table[t].id, t, table[t].info);
  }
}

// 線形探索で指定された人物名を検索する関数
int search_table(char *id)
{
  int i;

  // テーブル全体を順次検索（線形探索）
  for (i = 0; i < count; i++)
    if (strcmp(id, table[i].id) == 0)  // 文字列比較
      return (i);  // 見つかった場合はインデックスを返す
  return (-1);     // 見つからない場合は-1を返す
}

// メイン関数：人物データベースの対話的操作
int main(void)
{
  char command[100], name[100];  // コマンドと人物名を格納する配列
  int year, t;                   // 生年と検索結果のインデックス

  // テーブルの初期化
  initialize_table();

  // 無限ループで対話的処理
  for (;;)
  {
    char a = scanf("%s %s", command, name);  // コマンドと名前を読み込み

    // EOF（入力終了）の場合、プログラム終了
    if (a == EOF)
    {
      printf("終了(EOFが入力されました)\n");
      break;
    }

    // 検索コマンド（S）の処理
    if (command[0] == 'S')
    {
      // 指定された人物を検索
      if (search_table(name) == -1)
      {
        printf("%sは登録されていません\n\n", name);
      }
      else
      {
        printf("%sは%d年生まれです\n\n", name, table[search_table(name)].info);
      }
    }
    // 挿入コマンド（I）の処理
    else if (command[0] == 'I')
    {
      // 重複チェック
      if (search_table(name) != -1)
      {
        printf("すでに%sは登録されています\n\n", name);
      }
      else
      {
        // 新しい人物の生年を入力し、テーブルに追加
        printf("%sの生年を入力してください\n", name);
        scanf("%d", &year);
        insert_table(name, year);
        printf("\n");
      }
    }
    // 無効なコマンドの場合
    else
    {
      printf("commandが正しく入力されていません\n");
    }
  }

  return (0);
}

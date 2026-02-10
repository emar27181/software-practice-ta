/* calculator for postfix expressions */
/* examples 3 4 + 5 * ==> 35 */
/* 3 4 5 * + ==> 23 */
#include <stdio.h>
#include <stdlib.h>

// STACK_SIZE: スタックの保存できる最大の数
#define STACK_SIZE 100

// stack: スタック
// sp: スタックの一番上の要素
int stack[STACK_SIZE];
int sp;

// spを初期化
void initialize_stack(void) { sp = -1; }

// プッシュ(要素の代入)
void push(int x) {
  // プッシュの実行とエラー出力
  if (sp < STACK_SIZE - 1)
    stack[++sp] = x;
  else {
    // printf("stack full error.\n");
    printf("保存可能な領域を超えています。入力する数字の個数は100以下にしてくだ"
           "さい。\n");
    exit(1);
  }
}

// ポップ(要素の取り出し)
int pop(void) {
  if (sp >= 0)
    return (stack[sp--]);
  else {
    // printf(" stack[%d] = %d", sp, stack[sp]);
    // printf("stack empty error.\n");
    printf("演算子の入力回数が多すぎるか入力順序が正しくありません。\n” 1 1 + "
           "”のような順序かつ，演算子の入力回数は数字の入力回数よりも1つ小さい"
           "回数の入力にしてください\n");

    exit(1);
  }
}

typedef enum { NUMBER, PLUS, MINUS, MULT, DIV, UP, OTHER, END } ttyp;
ttyp token;

int c, num;

ttyp get_token(void) {
  while (c == ' ' || c == '\n' || c == '\t') {
    c = getchar();
  }
  switch (c) {
  case '0':
  case '1':
  case '2':
  case '3':
  case '4':
  case '5':
  case '6':
  case '7':
  case '8':
  case '9':
    num = c - '0';
    for (;;) {
      c = getchar();
      if ('0' <= c && c <= '9')
        num = 10 * num + c - '0';
      else
        break;
    }
    return NUMBER;
  case '+':
    c = getchar();
    return PLUS;
  case '-':
    c = getchar();
    return MINUS;
  case '*':
    c = getchar();
    return MULT;
  case '/':
    c = getchar();
    return DIV;
  case '^':
    c = getchar();
    return UP;
  case EOF:
    return END;
  default:
    c = getchar();
    return OTHER;
  }
}

int main(void) {
  int x, indexNum, bottom;
  c = getchar();
  token = get_token();
  initialize_stack();
  while (token != END) {
    switch (token) {
    case NUMBER:
      push(num);
      break;
    case PLUS:
      push(pop() + pop());
      break;
    case MINUS:
      x = pop();
      push(pop() - x);
      break;
    case MULT:
      push(pop() * pop());
      break;
    case DIV:
      x = pop();
      if (x == 0) {
        printf("割る数は1以上の自然数にしてください.\n");
        exit(1);
      }
      push(pop() / x);
      break;
    case UP:
      indexNum = pop();
      bottom = pop();
      x = 1;
      for (int i = 0; i < indexNum; i++)
        x = x * bottom;
      push(x);
      break;
    default:
      // printf("illegal character.\n");
      printf("数字又は指定演算子以外の文字が入力されています。演算子は加算、減"
             "算、乗算、除算、べき乗のいずれかにしてください\n");
      exit(1);
    }
    token = get_token();
  }
  if (sp == 0)
    printf("%10d\n", pop());
  else {
    // printf("expression syntax error.\n");
    // printf("stack[%d] = %d\n", sp, stack[sp]);
    if (sp == -1) {
      printf("値が入力されていません。演算したい値と演算子を正しく入力してくだ"
             "さい。\n");
    } else {
      printf(
          "演算子の入力回数が少なすぎます。数字の入力回数よりも1つ小さい回数の"
          "入力にしてください\n");
    }
    exit(1);
  }
  return (0);
}

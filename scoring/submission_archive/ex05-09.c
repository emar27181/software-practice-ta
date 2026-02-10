#include <stdio.h>

// 再起関数permutationのプロトタイプ宣言
void permutation(int n, int k);

// perm[]: k桁目の数字を保存する配列
// used[]: 使用された数字と対応するインデックスの要素に1を代入する配列
// n: 表示する桁数とk桁目の最大の値
int perm[8], used[10];
int n;
int count = 0;

int main(void) {
  scanf("%d", &n);

  permutation(n, 0);
  printf("count : %d\n", count);

  return (0);
}

void permutation(int n, int k) {

  // 数字が全て用意されたので配列の内容を出力
  if (k == n) {
    // usedの初期化
    for (int i = 0; i < 10; i++)
      used[i] = 0;

    // 使用された数字の計測
    for (int i = 0; i < n; i++)
      used[perm[i]]++;

    // 出現回数が2回以上の数字があったら終了
    for (int i = 1; i < 10; i++) {
      if (used[i] >= 2)
        return;
    }

    // 重複している数字は弾かれているので数字の出力
    for (int i = 0; i < n; i++)
      printf("%d", perm[i]);
    printf("\n"); // 改行
    count++;
    return;
  }

  // k桁目の枠に1~nまでの数字を代入
  else {
    for (int i = 1; i <= n; i++) {

      int is_equal_diff = 0;

      // (k - 1)までの要素と追加しようとしている要素の差の比較と判定
      for (int j = 0; j <= k - 1; j++) {
        // k: 追加するインデックス番号
        // i: 追加するk桁目の数字
        // diff: 追加しようとしている要素と比較している要素の差の絶対値
        int diff = i - perm[j];
        if (diff < 0) {
          diff = -diff;
        }

        // インデックス番号の差と要素の差が一致した場合
        if ((k - j) == diff) {
          is_equal_diff = 1;
        }
      }

      // 差がどの組み合わせに対しても一致しなかった場合
      if (is_equal_diff == 0) {
        perm[k] = i;
        permutation(n, k + 1);
      }
    }
  }
}
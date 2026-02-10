# 第5回
## チェック方法
- 0を入れた時に正しく動くかをチェック

# 第6回
## チェック方法
- onenoteのメモ参照

# 第7回
## ファイルパス
- `src/pastSubmitted/debug-material/gdb_test1.c`: gdbの動作を確認するためのテストファイル(提出は不要)
- `src/pastSubmitted/debug-material/gdb_test2.c`: ex07-01のデバッグ"前"ファイル
- `src/pastSubmitted/debug-material/bad.c`: ex07-02のデバッグ"前"ファイル

- `src/pastSubmitted/ex07-01-gdb_test2.c`: ex07-01のデバッグ"後"ファイル
- `src/pastSubmitted/ex07-02-bad2.c`: ex07-02のデバッグ"後"ファイル

## チェック方法
### ex07-01
- 実行して`4950`が出ればOK
  - 警告やエラーが出るのはNG

### ex07-02
- `$ ./check`を実行(`diff`による比較)して何も出なければOK
  - カレントディレクトリの`./a.out`を使って実行するので，デバッグ後の`bad.c`を事前にコンパイルする必要あり


# 第8回
## 実行方法
- `$ ./ex08-01 < (入力ファイル) | ./ex08-02 | ./ex08-03 | ./ex08-04 | ./ex08-05`で第8回のフィルタを作成

## チェック方法
### ex08-02
- ~~`This is a desk. That is a chair.` を入力とするテスト~~
- ` `(空ファイル)を入力とするテスト
  - `$ echo  -n > hoge.txt`で空ファイルを作れる
  - `$ od -t c -t d1 hoge.txt`で確認可能
- ~~`c b a C B A`(それぞれ改行区切り)を入力とするテスト~~
  - ~~`$ echo -e "a\nb\nc\n\nC\nB\nA" > fuga.txt`で一応テストファイルを作れる~~

### ex08-04
1. `$ ./ex08-01 < shaks12/shaks12.txt | ./ex08-02 | ./ex08-03 | ./ex08-04 | ./ex08-05 > result_ex08-04.txt`などで出力結果を記録
2.  `$ diff -w shaks12/shaks12_result.txt  result_ex08-04.txt `正解の出力結果と比較して何も出なければOK

# 第9回
- 休講の関係でメモ無し

# 第10回
## チェック方法
### ~ex10-05
- p.99のデータの登録・探索を行った時のリストが題意に合った登録(insert)・探索(search)になっているかを確認
  - main文に`insert_table(~)`の実行例をコピペか，`I name 2000`などを記述したtxtファイルをリダイレクトの実行でチェック
  - ex10-03: 先頭追加, ex10-04: 末尾追加, ex10-05: 自己再構成リスト

### ex10-06
- ex08-04と同じように`diff -w`で比較して何も出なければOK
  - 結果ファイルの作成は時間が掛かるので飛ばす
  - 先頭，末尾，自己再構成3つでチェック
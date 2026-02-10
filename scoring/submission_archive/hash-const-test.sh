#!/bin/bash

# ハッシュ関数の計算時間を計測するスクリプト(定数M(割る数)を変化させることにより計測)


# ファイル名設定
SOURCE="src/pastSubmitted/ex11-04-const-test.c" # Cのソースファイル名
OUTPUT="src/pastSubmitted/ex11-04-const-test.o" # 実行ファイル名
OUTPUT_FILE_PATH="tmp/data/output/shaks_hash_time_output.txt"

echo "" >"$OUTPUT_FILE_PATH"

for VALUE in {100..1000}; do # for VALUE in {1..10}

    # コンパイル
    echo "Compiling $SOURCE..."
    gcc -DM=$VALUE "$SOURCE" -o "$OUTPUT"

    echo "========================================" >> "$OUTPUT_FILE_PATH"
    echo "M = $VALUE"
    echo "M = $VALUE" >>"$OUTPUT_FILE_PATH"

    # 実行
    if [ $? -eq 0 ]; then
        echo "Compilation successful. Running $OUTPUT..."
        echo "----------------------------------------"
        { time ./"$OUTPUT" <"src/pastSubmitted/shaks12/shaks12.txt" >tmp/data/output/shaks_res.txt; } 2>>"$OUTPUT_FILE_PATH"
        echo "----------------------------------------"
        echo "Program finished."
    else
        echo "Compilation failed. Check for errors."
    fi

    echo "========================================" >> "$OUTPUT_FILE_PATH"
done

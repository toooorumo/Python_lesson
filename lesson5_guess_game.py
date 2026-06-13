# lesson5_guess_game.py
# 総合演習: 数当てゲーム (High & Low)

# 1. 外部のライブラリ（モジュール）を読み込む
# random はランダムな数を扱うためのPythonの標準ライブラリです。
import random

print("=== 数当てゲームへようこそ！ ===")
print("1から50までの数字をランダムに選んだよ。")
print("何回で当てられるか挑戦してみてね！\n")

# 1〜50の範囲でランダムな整数を1つ生成して、変数に入れる
target_number = random.randint(1, 50)

# プレイヤーが挑戦した回数を記録する変数
attempts = 0

# ゲームのメインループ
while True:
    user_input = input("数字を入力してね (または 'q' でギブアップ): ")
    
    # ギブアップ判定
    if user_input.lower() == 'q':
        print(f"あきらめちゃうの？正解は {target_number} でした！")
        break
        
    # 入力チェックと数値変換
    try:
        guess = int(user_input)
    except ValueError:
        print("[警告] 半角の数字を入力してください。\n")
        continue # continue は、これ以降の処理をスキップして、ループの先頭に戻る命令です
        
    # 挑戦回数を1増やす
    attempts += 1
    
    # 条件分岐で判定 (if - elif - else)
    if guess < 1 or guess > 50:
        print("1から50の範囲で入力してね！(回数にはカウントされたよ笑)\n")
    elif guess < target_number:
        print("もっと【大きい】数字だよ！\n")
    elif guess > target_number:
        print("もっと【小さい】数字だよ！\n")
    else:
        # 当たりの場合
        print(f"🎉 おめでとうございます！見事正解です！")
        print(f"かかった回数: {attempts} 回")
        break

print("ゲームを終了します。遊んでくれてありがとう！")

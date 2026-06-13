# lesson4_loop.py
# Pythonの基本: 繰り返し処理 (whileループ) と 終了判定 (break)

print("=== 繰り返し使える安全な計算機 ===")
print("※ 終了するには、数字の代わりに 'q' を入力してください。\n")

# while True: は「無限に繰り返す」という設定です。
# ループの中で break が実行されるまで、ずっと回り続けます。
while True:
    
    # 1. 1つ目の入力を受け取る
    num1_str = input("1つ目の数字 (または 'q' で終了): ")
    
    # もし入力が 'q' だったら、break でループを終了する
    # .lower() は大文字 'Q' が入力されても小文字 'q' に揃える便利メソッドです
    if num1_str.lower() == 'q':
        print("計算機を終了します。")
        break # whileループを抜けて、31行目の処理へジャンプします
        
    # 2. 2つ目の入力を受け取る
    num2_str = input("2つ目の数字 (または 'q' で終了): ")
    if num2_str.lower() == 'q':
        print("計算機を終了します。")
        break
        
    # 3. 計算とエラーハンドリング
    try:
        num1_int = int(num1_str)
        num2_int = int(num2_str)
        math_result = num1_int + num2_int
        print(f"結果: {num1_int} + {num2_int} = {math_result}\n")
        
    except ValueError:
        print("[エラー] 有効な数字、または 'q' を入力してください。\n")

# break した後は、ここの処理が実行されます
print("ご利用ありがとうございました！")

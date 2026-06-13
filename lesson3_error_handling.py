# lesson3_error_handling.py
# Pythonの基本: エラーハンドリング (try-except)

print("=== 安全な計算機 ===")

num1_str = input("1つ目の数字を入力してください: ")
num2_str = input("2つ目の数字を入力してください: ")

# try-except 構文:
# try ブロックの中でエラーが起きる可能性のある処理を実行します。
# もしエラー（例外）が発生したら、プログラムを止めずに except ブロックへジャンプします。
try:
    # ここで数値に変換を試みる
    num1_int = int(num1_str)
    num2_int = int(num2_str)
    
    # 計算と結果の表示
    math_result = num1_int + num2_int
    print(f"計算結果: {num1_int} + {num2_int} = {math_result}")

except ValueError:
    # ValueError（変換エラーなど）が起きた時の処理
    print("\n[エラー] 半角の数字を入力してください！文字や全角数字は計算できません。")

print("\nプログラムは正常に終了しました。")

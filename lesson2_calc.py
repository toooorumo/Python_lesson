# lesson2_calc.py
# Pythonの基本: 型（タイプ）と計算

print("=== 簡易足し算計算機 ===")

# 1. ユーザーから入力を受け取る
# ここで入力された値は、すべて「文字列型（str）」になります。
num1_str = input("1つ目の数字を入力してください: ")
num2_str = input("2つ目の数字を入力してください: ")

# 2. 文字列のまま足し算をしてみる（どうなるかな？）
concat_result = num1_str + num2_str
print("\n--- 文字列としての足し算 ---")
print(f"'{num1_str}' + '{num2_str}' = '{concat_result}' (文字が連結されました)")

# 3. 数値（整数型: int）に変換（キャスト）して足し算をする
# int() を使うことで、文字列の "10" を 数値の 10 に変換できます。
num1_int = int(num1_str)
num2_int = int(num2_str)

math_result = num1_int + num2_int
print("\n--- 数値としての足し算 ---")
print(f"{num1_int} + {num2_int} = {math_result} (正しく計算されました！)")

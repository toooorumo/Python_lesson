# lesson1_intro.py
# Pythonの基本: 出力と入力

# 1. 画面への出力 (print)
print("=== Pythonレッスン 第1歩 ===")
print("こんにちは！Pythonの世界へようこそ。")

# 2. 変数の定義と代入
# Pythonでは型宣言（int や String など）が不要で、直接値を代入できます。
teacher_name = "Antigravity"
print(f"私の名前は {teacher_name} です。あなたの先生役を務めます。")

# 3. ユーザーからの入力受け取り (input)
# input() はユーザーがキーボードで入力した文字を「文字列」として受け取ります。
user_name = input("あなたの名前を教えてください: ")

# 4. 条件分岐 (if-else)
# Processingでは {} で囲んでいましたが、Pythonでは「インデント（半角スペース4つ）」でブロックを表します。
if user_name:
    print(f"素敵なお名前ですね、{user_name}さん！")
    print("これから一緒にPythonをマスターしていきましょう！")
else:
    print("お名前が入力されませんでした。シャイな方ですね！")

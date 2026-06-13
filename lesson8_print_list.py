# lesson8_print_list.py
# Pythonの基本: イテレータとリスト化の違い

from pathlib import Path

current_dir = Path(__file__).parent
target_dir = current_dir / "organizer_demo"

print("--- 1. iterdir() をそのまま print した場合 ---")
# iterdir() は「イテレータ（次々にデータを取り出す機械）」なので、そのまま表示すると
# 「機械の型番」のようなものしか表示されません。
print(target_dir.iterdir())


print("\n--- 2. list() でリストに変換して print した場合 ---")
# list() を使うことで、機械から中身のデータをすべて引き出して、
# 私たちが見慣れた「[ ] で囲まれたリスト（配列）」にしてくれます。
print(list(target_dir.iterdir()))

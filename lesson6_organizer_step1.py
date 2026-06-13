# lesson6_organizer_step1.py
# ファイル仕分けツール: ステップ1 (フォルダ内のファイルと拡張子のリストアップ)

# pathlib は、ファイルやフォルダのパス（場所）をオブジェクトとしてスマートに扱うための標準ライブラリです。
from pathlib import Path

# 1. 対象となるフォルダのパスを指定する
# 今回は先ほど作った練習用の「organizer_demo」フォルダを指定します。
# Path(__file__) はこのスクリプト自身の場所を指し、.parent でその親フォルダ（python_lesson）を取得します。
current_dir = Path(__file__).parent
target_dir = current_dir / "organizer_demo"

print(f"対象フォルダ: {target_dir}")
print("--- フォルダ内のファイル一覧 ---")

# 2. フォルダ内のアイテムをループ処理する
# .iterdir() は、そのフォルダの中にあるファイルやフォルダをすべてリストのように取得するメソッドです。
for path in target_dir.iterdir():
    
    # フォルダ（ディレクトリ）ではなく、通常の「ファイル」の場合のみ処理する
    if path.is_file():
        # path.name : ファイル名（例: "memo.txt"）
        # path.suffix : 拡張子（例: ".txt"）
        print(f"ファイル名: {path.name:<12} | 拡張子: {path.suffix}")

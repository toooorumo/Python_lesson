# lesson6_pathlib_demo.py
# pathlib の具体的な使い方デモ

from pathlib import Path

print("=== pathlib 使い方デモ ===\n")

# 1. パスの表現と作成
# フォルダやファイルの場所を表す「Pathオブジェクト」を作ります。
# ここでは、このスクリプトと同じフォルダにある「demo.txt」という架空のファイルを指してみます。
current_dir = Path(__file__).parent
file_path = current_dir / "demo.txt"  # 「/」記号で直感的にパスを繋げられます！

print(f"① 作成したパス: {file_path}")

# 2. ファイル情報の取得（プロパティ）
print("\n② ファイル情報の取得:")
print(f"  ・ファイル名全体 (.name)   : {file_path.name}")
print(f"  ・拡張子を除いた名 (.stem) : {file_path.stem}")
print(f"  ・拡張子 (.suffix)         : {file_path.suffix}")
print(f"  ・親フォルダ (.parent)     : {file_path.parent}")

# 3. 存在チェック
print("\n③ 存在チェック:")
print(f"  ・このファイルは実際に存在する？ : {file_path.exists()}")

# 4. 超簡単！ファイルの書き込みと読み込み
# 昔のPythonでは open() や close() が必要でしたが、pathlib なら1行で書けます。
print("\n④ ファイルの書き込みと読み込みを実行...")
file_path.write_text("Hello, Pathlib! これはテスト書き込みです。", encoding="utf-8")

print(f"  ・書き込み後の存在チェック      : {file_path.exists()}")
print(f"  ・読み込んだ中身 (.read_text()) : {file_path.read_text(encoding='utf-8')}")

# 5. フォルダの作成
new_folder = current_dir / "test_folder"
print(f"\n⑤ フォルダの作成: {new_folder.name}")
# exist_ok=True をつけると、すでにフォルダがあってもエラーにせずスルーしてくれます
new_folder.mkdir(exist_ok=True)
print(f"  ・フォルダが作られた？          : {new_folder.exists()} (フォルダ？: {new_folder.is_dir()})")

# 6. 後片付け（テスト用のファイルを削除）
# 実験が終わったので削除します
file_path.unlink() # ファイルの削除
new_folder.rmdir() # 空フォルダの削除
print("\n⑥ デモ用ファイルとフォルダを削除しました。")

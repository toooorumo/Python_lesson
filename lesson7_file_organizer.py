# lesson7_file_organizer.py
# 完成版：ファイル自動仕分けツール

# 1. 道具を準備する
from pathlib import Path

# 2. 仕分ける場所（対象フォルダ）を決める
# 今回は練習用の「organizer_demo」フォルダを対象にします
current_dir = Path(__file__).parent
target_dir = current_dir / "organizer_demo"

# 3. ルールブック（辞書）を作る
# どの拡張子をどのフォルダに入れるかを指定します
rules = {
    ".txt": "Documents",
    ".pdf": "Documents",
    ".jpg": "Images",
    ".png": "Images",
}

print("=== ファイル仕分けツール 起動 ===")
print(f"対象フォルダ: {target_dir}\n")

# 4. フォルダ内のアイテムを1つずつ手にとる（ループ開始）
for path in target_dir.iterdir():
    
    # 5. 「フォルダ」は無視して「ファイル」だけを相手にする
    if path.is_file():
        
        # 6. そのファイルの拡張子を調べる
        ext = path.suffix.lower() # 大文字の拡張子（.PNGなど）にも対応できるよう小文字化
        
        # 7. ルールブックから「行き先フォルダ」を決める（保険つき！）
        # ルールにない拡張子（.zipなど）は "Others" フォルダに行きます
        folder_name = rules.get(ext, "Others")
        
        # 移動先のフォルダのパスを作成する (例: organizer_demo/Documents)
        dest_folder = target_dir / folder_name
        
        # 8. 移動先のフォルダを（なければ）作る
        # exist_ok=True をつけているので、すでにフォルダがあってもエラーになりません
        dest_folder.mkdir(exist_ok=True)
        
        # 移動後のファイルの新しいフルパスを作成する (例: organizer_demo/Documents/memo.txt)
        new_path = dest_folder / path.name
        
        # 9. ファイルを移動させる
        path.rename(new_path)
        
        print(f"📁 移動完了: {path.name:<12} -> {folder_name}/")

print("\nすべてのファイルの仕分けが完了しました！")

import time
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

target_dir = Path.home() / "Documents" / "sortfile"

rules = {
    ".txt": "Documents",
    ".pdf": "Documents",
    ".jpg": "Images",
    ".png": "Images",
    ".jpeg": "Images",
}

def organize_file(file_path):
        # すでに仕分け済みのフォルダに入っているファイルは無視する
    # (例: sortfile/Documents/memo.txt などを二重に処理しないため)
    if file_path.parent != target_dir:
        return
    
    # ファイルの場合のみ処理する
    if file_path.is_file():
        ext = file_path.suffix.lower()
        folder_name = rules.get(ext,"Others")

         # 移動先フォルダのパスを作り、なければ作成する
        dest_folder = target_dir / folder_name
        dest_folder.mkdir(exist_ok=True)
        
        # ファイルを移動する
        new_path = dest_folder/file_path.name
        file_path.rename(new_path)
        print(f"[自動仕分け]{file_path.name}→{folder_name}/")

# 3. フォルダ監視イベントを処理するクラス（番犬）の定義
class FileHandler(FileSystemEventHandler):
   # 新しくファイルやフォルダが「作成」された時に自動的に実行されるメソッド
    def on_created(self, event):
        # フォルダの作成イベントは無視して、ファイルのみ処理する
        if event.is_directory:
            return
        # 作成されたファイルのパスを取得して Path オブジェクトに変換する
        new_file_path = Path(event.src_path)

        # ファイルが完全に書き込まれるのを少し待つための小さなウェイト (0.1秒)
        time.sleep(0.1)

        # 先ほど作った仕分け関数を実行する
        organize_file(new_file_path)

if __name__ == "__main__":
    # 監視対象のフォルダが存在することを確認（なければ作る）
    target_dir.mkdir(exist_ok=True)
    # イベントハンドラ（番犬のアクションマニュアル）を作成
    event_handler = FileHandler()

    # 監視オブジェクト（監視カメラ）を作成
    observer = Observer()

    # 監視のスケジュールを設定
    # pathは文字列で渡す必要があるため str(target_dir) に変換します
    observer.schedule(event_handler,path=str(target_dir),recursive=False)

    # 監視スタート！
    observer.start()
    print("===全自動フォルダ監視　起動中===")
    print(f"フォルダ{target_dir}を見張っています...")
    print("※　もし終了する場合キーボードで　Ctrl+c　を押してください\n")

    # プログラムが終了しないようにスリープし続ける無限ループ
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        # Ctrl + C が押されたら、監視を安全に停止する
        print("監視を停止します")
        observer.stop()

    # 監視スレッドが完全に終了するまで待つ
    observer.join()








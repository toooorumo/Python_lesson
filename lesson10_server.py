from fastapi import FastAPI

# FastAPIのインスタンスを作成
app = FastAPI()

# ルートパス（/）に対する GET リクエストを待ち受ける
@app.get("/")

def read_root():
    return {"message": "Hello from Python Web Server!"}

@app.get("/hello")
def say_hello(name:str):
    return {"message":f"hello,{name}!"}

# 年齢を受け取って大人か未成年かを判定する窓口
# age: int と書くことで「整数型」しか受け付けない設定になります
@app.get("/age")
def check_age(age:int):
    if age >= 20:
        return{"status":"adult"}
    else:
        return{"status":"minor"}
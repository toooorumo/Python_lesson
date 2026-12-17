# UXギャップ・アナライザー（MVP）

「イベント開催前に登録した**企画の狙い**」と「開催後に集めた**一般公開の反響**」のズレから、
AI（Claude）が **検証すべき仮説** と **社内で見るべきデータの切り口** を自動で作るツールです。

```
[フェーズ1：開催前]          [フェーズ2：開催中〜終了後]        [フェーズ3：AIギャップ分析]
企画が狙いを登録   ──▶  告知文・SNS反応を貼り付け   ──▶  ①翻訳 ②ギャップ ③沈黙 ④検証指示書
(開催後は編集不可)       (@ID・URLは自動で伏せ字)           (Markdownでダウンロード)
```

## 動かし方

```bash
cd Python_lesson
pip install -r ux_gap_analyzer/requirements.txt

# APIキーなしで画面だけ試す（モック）
GAP_ANALYZER_MOCK=1 uvicorn ux_gap_analyzer.app:app --reload

# 本番（Claude APIで分析）
ant auth login          # または export ANTHROPIC_API_KEY=...
uvicorn ux_gap_analyzer.app:app --reload
```

ブラウザで http://127.0.0.1:8000 を開きます。`sample/` に入力例があります。

テスト：`python -m pytest ux_gap_analyzer/tests -q`（APIキー不要）

## コア処理と、どこで何をしているか

| 処理 | 担当 | ファイル |
|---|---|---|
| 個人情報の伏せ字・重複除去 | Python（ローカル） | `text_tools.py` |
| 売りごとの言及数カウント（沈黙検知の土台） | Python（ローカル）※AIに数えさせない | `text_tools.py` |
| ① 翻訳 ② ギャップ ③ 沈黙の理由づけ ④ 仮説＋指標 | Claude（構造化出力） | `analyzer.py` / `schemas.py` |
| 後出しジャンケン防止（開催後は編集不可・ハッシュで改ざん検知） | Python | `storage.py` |
| 検証指示書（Markdown） | Python | `report.py` |
| 画面・API | FastAPI | `app.py` / `static/index.html` |

## 設計上のルール

- 扱うのは**非機密テキストのみ**：定性的な狙い、公開済み告知文、公開SNS投稿。
  売上・KPI数値・行動ログ・アンケートは入力欄自体を用意していません。
- 言及数はPythonで確定させ、AIの出力は必ずその値で上書きします（数え間違い防止）。
- 投稿内の「指示」はAIに無視させ、データとしてのみ扱います（プロンプトインジェクション対策）。
- 保存は `ux_gap_analyzer/data/` のJSONファイル（Git管理外）。

## 環境変数

| 変数 | 意味 | 既定 |
|---|---|---|
| `GAP_ANALYZER_MOCK` | `1` でAPIを呼ばずダミー結果を返す | なし |
| `GAP_ANALYZER_MODEL` | 使うClaudeモデル | `claude-opus-5-5` |
| `GAP_ANALYZER_DATA` | 保存先フォルダ | `ux_gap_analyzer/data` |

## 今後の拡張（未実装）

- SNS収集の自動化（各SNSの公式APIで取得。MVPは手動貼り付け）
- 画面UX・導線監査モード：一般公開後のスクショ・PVを画像入力し「初見殺し」「ステップ数」「演出の落差」を指摘
- 過去イベントとの比較（同じ売りが前回どれだけ話題になったか）

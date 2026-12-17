"""データの「型（設計図）」をまとめたファイル。

Pydantic の BaseModel を継承すると、
・APIで受け取るJSONの入力チェック
・AIの出力（構造化出力）のJSONスキーマ
を同じクラスで表現できる。
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


# ============================================================
# フェーズ1：開催前に企画が登録する「本来の狙い」（非機密の定性目標のみ）
# ============================================================
class SellingPoint(BaseModel):
    """企画が「一番の売り」と考えている要素。"""

    name: str = Field(description="売りの名前（例：新ガチャ演出）")
    description: str = Field(default="", description="どんな体験を届けたいか")
    keywords: list[str] = Field(
        default_factory=list,
        description="SNSで言及されるときの呼び方・略称（沈黙検知に使う）",
    )


class PlanIn(BaseModel):
    """企画登録フォームの入力。数値KPIや売上などの機密情報は入れない。"""

    event_name: str
    event_start: datetime = Field(description="開催開始日時。これ以降は狙いを編集できない")
    target_users: str = Field(default="", description="想定ターゲット（定性）")
    objectives: list[str] = Field(description="企画の狙い（定性）")
    expected_behaviors: list[str] = Field(description="ユーザーに期待する行動")
    selling_points: list[SellingPoint] = Field(default_factory=list)


class Plan(PlanIn):
    """保存された企画。登録時刻とハッシュで『後出しジャンケン』を防ぐ。"""

    id: str
    registered_at: datetime
    content_hash: str = Field(description="登録内容のSHA-256。改ざん検知用")


# ============================================================
# フェーズ2：開催中〜終了後に集める「一般公開の反響」（テキストのみ）
# ============================================================
class ReactionsIn(BaseModel):
    announcement_text: str = Field(default="", description="公式告知文（公開済みのもの）")
    posts: list[str] = Field(description="SNS投稿・レビューの本文（1件1要素）")


# ============================================================
# フェーズ3：AIギャップ分析の出力（構造化出力のスキーマ）
# ============================================================
IssueCategory = Literal[
    "導線", "UI表示", "仕様", "報酬設計", "難易度", "告知・説明", "不具合", "演出", "その他"
]


class Translation(BaseModel):
    """① 翻訳：感情的な投稿 → どの仕様・導線の課題か。"""

    post_excerpt: str = Field(description="元投稿の要約または短い引用")
    sentiment: Literal["negative", "neutral", "positive"]
    issue_category: IssueCategory
    affected_feature: str = Field(description="関係する機能・画面・導線")
    translated_issue: str = Field(description="課題としての言語化")


class Gap(BaseModel):
    """② ギャップ：期待した行動 vs 実際の反応。"""

    expected: str = Field(description="企画が登録した狙い・期待行動（原文に沿って）")
    observed: str = Field(description="実際に観測された反応の傾向")
    gap_description: str
    severity: Literal["high", "medium", "low"]
    evidence_excerpts: list[str] = Field(description="根拠となる投稿の短い引用")


class Silence(BaseModel):
    """③ 沈黙：一番の売りなのに話題になっていない要素。"""

    selling_point: str
    mention_count: int = Field(description="キーワード照合による言及数（与えられた値をそのまま使う）")
    verdict: Literal["導線が死んでいる疑い", "気づかれていない疑い", "魅力が伝わっていない疑い", "言及あり（沈黙ではない）"]
    reasoning: str


class Metric(BaseModel):
    name: str = Field(description="指標名（例：イベントTOP到達率）")
    definition: str = Field(description="分子/分母など計算の定義")
    data_cut: str = Field(description="見るべき切り口（セグメント・期間・比較対象）")
    expected_if_true: str = Field(description="仮説が正しければどういう値・傾向になるか")


class Hypothesis(BaseModel):
    """④ 検証指示書の1行：仮説 ＋ 社内で確認すべき指標。"""

    id: str = Field(description="H1, H2, ... の連番")
    statement: str = Field(description="検証すべき仮説（〜ではないか）")
    source: Literal["批判", "沈黙", "ギャップ"]
    rationale: str = Field(description="なぜそう考えたか（公開情報の根拠）")
    priority: Literal["high", "medium", "low"]
    metrics: list[Metric]
    query_outline: str = Field(
        description="BigQuery等で確認する際のクエリの骨子（テーブル名は仮置き、自然文でも可）"
    )


class AnalysisResult(BaseModel):
    summary: str = Field(description="全体の要約（3〜5文）")
    translations: list[Translation]
    gaps: list[Gap]
    silences: list[Silence]
    hypotheses: list[Hypothesis]
    caveats: list[str] = Field(description="SNSサンプルの偏りなど、解釈上の注意点")


class AnalysisRecord(BaseModel):
    """保存用：いつ・どの企画に対して・何件の投稿で分析したか。"""

    plan_id: str
    analyzed_at: datetime
    post_count: int
    masked_count: int
    mention_counts: dict[str, int]
    result: AnalysisResult

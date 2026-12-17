"""分析結果を、分析チームに渡せる Markdown の「検証指示書」に変換する。"""

from .schemas import AnalysisRecord, Plan

_PRIORITY = {"high": "🔴 高", "medium": "🟡 中", "low": "⚪ 低"}


def to_markdown(plan: Plan, record: AnalysisRecord) -> str:
    r = record.result
    lines: list[str] = [
        f"# 検証指示書：{plan.event_name}",
        "",
        f"- 狙いの登録日時：{plan.registered_at:%Y-%m-%d %H:%M} (UTC)　※開催前に固定済み",
        f"- 開催開始：{plan.event_start:%Y-%m-%d %H:%M}",
        f"- 分析日時：{record.analyzed_at:%Y-%m-%d %H:%M} (UTC)",
        f"- 対象：公開投稿 {record.post_count} 件（個人情報の伏せ字 {record.masked_count} 箇所）",
        f"- 登録内容ハッシュ：`{plan.content_hash[:16]}…`",
        "",
        "## 要約",
        "",
        r.summary,
        "",
        "## 検証すべき仮説と確認指標",
        "",
    ]

    order = {"high": 0, "medium": 1, "low": 2}
    for h in sorted(r.hypotheses, key=lambda h: order[h.priority]):
        lines += [
            f"### {h.id}. {h.statement}",
            "",
            f"- 優先度：{_PRIORITY[h.priority]}　／　出どころ：{h.source}",
            f"- 根拠：{h.rationale}",
            "",
            "| 指標 | 定義 | 切り口 | 仮説が正しければ |",
            "|---|---|---|---|",
        ]
        for m in h.metrics:
            lines.append(f"| {m.name} | {m.definition} | {m.data_cut} | {m.expected_if_true} |")
        lines += ["", f"クエリの骨子：{h.query_outline}", ""]

    lines += ["## 沈黙の検知（一番の売りへの言及）", "", "| 売り | 言及数 | 判定 | 理由 |", "|---|---|---|---|"]
    for s in r.silences:
        lines.append(f"| {s.selling_point} | {s.mention_count} | {s.verdict} | {s.reasoning} |")

    lines += ["", "## 狙い vs 現実のギャップ", ""]
    for g in r.gaps:
        lines += [
            f"- **{_PRIORITY[g.severity]}** 期待：{g.expected}",
            f"  - 実際：{g.observed}",
            f"  - ズレ：{g.gap_description}",
        ]
        for ev in g.evidence_excerpts:
            lines.append(f"  - > {ev}")

    lines += ["", "## 投稿の翻訳（感情 → 課題）", "", "| 感情 | 分類 | 対象 | 課題 | 投稿 |", "|---|---|---|---|---|"]
    for t in r.translations:
        lines.append(
            f"| {t.sentiment} | {t.issue_category} | {t.affected_feature} | {t.translated_issue} | {t.post_excerpt} |"
        )

    lines += ["", "## 解釈上の注意", ""]
    lines += [f"- {c}" for c in r.caveats]
    lines.append("")
    return "\n".join(lines)

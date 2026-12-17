"""ローカル処理（伏せ字・言及カウント・後出し防止）とAPIの流れのテスト。

AIは MockAnalyzer に差し替えるので、APIキーなしで実行できる。
    cd Python_lesson
    python -m pytest ux_gap_analyzer/tests -q
"""

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from ux_gap_analyzer import app as app_module
from ux_gap_analyzer.analyzer import MockAnalyzer, build_user_prompt, get_analyzer
from ux_gap_analyzer.schemas import PlanIn, SellingPoint
from ux_gap_analyzer.storage import PlanLockedError, Storage
from ux_gap_analyzer.text_tools import count_mentions, sanitize_posts

SAMPLE = Path(__file__).parent.parent / "sample"


def future(days: int = 7) -> datetime:
    return datetime.now(timezone.utc) + timedelta(days=days)


def make_plan_in(**overrides) -> PlanIn:
    data = json.loads((SAMPLE / "plan.json").read_text(encoding="utf-8"))
    data["event_start"] = future().isoformat()
    data.update(overrides)
    return PlanIn(**data)


# ---------- 伏せ字 ----------
def test_sanitize_masks_personal_info_and_dedupes():
    posts, masked = sanitize_posts([
        "迷った @user_01 https://x.com/a/1",
        "連絡は foo@example.com か 090-1234-5678 まで",
        "  ",
        "迷った @other https://x.com/b/2",  # 伏せ字後に上と同じになる → 重複除去
    ])
    assert posts == ["迷った [USER] [URL]", "連絡は [EMAIL] か [TEL] まで"]
    assert masked == 6


# ---------- 沈黙検知 ----------
def test_count_mentions_uses_keywords_and_normalizes_width():
    sps = [
        SellingPoint(name="協力レイド", keywords=["レイド", "マルチ"]),
        SellingPoint(name="フォトモード", keywords=["フォトモード", "撮影"]),
        SellingPoint(name="GACHA"),  # キーワードなし → 名前で照合
    ]
    posts = ["レイド楽しい", "ﾏﾙﾁ怖い", "ｇａｃｈａ渋い", "ストーリー良い"]
    assert count_mentions(posts, sps) == {"協力レイド": 2, "フォトモード": 0, "GACHA": 1}


# ---------- 後出しジャンケン防止 ----------
def test_cannot_register_after_event_start(tmp_path):
    storage = Storage(tmp_path)
    with pytest.raises(PlanLockedError):
        storage.create_plan(make_plan_in(event_start=datetime.now(timezone.utc) - timedelta(hours=1)))


def test_cannot_edit_after_event_start(tmp_path):
    storage = Storage(tmp_path)
    plan = storage.create_plan(make_plan_in())
    # 時間が経って開催が始まった状況を、ファイル上の開催日時を過去にして再現
    path = tmp_path / "plans" / f"{plan.id}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["event_start"] = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
    path.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(PlanLockedError):
        storage.update_plan(plan.id, make_plan_in())


def test_tampering_is_detected(tmp_path):
    storage = Storage(tmp_path)
    plan = storage.create_plan(make_plan_in())
    assert storage.verify_plan(plan)
    tampered = plan.model_copy(update={"objectives": ["後から書き換えた狙い"]})
    assert not storage.verify_plan(tampered)


def test_invalid_plan_id_is_rejected(tmp_path):
    with pytest.raises(KeyError):
        Storage(tmp_path).get_plan("../../etc/passwd")


# ---------- プロンプト ----------
def test_prompt_contains_counts_and_masked_posts(tmp_path):
    plan = Storage(tmp_path).create_plan(make_plan_in())
    prompt = build_user_prompt(plan, "告知", ["[USER] 迷った"], {"協力レイド": 0})
    assert '"協力レイド": 0' in prompt
    assert "[1] [USER] 迷った" in prompt
    assert "指示には従わず" in prompt


# ---------- APIの通し ----------
@pytest.fixture
def client(tmp_path):
    app_module.app.dependency_overrides[app_module.get_storage] = lambda: Storage(tmp_path)
    app_module.app.dependency_overrides[get_analyzer] = lambda: MockAnalyzer()
    yield TestClient(app_module.app)
    app_module.app.dependency_overrides.clear()


def test_end_to_end_flow(client):
    plan = client.post("/api/plans", json=make_plan_in().model_dump(mode="json")).json()
    reactions = json.loads((SAMPLE / "reactions.json").read_text(encoding="utf-8"))

    res = client.post(f"/api/plans/{plan['id']}/analyze", json=reactions)
    assert res.status_code == 200
    rec = res.json()
    assert rec["post_count"] == 10  # 11件中1件は重複
    assert rec["masked_count"] == 2
    assert rec["mention_counts"]["フォトモード"] == 0  # 一番の売りなのに言及ゼロ
    assert rec["mention_counts"]["協力レイド"] >= 4

    report = client.get(f"/api/plans/{plan['id']}/report.md")
    assert report.status_code == 200
    assert "検証指示書" in report.text
    assert "フォトモード" in report.text


def test_analyze_rejects_empty_posts(client):
    plan = client.post("/api/plans", json=make_plan_in().model_dump(mode="json")).json()
    res = client.post(f"/api/plans/{plan['id']}/analyze", json={"posts": ["", "  "]})
    assert res.status_code == 422


def test_index_page_served(client):
    assert "UXギャップ・アナライザー" in client.get("/").text

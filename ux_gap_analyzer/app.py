"""Webサーバー本体（FastAPI）。

起動：
    cd Python_lesson
    uvicorn ux_gap_analyzer.app:app --reload
ブラウザで http://127.0.0.1:8000 を開く。
"""

import os
from datetime import datetime, timezone
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse, PlainTextResponse

from .analyzer import AnalysisError, Analyzer, get_analyzer
from .report import to_markdown
from .schemas import AnalysisRecord, Plan, PlanIn, ReactionsIn
from .storage import PlanLockedError, Storage
from .text_tools import count_mentions, sanitize_posts

BASE_DIR = Path(__file__).parent
DATA_DIR = Path(os.environ.get("GAP_ANALYZER_DATA", BASE_DIR / "data"))

app = FastAPI(title="UXギャップ・アナライザー")


def get_storage() -> Storage:
    return Storage(DATA_DIR)


@app.get("/")
def index():
    return FileResponse(BASE_DIR / "static" / "index.html")


# ---------- フェーズ1：企画の狙いを登録 ----------
@app.post("/api/plans", response_model=Plan)
def create_plan(plan_in: PlanIn, storage: Storage = Depends(get_storage)):
    try:
        return storage.create_plan(plan_in)
    except PlanLockedError as e:
        raise HTTPException(status_code=409, detail=str(e))


@app.put("/api/plans/{plan_id}", response_model=Plan)
def update_plan(plan_id: str, plan_in: PlanIn, storage: Storage = Depends(get_storage)):
    try:
        return storage.update_plan(plan_id, plan_in)
    except KeyError:
        raise HTTPException(status_code=404, detail="企画が見つかりません")
    except PlanLockedError as e:
        raise HTTPException(status_code=409, detail=str(e))


@app.get("/api/plans")
def list_plans(storage: Storage = Depends(get_storage)):
    return [
        {**p.model_dump(mode="json"), "locked": storage.is_locked(p)} for p in storage.list_plans()
    ]


@app.get("/api/plans/{plan_id}")
def get_plan(plan_id: str, storage: Storage = Depends(get_storage)):
    plan = _load_plan(storage, plan_id)
    return {
        **plan.model_dump(mode="json"),
        "locked": storage.is_locked(plan),
        "integrity_ok": storage.verify_plan(plan),
    }


# ---------- フェーズ2＋3：反響を入れてAI分析 ----------
@app.post("/api/plans/{plan_id}/analyze", response_model=AnalysisRecord)
def analyze(
    plan_id: str,
    reactions: ReactionsIn,
    storage: Storage = Depends(get_storage),
    analyzer: Analyzer = Depends(get_analyzer),
):
    plan = _load_plan(storage, plan_id)
    if not storage.verify_plan(plan):
        raise HTTPException(status_code=409, detail="登録後に狙いが書き換えられた形跡があります")

    posts, masked_count = sanitize_posts(reactions.posts)
    if not posts:
        raise HTTPException(status_code=422, detail="分析できる投稿がありません")

    mention_counts = count_mentions(posts, plan.selling_points)
    try:
        result = analyzer.analyze(plan, reactions.announcement_text, posts, mention_counts)
    except AnalysisError as e:
        raise HTTPException(status_code=502, detail=str(e))

    record = AnalysisRecord(
        plan_id=plan.id,
        analyzed_at=datetime.now(timezone.utc),
        post_count=len(posts),
        masked_count=masked_count,
        mention_counts=mention_counts,
        result=result,
    )
    storage.save_analysis(record)
    return record


@app.get("/api/plans/{plan_id}/analysis", response_model=AnalysisRecord)
def get_analysis(plan_id: str, storage: Storage = Depends(get_storage)):
    try:
        return storage.get_analysis(plan_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="まだ分析していません")


@app.get("/api/plans/{plan_id}/report.md", response_class=PlainTextResponse)
def get_report(plan_id: str, storage: Storage = Depends(get_storage)):
    plan = _load_plan(storage, plan_id)
    try:
        record = storage.get_analysis(plan_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="まだ分析していません")
    return PlainTextResponse(to_markdown(plan, record), media_type="text/markdown; charset=utf-8")


def _load_plan(storage: Storage, plan_id: str) -> Plan:
    try:
        return storage.get_plan(plan_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="企画が見つかりません")

"""企画と分析結果をJSONファイルに保存する（DB不要の最小構成）。

『後出しジャンケン』防止のルール：
・企画は開催開始日時（event_start）を過ぎたら上書き不可
・登録内容のハッシュを保存し、後から書き換えられていないか検証できる
"""

import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .schemas import AnalysisRecord, Plan, PlanIn


class PlanLockedError(Exception):
    """開催開始後に狙いを書き換えようとしたときのエラー。"""


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _aware(dt: datetime) -> datetime:
    """タイムゾーンなしの日時はUTCとして扱う（比較エラー防止）。"""
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def compute_hash(plan_in: PlanIn) -> str:
    # sort_keys=True で毎回同じ文字列になるようにする
    payload = json.dumps(plan_in.model_dump(mode="json"), sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class Storage:
    def __init__(self, base_dir: Path):
        self.plans_dir = base_dir / "plans"
        self.analyses_dir = base_dir / "analyses"
        self.plans_dir.mkdir(parents=True, exist_ok=True)
        self.analyses_dir.mkdir(parents=True, exist_ok=True)

    # ---------- 企画 ----------
    def create_plan(self, plan_in: PlanIn) -> Plan:
        if _aware(plan_in.event_start) <= _now():
            raise PlanLockedError("開催開始後の登録はできません（狙いは開催前に登録してください）")
        plan = Plan(
            **plan_in.model_dump(),
            id=uuid.uuid4().hex[:12],
            registered_at=_now(),
            content_hash=compute_hash(plan_in),
        )
        self._write_plan(plan)
        return plan

    def update_plan(self, plan_id: str, plan_in: PlanIn) -> Plan:
        current = self.get_plan(plan_id)
        if _aware(current.event_start) <= _now():
            raise PlanLockedError("開催開始後は狙いを編集できません（後出しジャンケン防止）")
        if _aware(plan_in.event_start) <= _now():
            raise PlanLockedError("開催日時を過去に変更することはできません")
        plan = Plan(
            **plan_in.model_dump(),
            id=plan_id,
            registered_at=_now(),
            content_hash=compute_hash(plan_in),
        )
        self._write_plan(plan)
        return plan

    def get_plan(self, plan_id: str) -> Plan:
        path = self._plan_path(plan_id)
        if not path.exists():
            raise KeyError(plan_id)
        return Plan.model_validate_json(path.read_text(encoding="utf-8"))

    def list_plans(self) -> list[Plan]:
        plans = [
            Plan.model_validate_json(p.read_text(encoding="utf-8"))
            for p in self.plans_dir.glob("*.json")
        ]
        return sorted(plans, key=lambda p: p.registered_at, reverse=True)

    def verify_plan(self, plan: Plan) -> bool:
        """保存後にファイルが直接書き換えられていないか確認する。"""
        plan_in = PlanIn(**plan.model_dump(include=set(PlanIn.model_fields)))
        return compute_hash(plan_in) == plan.content_hash

    def is_locked(self, plan: Plan) -> bool:
        return _aware(plan.event_start) <= _now()

    # ---------- 分析結果 ----------
    def save_analysis(self, record: AnalysisRecord) -> None:
        path = self.analyses_dir / f"{record.plan_id}.json"
        path.write_text(record.model_dump_json(indent=2), encoding="utf-8")

    def get_analysis(self, plan_id: str) -> AnalysisRecord:
        path = self.analyses_dir / f"{plan_id}.json"
        if not path.exists():
            raise KeyError(plan_id)
        return AnalysisRecord.model_validate_json(path.read_text(encoding="utf-8"))

    # ---------- 内部 ----------
    def _plan_path(self, plan_id: str) -> Path:
        # パストラバーサル対策：英数字のIDだけ許可
        if not plan_id.isalnum():
            raise KeyError(plan_id)
        return self.plans_dir / f"{plan_id}.json"

    def _write_plan(self, plan: Plan) -> None:
        self._plan_path(plan.id).write_text(plan.model_dump_json(indent=2), encoding="utf-8")

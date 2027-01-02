from collections.abc import Sequence
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Plan


class PlanRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, plan: Plan) -> Plan:
        self.db.add(plan)
        self.db.flush()  # sends the INSERT so plan.id is set; the service commits
        return plan

    def get_by_id(self, plan_id: int) -> Optional[Plan]:
        return self.db.get(Plan, plan_id)

    def list(self, limit: int = 50, offset: int = 0) -> Sequence[Plan]:
        query = select(Plan).order_by(Plan.id).limit(limit).offset(offset)
        return self.db.scalars(query).all()

    def update(self, plan: Plan, changes: dict) -> Plan:
        for field, value in changes.items():
            setattr(plan, field, value)
        self.db.flush()
        return plan

import json
import random
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func, select
from . import models

def get_current_load(db: Session, operator_id: int) -> int:
    q = db.query(func.count(models.Contact.id)).filter(
        models.Contact.operator_id == operator_id,
        models.Contact.is_closed == False
    )
    return int(q.scalar() or 0)

def eligible_operators(db: Session, source_id: int) -> List[Tuple[models.Operator, int]]:
    items = (
        db.query(models.Operator, models.OperatorSource.weight)
        .join(models.OperatorSource, models.Operator.id == models.OperatorSource.operator_id)
        .filter(models.OperatorSource.source_id == source_id)
        .all()
    )
    result = []
    for op, weight in items:
        if not op.active:
            continue
        if weight is None or weight <= 0:
            continue
        load = get_current_load(db, op.id)
        if op.load_limit is not None and load >= op.load_limit:
            continue
        result.append((op, int(weight)))
    return result

def pick_operator(db: Session, source_id: int) -> Optional[models.Operator]:
    candidates = eligible_operators(db, source_id)
    if not candidates:
        return None
    ops = [op for op, _ in candidates]
    weights = [w for _, w in candidates]
    chosen = random.choices(ops, weights=weights, k=1)[0]
    return chosen

def find_or_create_lead(db: Session, external_id: str) -> models.Lead:
    lead = db.query(models.Lead).filter(models.Lead.external_id == external_id).first()
    if lead:
        return lead
    lead = models.Lead(external_id=external_id)
    db.add(lead)
    db.flush()
    return lead

def create_contact(db: Session, external_id: str, source_id: int, payload: Optional[dict]) -> models.Contact:
    lead = find_or_create_lead(db, external_id)
    operator = pick_operator(db, source_id)
    payload_str = json.dumps(payload) if payload is not None else None
    contact = models.Contact(
        lead_id=lead.id,
        source_id=source_id,
        operator_id=operator.id if operator else None,
        payload=payload_str,
    )
    db.add(contact)
    db.flush()
    db.refresh(contact)
    return contact



from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Dict, Any
from .database import Base, engine, get_db
from . import models, schemas, service

app = FastAPI(title="Mini CRM")

Base.metadata.create_all(bind=engine)

@app.post("/operators", response_model=schemas.OperatorOut)
def create_operator(payload: schemas.OperatorCreate, db: Session = Depends(get_db)):
    exists = db.query(models.Operator).filter(models.Operator.name == payload.name).first()
    if exists:
        raise HTTPException(status_code=400, detail="operator exists")
    op = models.Operator(name=payload.name, active=payload.active, load_limit=payload.load_limit)
    db.add(op)
    db.commit()
    db.refresh(op)
    current_load = service.get_current_load(db, op.id)
    return schemas.OperatorOut(id=op.id, name=op.name, active=op.active, load_limit=op.load_limit, current_load=current_load)

@app.get("/operators", response_model=List[schemas.OperatorOut])
def list_operators(db: Session = Depends(get_db)):
    ops = db.query(models.Operator).all()
    result = []
    for op in ops:
        current_load = service.get_current_load(db, op.id)
        result.append(schemas.OperatorOut(id=op.id, name=op.name, active=op.active, load_limit=op.load_limit, current_load=current_load))
    return result

@app.patch("/operators/{operator_id}", response_model=schemas.OperatorOut)
def update_operator(operator_id: int, payload: schemas.OperatorUpdate, db: Session = Depends(get_db)):
    op = db.query(models.Operator).get(operator_id)
    if not op:
        raise HTTPException(status_code=404, detail="not found")
    if payload.active is not None:
        op.active = payload.active
    if payload.load_limit is not None:
        op.load_limit = payload.load_limit
    db.commit()
    db.refresh(op)
    current_load = service.get_current_load(db, op.id)
    return schemas.OperatorOut(id=op.id, name=op.name, active=op.active, load_limit=op.load_limit, current_load=current_load)

@app.post("/sources", response_model=schemas.SourceOut)
def create_source(payload: schemas.SourceCreate, db: Session = Depends(get_db)):
    exists = db.query(models.Source).filter(models.Source.name == payload.name).first()
    if exists:
        raise HTTPException(status_code=400, detail="source exists")
    src = models.Source(name=payload.name)
    db.add(src)
    db.commit()
    db.refresh(src)
    return src

@app.get("/sources", response_model=List[schemas.SourceOut])
def list_sources(db: Session = Depends(get_db)):
    return db.query(models.Source).all()

@app.put("/sources/{source_id}/weights")
def set_source_weights(source_id: int, payload: schemas.SourceWeightsUpdate, db: Session = Depends(get_db)):
    src = db.query(models.Source).get(source_id)
    if not src:
        raise HTTPException(status_code=404, detail="not found")
    db.query(models.OperatorSource).filter(models.OperatorSource.source_id == source_id).delete()
    for item in payload.items:
        op = db.query(models.Operator).get(item.operator_id)
        if not op:
            raise HTTPException(status_code=400, detail=f"operator {item.operator_id} not found")
        if item.weight <= 0:
            continue
        db.add(models.OperatorSource(operator_id=item.operator_id, source_id=source_id, weight=item.weight))
    db.commit()
    return {"status": "ok"}

@app.get("/sources/{source_id}/weights", response_model=List[schemas.WeightItem])
def get_source_weights(source_id: int, db: Session = Depends(get_db)):
    pairs = db.query(models.OperatorSource).filter(models.OperatorSource.source_id == source_id).all()
    return [schemas.WeightItem(operator_id=p.operator_id, weight=p.weight) for p in pairs]

@app.post("/contacts", response_model=schemas.ContactOut)
def register_contact(payload: schemas.ContactCreate, db: Session = Depends(get_db)):
    src = db.query(models.Source).get(payload.source_id)
    if not src:
        raise HTTPException(status_code=400, detail="source not found")
    contact = service.create_contact(db, payload.lead_external_id, payload.source_id, payload.payload)
    db.commit()
    db.refresh(contact)
    return contact

@app.patch("/contacts/{contact_id}/close", response_model=schemas.ContactOut)
def close_contact(contact_id: int, db: Session = Depends(get_db)):
    c = db.query(models.Contact).get(contact_id)
    if not c:
        raise HTTPException(status_code=404, detail="not found")
    c.is_closed = True
    db.commit()
    db.refresh(c)
    return c

@app.get("/leads", response_model=List[schemas.LeadOut])
def list_leads(db: Session = Depends(get_db)):
    leads = db.query(models.Lead).all()
    return leads

@app.get("/reports/distribution")
def distribution(db: Session = Depends(get_db)):
    per_operator = (
        db.query(models.Operator.name, func.count(models.Contact.id))
        .outerjoin(models.Contact, models.Contact.operator_id == models.Operator.id)
        .group_by(models.Operator.id)
        .all()
    )
    per_source = (
        db.query(models.Source.name, func.count(models.Contact.id))
        .outerjoin(models.Contact, models.Contact.source_id == models.Source.id)
        .group_by(models.Source.id)
        .all()
    )
    open_by_operator = (
        db.query(models.Operator.name, func.count(models.Contact.id))
        .join(models.Contact, models.Contact.operator_id == models.Operator.id)
        .filter(models.Contact.is_closed == False)
        .group_by(models.Operator.id)
        .all()
    )
    return {
        "per_operator": [{"name": n, "count": int(c)} for n, c in per_operator],
        "per_source": [{"name": n, "count": int(c)} for n, c in per_source],
        "open_by_operator": [{"name": n, "count": int(c)} for n, c in open_by_operator],
    }



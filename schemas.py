from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel

class OperatorCreate(BaseModel):
    name: str
    active: bool = True
    load_limit: int = 10

class OperatorUpdate(BaseModel):
    active: Optional[bool] = None
    load_limit: Optional[int] = None

class OperatorOut(BaseModel):
    id: int
    name: str
    active: bool
    load_limit: int
    current_load: int
    class Config:
        from_attributes = True

class SourceCreate(BaseModel):
    name: str

class SourceOut(BaseModel):
    id: int
    name: str
    class Config:
        from_attributes = True

class WeightItem(BaseModel):
    operator_id: int
    weight: int

class SourceWeightsUpdate(BaseModel):
    items: List[WeightItem]

class ContactCreate(BaseModel):
    lead_external_id: str
    source_id: int
    payload: Optional[Dict[str, Any]] = None

class ContactOut(BaseModel):
    id: int
    lead_id: int
    source_id: int
    operator_id: Optional[int] = None
    created_at: datetime
    is_closed: bool
    payload: Optional[str] = None
    class Config:
        from_attributes = True

class LeadOut(BaseModel):
    id: int
    external_id: str
    contacts: List[ContactOut]
    class Config:
        from_attributes = True

class DistributionItem(BaseModel):
    key: str
    count: int



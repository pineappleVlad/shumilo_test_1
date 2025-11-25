from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, UniqueConstraint, DateTime, Text
from sqlalchemy.orm import relationship
from .database import Base

class Operator(Base):
    __tablename__ = "operators"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    active = Column(Boolean, default=True, nullable=False)
    load_limit = Column(Integer, default=10, nullable=False)
    contacts = relationship("Contact", back_populates="operator")
    weights = relationship("OperatorSource", back_populates="operator", cascade="all, delete-orphan")

class Lead(Base):
    __tablename__ = "leads"
    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String, unique=True, index=True, nullable=False)
    contacts = relationship("Contact", back_populates="lead")

class Source(Base):
    __tablename__ = "sources"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    weights = relationship("OperatorSource", back_populates="source", cascade="all, delete-orphan")
    contacts = relationship("Contact", back_populates="source")

class OperatorSource(Base):
    __tablename__ = "operator_sources"
    id = Column(Integer, primary_key=True, index=True)
    operator_id = Column(Integer, ForeignKey("operators.id", ondelete="CASCADE"), nullable=False)
    source_id = Column(Integer, ForeignKey("sources.id", ondelete="CASCADE"), nullable=False)
    weight = Column(Integer, nullable=False)
    operator = relationship("Operator", back_populates="weights")
    source = relationship("Source", back_populates="weights")
    __table_args__ = (UniqueConstraint("operator_id", "source_id", name="uq_operator_source"),)

class Contact(Base):
    __tablename__ = "contacts"
    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="CASCADE"), nullable=False)
    source_id = Column(Integer, ForeignKey("sources.id", ondelete="CASCADE"), nullable=False)
    operator_id = Column(Integer, ForeignKey("operators.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    is_closed = Column(Boolean, default=False, nullable=False)
    payload = Column(Text, nullable=True)
    lead = relationship("Lead", back_populates="contacts")
    source = relationship("Source", back_populates="contacts")
    operator = relationship("Operator", back_populates="contacts")



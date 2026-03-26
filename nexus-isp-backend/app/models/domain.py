import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, JSON, Float, Date
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base

class Tenant(Base):
    __tablename__ = "tenants"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    ixc_token = Column(String(255))
    ixc_domain = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)

    clients = relationship("Client", back_populates="tenant")

class Client(Base):
    __tablename__ = "clients"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"))
    cpf_cnpj = Column(String(20), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    erp_client_id = Column(String(50), nullable=False)
    phone_number = Column(String(20), index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    tenant = relationship("Tenant", back_populates="clients")

class MassOutage(Base):
    __tablename__ = "mass_outages"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"))
    element_type = Column(String(50), nullable=False)
    element_name = Column(String(255), nullable=False)
    status = Column(String(50), default='ACTIVE')
    affected_clients_count = Column(Integer, default=0)
    expected_resolution = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime)

class ChatSession(Base):
    __tablename__ = "chat_sessions"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"))
    client_id = Column(UUID(as_uuid=True), ForeignKey("clients.id"))
    phone_number = Column(String(20), nullable=False)
    status = Column(String(50), default='OPEN')
    context = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"))
    client_id = Column(UUID(as_uuid=True), ForeignKey("clients.id"))
    erp_ticket_id = Column(String, nullable=True) 
    subject = Column(String)
    status = Column(String, default="OPEN") 
    priority = Column(String, default="MEDIUM")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"))
    client_id = Column(UUID(as_uuid=True), ForeignKey("clients.id"))
    erp_invoice_id = Column(String) # ID da Fatura no IXC
    amount = Column(Float)
    due_date = Column(Date)
    status = Column(String, default="OPEN") # OPEN, PAID, OVERDUE
    barcode = Column(String, nullable=True) # Código de Barras
    pix_emv = Column(String, nullable=True) # PIX Copia e Cola
    created_at = Column(DateTime, default=datetime.utcnow)    
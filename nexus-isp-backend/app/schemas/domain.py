from pydantic import BaseModel, UUID4, ConfigDict
from typing import Optional
from datetime import datetime

class TenantBase(BaseModel):
    name: str
    ixc_domain: Optional[str] = None

class TenantResponse(TenantBase):
    id: UUID4
    created_at: datetime
    model_config = ConfigDict(from_attributes=True) # Antigo orm_mode=True

class ClientBase(BaseModel):
    cpf_cnpj: str
    name: str
    erp_client_id: str
    phone_number: Optional[str] = None

class ClientResponse(ClientBase):
    id: UUID4
    tenant_id: UUID4
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
from pydantic import BaseModel, Field
from datetime import datetime
from decimal import Decimal

class Fatura(BaseModel):
    nome_da_empresa:str
    matricula: str
    n_fatura:str
    referencia:str
    emissao: datetime
    vencimento: datetime
    valor_total: Decimal
    linha_pagamento: str = Field(min_length=47, max_length=48)
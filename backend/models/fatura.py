from pydantic import BaseModel, Field
from datetime import date
from decimal import Decimal

class Fatura(BaseModel):
    nome_da_empresa:str
    matricula: str
    n_fatura:str
    referencia:str
    emissao: date
    vencimento: date
    valor_total: Decimal
    linha_pagamento: str = Field(min_length=47, max_length=48)
    paga: bool = False
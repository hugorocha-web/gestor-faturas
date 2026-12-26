from backend.repositories.faturas import verificar_existencia, inserir_fatura, remover_fatura, listar_fatura, atualizar_pagamento
from pydantic import BaseModel

def cadastrar_fatura(fatura):
    result = verificar_existencia(fatura.nome_da_empresa, fatura.matricula, fatura.n_fatura)


    if not result:
        dados = fatura.model_dump(mode="json")
        inserir_fatura(dados)


def remover_faturas(id):
    return remover_fatura(id)


def listar_faturas():
    faturas = listar_fatura()
    return faturas

def atualizar_pago(id, valor):
    atualizar_pagamento(id, valor)
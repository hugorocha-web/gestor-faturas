from backend.repositories.faturas import verificar_existencia, inserir_fatura, remover_fatura, listar_fatura, atualizar_pagamento, encontrar_fatura
from pydantic import BaseModel
from backend.services.notificacoes import notificar_nova_fatura

def cadastrar_fatura(fatura):
    result = verificar_existencia(fatura.nome_da_empresa, fatura.matricula, fatura.n_fatura)


    if not result:
        notificar_nova_fatura(fatura)
        dados = fatura.model_dump(mode="json")
        inserir_fatura(dados)


def remover_faturas(id):
    return remover_fatura(id)


def listar_faturas():
    faturas = listar_fatura()
    return faturas

def atualizar_pago(id, valor):
    return atualizar_pagamento(id, valor)

def encontrar_fatura_porid(id):
    return encontrar_fatura(id)
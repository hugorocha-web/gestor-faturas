from backend.database import db
from bson.objectid import ObjectId

colecao = db["faturas"]

def verificar_existencia(nome_empresa, matricula, n_fatura):
    filtro = {
        "nome_da_empresa": nome_empresa,
        "matricula": matricula,
        "n_fatura": n_fatura,
    }
    if colecao.find_one(filtro) is not None:
        return True
    else:
        return False


def inserir_fatura(fatura):
    result = colecao.insert_one(fatura)

def remover_fatura(id):
    result = colecao.delete_one({"_id": ObjectId(id)})
    if result.deleted_count == 1:
        return 200
    else:
        return 404


def listar_fatura():
    faturas = list(colecao.find())

    for fatura in faturas:
        fatura["_id"]=str(fatura["_id"])
    return faturas

def atualizar_pagamento(id, valor):
    resultado = colecao.update_one(
        {"_id": ObjectId(id)},  # Filtro pelo ID convertido
        {"$set": {"paga": valor}}     # Atualiza APENAS o campo 'bio'
    )
    if resultado.modified_count > 0:
        return 200
    else:
        return 404

def encontrar_fatura(id):
    result = colecao.find_one({"_id": ObjectId(id)})
    if result:
        result["_id"]=str(result["_id"])
        return result
    else:
        return 404
from backend.database import db


colecao = db["inscricoes"]


def salvar_inscricao(inscricao):
    result = colecao.update_one(
        {"endpoint": inscricao["endpoint"]},
        {"$set": inscricao},
        upsert=True
    )

def listar_inscricoes():
    inscricoes = list(colecao.find())

    for i in inscricoes:
        i["_id"]=str(i["_id"])
    return inscricoes

def remover_inscricoes(endpoint):
    result = colecao.delete_one({"endpoint": endpoint})
    if result.deleted_count == 1:
        return 200
    else:
        return 404
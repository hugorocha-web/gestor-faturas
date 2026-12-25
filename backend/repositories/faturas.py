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
        print("Documento excluído com sucesso!")
    else:
        print("Nenhum documento encontrado com esse filtro.")



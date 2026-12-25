from backend.repositories.faturas import verificar_existencia, inserir_fatura
from pydantic import BaseModel

def cadastrar_fatura(fatura):
    result = verificar_existencia(fatura.nome_da_empresa, fatura.matricula, fatura.n_fatura)


    if not result:
        dados = fatura.model_dump(mode="json")
        inserir_fatura(dados)
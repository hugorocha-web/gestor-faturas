from backend.integrations.gmail import autenticar, listar_emails, pegarfatura
from backend.parsers.aguas import extrair_dados_fatura_aguasdopiaui
from backend.models.fatura import Fatura
from backend.services.faturas import cadastrar_fatura

def importar_faturas():
    service = autenticar()
    ids = listar_emails(service)
    for id in ids:
        pegarfatura(service, id)

        dados = extrair_dados_fatura_aguasdopiaui()
        print(dados)

        fatura = Fatura.model_validate(dados)
        cadastrar_fatura(fatura)
        print(fatura)
from backend.integrations.gmail import autenticar, listar_emails, pegarfatura
from backend.parsers.aguas import extrair_dados_fatura_aguasdopiaui
from backend.models.fatura import Fatura
from backend.services.faturas import cadastrar_fatura
import pymupdf

def importar_faturas():
    print("Iniciando importação")
    service = autenticar()
    print("Autenticação concluída")
    ids = listar_emails(service)
    print("IDs encontrados:", ids)
    for id in ids:
        pegarfatura(service, id)
        nome = identificar_concessionaria()
        if nome == 'aguas':
            dados = extrair_dados_fatura_aguasdopiaui()
        
        print(dados)

        fatura = Fatura.model_validate(dados)
        cadastrar_fatura(fatura)
        print(fatura)


def identificar_concessionaria():
    doc = pymupdf.open("fatura.pdf")
    texto_completo = ""
    for pagina in doc:
        texto_completo += pagina.get_text().lower()
    doc.close()
    
    
    
    if "águas do piauí spe s.a." in texto_completo:
        return 'aguas'
    else:
        return None
    


if __name__ == "__main__":
    importar_faturas()
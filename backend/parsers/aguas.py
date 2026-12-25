import pymupdf
import re
from datetime import datetime
def localizar_campo():
    pass

def extrair_dados_fatura_aguasdopiaui():
    doc = pymupdf.open("fatura.pdf")

    texto_completo = ""
    for pagina in doc:
        texto_completo += pagina.get_text()

    page = doc[0]
    words = page.get_text("words")
    vencimentos = []
    for palavra in words:
        if palavra[4]=='VENCIMENTO':
            vencimentos.append(palavra)
    palavras = []
    for vencimento in vencimentos:
        for palavra in words:
            if abs(palavra[0] - vencimento[0])<5 and (palavra[1] - vencimento[1]>0 and palavra[1] - vencimento[1]<20):
                palavras.append(palavra)
    vencimento = []

    for v in palavras:
        valido = re.fullmatch(r"\d{2}/\d{2}/\d{4}", v[4])
        if valido:
            vencimento.append(valido.group())
    vencimento_unico = set(vencimento)

    if len(vencimento_unico) == 0:
        print('erro, não encontrei datas de vencimento!')
    elif len(vencimento_unico)==1:
        print('vencimento encontrado!')
        dataVencimento = str(next(iter(vencimento_unico)))
        objeto_data = datetime.strptime(dataVencimento, "%d/%m/%Y").date()
    else:
        print('mais de um vencimento encontrado!')

    print(objeto_data)
    




    #valor = re.search(r"R\$\s\d+,\d{2}", texto_completo)
    #print(valor.group())
    #datas = re.findall(r"\d{2}/\d{2}/\d{4}", texto_completo)
    #print(datas)
    #doc.close()

extrair_dados_fatura_aguasdopiaui()
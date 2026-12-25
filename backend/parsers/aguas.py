import pymupdf
import re
from datetime import datetime



def localizar_campo(todas_palavras, palavra_procurada, padrao, tolerancia_x, tolerancia_y):

    words = todas_palavras

    palavrasReferencias = []
    for palavra in words:
        if palavra[4]==palavra_procurada:
            palavrasReferencias.append(palavra)
    valoresencontrados = []
    for palavraReferencia in palavrasReferencias:
        for palavra in words:
            if abs(palavra[0] - palavraReferencia[0])<tolerancia_x and (palavra[1] - palavraReferencia[1]>0 and palavra[1] - palavraReferencia[1]<tolerancia_y):
                valoresencontrados.append(palavra)
    valores_encontrados_validados = []

    for v in valoresencontrados:
        valido = re.fullmatch(padrao, v[4])
        if valido:
            valores_encontrados_validados.append(valido.group())
    valores_encontrados_validados_set = set(valores_encontrados_validados)

    return valores_encontrados_validados_set


def extrair_vencimento(words):
    vencimento_unico = localizar_campo(words, "VENCIMENTO", r"\d{2}/\d{2}/\d{4}", 5, 20)

    if len(vencimento_unico) == 0:
        print('erro, não encontrei datas de vencimento!')
        return None
    elif len(vencimento_unico)==1:
        print('vencimento encontrado!')
        dataVencimento = str(next(iter(vencimento_unico)))
        objeto_data = datetime.strptime(dataVencimento, "%d/%m/%Y").date()
    else:
        print('mais de um vencimento encontrado!')
        return None

    return objeto_data

def extrair_referencia(words):

    referencia = localizar_campo(words, "REFERÊNCIA", r"\d{2}/\d{4}", 6, 20)

    if len(referencia) == 0:
        print('erro, não encontrei datas de vencimento!')
        return None
    elif len(referencia)==1:
        print('vencimento encontrado!')
        referencia = str(next(iter(referencia)))
    else:
        print('mais de um vencimento encontrado!')
        return None
    
    return referencia

    
def extrair_emissao(words):
    vencimento_unico = localizar_campo(words, "VENCIMENTO", r"\d{2}/\d{2}/\d{4}", 5, 20)
    
    if len(vencimento_unico) == 0:
        print('erro, não encontrei datas de vencimento!')
        return None
    elif len(vencimento_unico)==1:
        print('vencimento encontrado!')
        dataVencimento = str(next(iter(vencimento_unico)))
        objeto_data = datetime.strptime(dataVencimento, "%d/%m/%Y").date()
    else:
        print('mais de um vencimento encontrado!')
        return None

    return objeto_data


def extrair_dados_fatura_aguasdopiaui():
    doc = pymupdf.open("fatura.pdf")

    page = doc[0]
    words = page.get_text("words")
    
    extrair_referencia(words)

    
    




    #valor = re.search(r"R\$\s\d+,\d{2}", texto_completo)
    #print(valor.group())
    #datas = re.findall(r"\d{2}/\d{2}/\d{4}", texto_completo)
    #print(datas)
    #doc.close()

extrair_dados_fatura_aguasdopiaui()
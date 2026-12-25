import pymupdf
import re
from datetime import datetime
from decimal import Decimal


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
        print('erro, não encontrei datas de referencia!')
        return None
    elif len(referencia)==1:
        print('referencia encontrada!')
        referencia = str(next(iter(referencia)))
    else:
        print('mais de uma referencia encontrado!')
        return None
    
    return referencia

    
def extrair_emissao(words):
    emissao = localizar_campo(words, "EMISSÃO", r"\d{2}/\d{2}/\d{4}", 5, 20)
    
    if len(emissao) == 0:
        print('erro, não encontrei datas de emissao!')
        return None
    elif len(emissao)==1:
        print('emissao encontrada!')
        emissao = str(next(iter(emissao)))
        emissao = datetime.strptime(emissao, "%d/%m/%Y").date()
    else:
        print('mais de uma emissao encontrada!')
        return None

    return emissao


def extrair_matricula(words):
    matricula = localizar_campo(words, "MATRÍCULA", r"\d{9}-\d", 5, 20)

    if len(matricula) == 0:
        print('erro, não encontrei a matricula!')
        return None
    elif len(matricula)==1:
        print('matricula encontrada!')
        matricula = str(next(iter(matricula)))
    else:
        print('mais de uma referencia encontrado!')
        return None
    
    return matricula


def extrair_numero_fatura(words):
    n_fatura = localizar_campo(words, "Nº", r"\d{7}", 5, 20)
    
    
    if len(n_fatura) == 0:
        print('erro, não encontrei a matricula!')
        return None
    elif len(n_fatura)==1:
        print('n_fatura encontrada!')
        n_fatura = str(next(iter(n_fatura)))
    else:
        print('mais de uma referencia encontrado!')
        return None
    
    return n_fatura


def extrair_boleto(texto):
    boleto = re.search(r"8\d{10}\s+\d(\s+\d{11}\s+\d){3}", texto).group()

    boleto = re.sub(r"\s+", "", boleto)
    
    return boleto


def extrair_valortotal(words):
    valortotal = localizar_campo(words, "TOTAL", r"\d+,\d{2}", 20, 20)
        
        
    if len(valortotal) == 0:
        print('erro, não encontrei o valor total!')
        return None
    elif len(valortotal)==1:
        print('valor total encontrado!')
        valortotal = str(next(iter(valortotal)))
    else:
        print('mais de um valortotal encontrado!')
        return None
    valor_str = valortotal
    valor_limpo = valor_str.replace(".", "").replace(",", ".")
    valor_exato = Decimal(valor_limpo)
    return valor_exato


def extrair_dados_fatura_aguasdopiaui():
    doc = pymupdf.open("fatura.pdf")

    page = doc[0]
    words = page.get_text("words")
    

    texto_completo = ""
    for pagina in doc:
        texto_completo += pagina.get_text()
    extrair_boleto(texto_completo)

    
    dados = {
        "nome_da_empresa":"aguas do piaui",
        "matricula":extrair_matricula(words),
        "n_fatura":extrair_numero_fatura(words),
        "referencia":extrair_referencia(words),
        "emissao":extrair_emissao(words),
        "vencimento":extrair_vencimento(words),
        "valor_total":extrair_valortotal(words),
        "linha_pagamento":extrair_boleto(texto_completo)
    }
    return dados

extrair_dados_fatura_aguasdopiaui()
from backend.repositories.inscricoes import salvar_inscricao, listar_inscricoes
from pywebpush import webpush
import json
from datetime import date
from backend.repositories.faturas import listar_fatura


def cadastrar_inscricao(inscricao):
    salvar_inscricao(inscricao)


def enviar_notificacao(titulo, mensagem):
    incrisoes = listar_inscricoes()
    dados_json = {
        "titulo":titulo, 
        "mensagem":mensagem
    }
    print(dados_json)
    for inscricao in incrisoes:
        resposta = webpush(
            subscription_info=inscricao,
            data=json.dumps(dados_json),
            vapid_private_key="private_key.pem",
            vapid_claims={
                "sub": "mailto:gerenciarfaturas@gmail.com"
            }
        )

        print(resposta.status_code)

def notificar_nova_fatura(fatura):
    titulo = 'Nova fatura recebida'
    mensagem = f'{fatura.nome_da_empresa} -- R${fatura.valor_total}. Vencimento em {fatura.vencimento}'
    enviar_notificacao(titulo, mensagem)

def verificar_vencimentos():
    faturas = listar_fatura()

    for fatura in faturas:
        if fatura["paga"]:
            continue
        hoje = date.today()
        vencimento = date.fromisoformat(fatura["vencimento"])

        diferenca = (vencimento - hoje).days
        if diferenca > 3:
            pass

        elif diferenca == 3:
            titulo = "Fatura próxima do vencimento"
            mensagem = f'A fatura da {fatura["nome_da_empresa"]}, no valor de R$ {fatura["valor_total"]}, vence em 3 dias.'
            enviar_notificacao(titulo, mensagem)

        elif diferenca == 1:
            titulo = "Fatura vence amanhã"
            mensagem = f'Não esqueça! A fatura da {fatura["nome_da_empresa"]}, no valor de R$ {fatura["valor_total"]}, vence amanhã.'
            enviar_notificacao(titulo, mensagem)

        elif diferenca == 0:
            titulo = "Fatura vence hoje!"
            mensagem = f'A fatura da {fatura["nome_da_empresa"]}, no valor de R$ {fatura["valor_total"]}, vence hoje.'
            enviar_notificacao(titulo, mensagem)

        elif diferenca < 0:
            titulo = "Fatura em atraso"
            mensagem = f'A fatura da {fatura["nome_da_empresa"]}, no valor de R$ {fatura["valor_total"]}, está atrasada há {abs(diferenca)} dia(s).'
            enviar_notificacao(titulo, mensagem) 

if __name__ == "__main__":
    verificar_vencimentos()
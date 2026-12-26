from backend.repositories.inscricoes import salvar_inscricao, listar_inscricoes
from pywebpush import webpush

def cadastrar_inscricao(inscricao):
    salvar_inscricao(inscricao)


def enviar_notificacao(titulo, mensagem):
    incrisoes = listar_inscricoes()
    dado_json = {
        
    }

    webpush(
        subscription_info=inscricao,
        data=dados_json,
        vapid_private_key="private_key.pem",
        vapid_claims={
            "sub": "mailto:gerenciarfaturas@gmail.com"
        }
    )
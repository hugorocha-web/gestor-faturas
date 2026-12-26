from fastapi import APIRouter
from backend.repositories.inscricoes import salvar_inscricao

router = APIRouter()

@router.post("/notificacoes/inscricao")
def cadastrar_inscricao(inscricao: dict):
    salvar_inscricao(inscricao)
from fastapi import APIRouter
from backend.services.faturas import listar_faturas, remover_faturas
from backend.services.importacao import importar_faturas


router = APIRouter()

@router.get("/faturas")
def listar():
    return listar_faturas()

@router.delete("/faturas/{id}")
def remover(id: str):
    result = remover_faturas(id)
    if result ==200:
        print('removido')
    elif result ==404:
        print('nao encontrado')

@router.post("/faturas/importar")
def importar():
    importar_faturas()
    return {"mensagem": "Importação concluída"}
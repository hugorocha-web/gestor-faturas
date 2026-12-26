from apscheduler.schedulers.background import BackgroundScheduler
from backend.services.importacao import importar_faturas
from backend.services.notificacoes import verificar_vencimentos

scheduler = BackgroundScheduler()

scheduler.add_job(importar_faturas, "interval", minutes=30)
scheduler.add_job(
    verificar_vencimentos,
    "cron",
    hour=8,
    minute=0,
    timezone="America/Sao_Paulo"
)
from apscheduler.schedulers.background import BackgroundScheduler
from backend.services.importacao import importar_faturas

scheduler = BackgroundScheduler()

scheduler.add_job(importar_faturas, "interval", minutes=30)
from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

uri = os.getenv("MONGODB_URI")

if not uri:
    raise RuntimeError("MONGODB_URI não configurada")

client = MongoClient(uri, serverSelectionTimeoutMS=10000)

db = client["gestor_faturas"]

try:
    client.admin.command("ping")
    print("MongoDB conectado com sucesso!")

except Exception as e:
    print("Erro ao conectar ao MongoDB:", e)
    raise
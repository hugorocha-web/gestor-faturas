from pymongo import MongoClient
import os
from dotenv import load_dotenv
load_dotenv()
try:
    uri = os.getenv("MONGODB_URI")


    client = MongoClient(uri)


    client.admin.command('ping')
    print("Pinged your deployment. You successfully connected to MongoDB!")
    db = client["gestor_faturas"]

except Exception as e:
    print(e)
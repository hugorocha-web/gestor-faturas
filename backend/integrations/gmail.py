import os.path
import base64
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
def autenticar():
  
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)
        
        with open("token.json", "w") as token:
            token.write(creds.to_json())
    service = build("gmail", "v1", credentials=creds)
    return service

def listar_emails(service):
    try:
      
       results = service.users().messages().list(userId='me',q="has:attachment filename:pdf").execute()["messages"]
   
       ids=[m["id"] for m in results]
       return ids
    except HttpError as error:
        print(f"An error occurred: {error}")
   

def pegarfaturas(service, ids):
  

    for message_id in ids:
        results = service.users().messages().get(userId = 'me', id=message_id).execute()
        parts = results["payload"]["parts"]
        for parte in parts:
          if parte["mimeType"] == 'application/pdf':
            
            id = parte["body"]["attachmentId"]
            dados_base64 = service.users().messages().attachments().get(userId = 'me', messageId=message_id, id=id).execute()
            
            bytes_arquivo = base64.urlsafe_b64decode(dados_base64["data"])
            with open("fatura.pdf", "wb") as arquivo:
                arquivo.write(bytes_arquivo)
    
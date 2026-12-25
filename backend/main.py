from integrations.gmail import autenticar, listar_emails, pegarfaturas


service = autenticar()

ids = listar_emails(service)

pegarfaturas(service, ids)


# Gestor de Faturas

Sistema de gerenciamento e automação de contas de consumo, desenvolvido em Python, com importação de faturas por e-mail, armazenamento em nuvem e notificações de vencimento em dispositivos móveis.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-47A248?logo=mongodb&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black)
![PWA](https://img.shields.io/badge/PWA-5A0FC8?logo=pwa&logoColor=white)

## Sobre o projeto

O Gestor de Faturas surgiu da necessidade de organizar várias contas de água e energia em um único lugar, evitando esquecimentos e facilitando a consulta aos dados de pagamento.

O sistema busca anexos PDF no Gmail, identifica a concessionária, extrai e valida as informações da fatura e registra os dados no MongoDB. A interface web permite acompanhar os vencimentos, consultar os valores e marcar as contas como pagas. As notificações Web Push avisam sobre novas faturas e vencimentos.

A primeira versão possui suporte à **Águas do Piauí** e foi testada em um ambiente hospedado na DadoCloud e em um iPhone. A integração com a Equatorial Energia está prevista para uma versão futura.

## Funcionalidades

- Importação automática de faturas do Gmail a cada 30 minutos.
- Autenticação OAuth 2.0 e renovação de tokens de acesso.
- Download de anexos PDF e identificação da concessionária.
- Extração de informações por texto, expressões regulares e coordenadas do PDF.
- Validação dos dados com Pydantic.
- Verificação de duplicidade antes do cadastro no banco.
- Consulta e gerenciamento de faturas por meio de uma API REST.
- Atualização manual do status de pagamento.
- Cópia da linha digitável.
- Interface responsiva e instalável como PWA.
- Notificações de novas faturas e avisos de vencimento.

## Tecnologias

| Tecnologia | Responsabilidade |
| --- | --- |
| Python | Backend e automações |
| FastAPI e Uvicorn | API REST e servidor ASGI |
| Gmail API e OAuth 2.0 | Acesso autorizado aos e-mails e anexos |
| PyMuPDF | Extração de texto e coordenadas de PDFs |
| Regex | Identificação de padrões nos documentos |
| Pydantic | Modelagem e validação dos dados |
| PyMongo e MongoDB Atlas | Persistência em banco de dados |
| APScheduler | Agendamento de tarefas |
| PyWebPush e VAPID | Envio de notificações push |
| HTML, CSS e JavaScript | Interface web |
| Service Worker e Web App Manifest | Instalação como PWA e recepção de notificações |
| DadoCloud | Hospedagem da aplicação |

## Arquitetura

O backend foi organizado em camadas para separar responsabilidades e facilitar a manutenção e a expansão do sistema.

```text
gestor-faturas/
├── backend/
│   ├── integrations/   # Comunicação com o Gmail
│   ├── parsers/        # Identificação e extração de dados dos PDFs
│   ├── models/         # Estrutura e validação das faturas
│   ├── repositories/   # Operações no MongoDB
│   ├── services/       # Regras de negócio, importação e notificações
│   ├── routes/         # Endpoints da API
│   ├── database.py     # Conexão com o banco
│   └── main.py         # Inicialização da aplicação
├── frontend/           # Interface, manifesto e Service Worker
├── requirements.txt
└── .gitignore
```

### Fluxo da importação

```mermaid
flowchart TD
    A[APScheduler] --> B[Service de importação]
    B --> C[Gmail API]
    C --> D[Download do PDF]
    D --> E[Identificação da concessionária]
    E --> F[Parser da fatura]
    F --> G[Validação com Pydantic]
    G --> H[Service de faturas]
    H --> I{Já cadastrada?}
    I -- Sim --> J[Ignorar duplicata]
    I -- Não --> K[Repository]
    K --> L[(MongoDB)]
    H -. Nova fatura cadastrada .-> M[Service de notificações]
    M --> N[Web Push]
    N --> O[Service Worker / dispositivo]
    L --> P[API FastAPI]
    P --> Q[Interface web]
```

### Notificações

O navegador solicita permissão ao usuário e cria uma inscrição Web Push. O backend armazena essa inscrição e utiliza o PyWebPush para enviar mensagens aos dispositivos cadastrados. O Service Worker recebe o evento push e apresenta a notificação.

Os avisos de vencimento consideram faturas não marcadas como pagas, com verificações para três dias antes, um dia antes, no dia do vencimento e após o vencimento.

## Como executar localmente

### Pré-requisitos

- Python 3.13 (versão utilizada na hospedagem).
- Git.
- Uma conta Google própria com Gmail API habilitada e cliente OAuth autorizado.
- Um banco MongoDB acessível.
- Um par de chaves VAPID para as notificações.

### 1. Clonar o repositório

```bash
git clone https://github.com/hugorocha-web/gestor-faturas.git
cd gestor-faturas
```

### 2. Criar o ambiente virtual

No Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

No Linux ou macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar as dependências

```bash
python -m pip install -r requirements.txt
```

### 4. Configurar o ambiente

Na raiz do projeto, crie um arquivo `.env` contendo sua própria URI de conexão:

```dotenv
MONGODB_URI=mongodb+srv://USUARIO:SENHA@SEU_CLUSTER.mongodb.net/
```

Configure o acesso ao Gmail com um cliente OAuth do tipo aplicativo para computador e salve o arquivo de credenciais como `credentials.json` na raiz. Autorize somente a caixa de e-mail destinada aos testes. A autenticação inicial gera o `token.json`, que deve conter o conjunto completo de credenciais, e não apenas o access token.

Para as notificações, gere seu próprio par de chaves VAPID, mantenha a chave privada em `private_key.pem` e configure a chave pública correspondente no JavaScript do frontend. A chave pública e a privada precisam pertencer ao mesmo par.

Os arquivos de configuração privada não estão incluídos no repositório. Na hospedagem, a inicialização pode receber os arquivos de credenciais e a chave privada pelas variáveis `GMAIL_CREDENTIALS_JSON`, `GMAIL_TOKEN_JSON` e `VAPID_PRIVATE_KEY`.

### 5. Iniciar a aplicação

```bash
python -m uvicorn backend.main:app --reload
```

- Aplicação local: [http://localhost:8000](http://localhost:8000)
- Documentação interativa da API: [http://localhost:8000/docs](http://localhost:8000/docs)

### 6. Executar uma importação manual

Com o ambiente virtual ativo e a partir da raiz do projeto:

```bash
python -c "from backend.services.importacao import importar_faturas; importar_faturas()"
```

Evite executar uma importação manual simultaneamente à importação agendada, pois a versão atual utiliza um arquivo PDF temporário compartilhado.

## Segurança e privacidade

Este é um projeto pessoal de aprendizado e demonstração. A versão atual não possui autenticação de usuários nas rotas da API. Portanto, não deve ser disponibilizada publicamente com dados pessoais ou faturas reais sem proteção de acesso.

Use dados fictícios nos testes, mantenha tokens, senhas, documentos e chaves privadas fora do Git e restrinja as permissões da conta de e-mail e do banco de dados. Em produção, as notificações Web Push e o Service Worker devem utilizar HTTPS.

O sistema não realiza pagamentos: apenas organiza as faturas e permite consultar a linha digitável e registrar manualmente o status.

## Próximas melhorias

- [ ] Suporte à Equatorial Energia.
- [ ] Visualização dos PDFs originais.
- [ ] Autenticação e autorização na API.
- [ ] Tratamento de falhas por fatura e inscrições push expiradas.
- [ ] Prevenção de concorrência durante importações.
- [ ] Testes automatizados.

## Autor

**Hugo de Souza Rocha** — estudante de Informática e desenvolvedor do projeto.

[GitHub — hugorocha-web](https://github.com/hugorocha-web)

O backend foi desenvolvido como projeto de aprendizado, com pesquisa, experimentação e orientação de IA. O frontend contou com assistência de IA na implementação visual e na integração com a API.

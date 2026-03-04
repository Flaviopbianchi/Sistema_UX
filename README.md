# Sistema UX — Clarity Dashboard

Dashboard interativo que conecta à API do **Microsoft Clarity** e exibe insights de comportamento de usuários do seu projeto.

## Funcionalidades

- Métricas gerais: sessões, usuários, pageviews, bounce rate, duração média
- Tendência diária de sessões e usuários
- Breakdown por dispositivo (mobile, desktop, tablet)
- Indicadores de UX: rage clicks, dead clicks, erros JS, scroll depth
- Top páginas por sessões
- Breakdown por navegador
- Modo demonstração com dados realistas (sem precisar de credenciais)

## Instalação

```bash
# Instale as dependências
pip install -r requirements.txt

# Configure suas credenciais
cp .env.example .env
# Edite o .env com seu Project ID e Bearer Token
```

## Como obter as credenciais do Clarity

### 1. Project ID

1. Acesse [clarity.microsoft.com](https://clarity.microsoft.com)
2. Selecione seu projeto
3. O ID aparece na URL: `clarity.microsoft.com/projects/view/{PROJECT_ID}`

### 2. Bearer Token

**Opção rápida (token temporário do browser):**
1. Abra o Clarity no browser e faça login
2. Abra o DevTools (F12) → aba **Network**
3. Recarregue a página
4. Filtre as requisições por `clarity.ms/export-data`
5. Clique em qualquer requisição → Headers → copie o valor de `Authorization: Bearer ...`

**Opção permanente (Azure AD App Registration):**
1. No [Azure Portal](https://portal.azure.com), crie um App Registration
2. Adicione a permissão: `https://clarity.microsoft.com/user_impersonation`
3. Gere o token via OAuth 2.0 client credentials flow

## Executar

```bash
streamlit run app.py
```

A dashboard abrirá em `http://localhost:8501`.

Você também pode preencher as credenciais diretamente na sidebar da dashboard, sem precisar do arquivo `.env`.

## Estrutura do projeto

```
Sistema_UX/
├── app.py              # Dashboard Streamlit (UI + gráficos)
├── clarity_client.py   # Cliente da API do Clarity + dados demo
├── requirements.txt    # Dependências Python
├── .env.example        # Template de credenciais
└── .gitignore          # Ignora .env e arquivos sensíveis
```

# CrewAI + FastAPI: Monitoramento Real-Time via WebSockets

Este repositório é um **exemplo mínimo** e funcional de como integrar o **CrewAI** com **FastAPI** e **WebSockets**.

O objetivo é demonstrar como extrair "o que está acontecendo" dentro da execução do CrewAI (pensamentos dos agentes, uso de ferramentas e validações de tasks) e exibir esses logs em tempo real numa interface web, sem bloquear a API.

## 🚀 Funcionalidades Demonstradas

*   **WebSockets em Background:** Execução do Crew em *threads* separadas (`BackgroundTasks`) mantendo a comunicação do WebSocket ativa.
*   **Callbacks Personalizados:** Uso de *Factories* (Closures) para injetar o **nome do agente** nos logs de `[STEP]`.
*   **Guardrails Monitoráveis:** Implementação de validação de dados nas Tasks (via `guardrail=`) com logs visuais de ✅ Sucesso ou ❌ Falha enviados ao cliente.
*   **Ponte Sync-to-Async:** Solução para emitir eventos de dentro do código síncrono do CrewAI para o canal assíncrono do FastAPI (`asgiref`).

## 🛠️ Pré-requisitos

*   Python `>=3.10`
*   Recomendado o uso do gerenciador de pacotes **[uv](https://github.com/astral-sh/uv)**.

## ⚙️ Configuração

1.  **Clone o repositório:**
    ```bash
    git clone https://github.com/seu-usuario/seu-repo.git
    cd seu-repo
    ```

2.  **Variáveis de Ambiente (.env):**
    Crie um arquivo `.env` na raiz do projeto. Este exemplo está configurado para usar o **Ollama** localmente, mas você pode apontar para OpenAI, Azure, etc.

    ```env
    # Exemplo para rodar com Ollama (Llama 3.2)
    MODEL=ollama/llama3.2
    API_BASE=http://localhost:11434
    
    # Se for usar OpenAI:
    # OPENAI_API_KEY=sk-...
    # MODEL=gpt-4o
    ```

## 📦 Instalação e Execução

Este projeto utiliza `pyproject.toml` e `taskipy` para gerenciamento de comandos.

### Usando `uv` (Recomendado)

O `uv` gerencia o ambiente virtual e as dependências automaticamente.

1.  **Rodar o servidor:**
    ```bash
    uv run task start
    ```

### Usando Pip padrão

1.  **Instalar dependências:**
    ```bash
    pip install .
    ```

2.  **Rodar o servidor:**
    ```bash
    task start
    ```
    *Ou manualmente: `uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload`*

---

## 🖥️ Como Usar

1.  Após iniciar o servidor, abra o navegador em: `http://localhost:8000`
2.  Digite um tópico na caixa de texto (ex: "Inteligência Artificial").
3.  Clique em **"Executar Crew"**.
4.  Observe os logs aparecerem em tempo real:
    *   🥾 **[STEP: Nome do Agente]**: Pensamento ou ação do agente.
    *   🛡️ **[TASK: Validação]**: O sistema verificando as regras (Guardrails).
    *   ✅/❌ **Guardrail**: Feedback visual se a resposta do agente passou na validação.

## 📂 Estrutura do Projeto

```text
.
├── app
│   ├── api
│   │   └── websocket.py    # Gerenciador de conexões
│   ├── crew
│   │   ├── callbacks.py    # Lógica de captura de steps e nomes de agentes
│   │   ├── guardrails.py   # Validação Pydantic com logs de WebSocket
│   │   └── runner.py       # Definição dos Agentes e Tasks
│   ├── utils
│   │   └── logger.py       # Utilitário async_to_sync
│   └── main.py             # Entrypoint FastAPI
├── pyproject.toml          # Dependências e Tasks
└── .env                    # Configuração do Modelo
```

## 📝 Notas Técnicas

A "mágica" para injetar o nome do agente no log acontece em `app/crew/callbacks.py`, onde usamos uma função que retorna outra função (Closure), capturando o nome do agente no momento da criação:

```python
step_callback=create_step_callback("Social Media Writer")
```

Para os Guardrails, usamos a mesma lógica para identificar qual Task está sendo validada no momento da execução.
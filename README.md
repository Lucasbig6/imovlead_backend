# Backend (ImovLead API)

API em **FastAPI** usando **SQLModel** + **PostgreSQL**.

## Requisitos

- Python 3.12+
- Docker + Docker Compose (para subir o Postgres)

## Variáveis de ambiente

Copie o arquivo de exemplo e ajuste se precisar:

```bash
cp .env.example .env
```

Principais variáveis:

- `DATABASE_URL` (usada pela API)
- `SQL_ECHO` (`true/false`, habilita log SQL)
- `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `POSTGRES_PORT` (usadas no `docker-compose.yml`)

## Banco de dados (Postgres via Docker)

```bash
docker compose up -d
```

O banco expõe a porta definida em `POSTGRES_PORT` (default `5433`) mapeando para `5432` do container.

## Rodar a API (local, com venv)

Dentro da pasta `backend`:

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

Endpoints úteis:

- API: `http://127.0.0.1:8000`
- Swagger: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Observações de banco

- As tabelas são criadas automaticamente no startup (ver `app/main.py`) com `SQLModel.metadata.create_all(engine)`.

## Usuários (CRUD)

Rotas (ver `app/api/routes/usuarios.py`):

- `GET /usuarios` — lista usuários
- `POST /usuarios` — cria usuário
- `GET /usuarios/{usuario_id}` — busca por id (UUID)
- `PUT /usuarios/{usuario_id}` — atualiza usuário
- `DELETE /usuarios/{usuario_id}` — remove usuário (204)

### Exemplo de payload (criar usuário)

```json
{
  "nome": "João",
  "email": "joao@email.com",
  "senha": "minha_senha_123",
  "cargo": "admin",
  "ativo": true
}
```

Notas:

- A senha **não** é retornada pela API; ela é armazenada como hash (`senha_hash`) usando `bcrypt` (`app/core/security.py`).
- Email duplicado retorna `409`.


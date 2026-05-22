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

## Paginação (padrão 20)

Os endpoints de listagem suportam:

- `skip` (default `0`) — quantos registros pular
- `limit` (default `20`, máx `100`) — quantos registros retornar

Exemplo: `GET /imoveis?skip=0&limit=20`

## Observações de banco

- As tabelas são criadas via **migrações Alembic** (não via `create_all` no startup).

### Rodar migrações

Com o Postgres rodando:

```bash
.venv/bin/alembic upgrade head
```

Para gerar novas migrações (após alterar models):

```bash
.venv/bin/alembic revision --autogenerate -m "descricao"
```

## Usuários (CRUD)

Rotas (ver `app/api/routes/usuarios.py`):

- `GET /usuarios` — lista usuários (com paginação `skip/limit`)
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

## Leads (CRUD)

Rotas (ver `app/api/routes/leads.py`):

- `GET /leads` — lista leads do usuário logado (com paginação `skip/limit`)
- `POST /leads` — cria lead (responsável = usuário logado)
- `GET /leads/{lead_id}` — busca lead por id (somente do usuário logado)
- `PUT /leads/{lead_id}` — atualiza lead (somente do usuário logado)
- `DELETE /leads/{lead_id}` — remove lead (204, somente do usuário logado)

### Exemplo de payload (criar lead)

```json
{
  "nome": "Maria",
  "email": "maria@email.com",
  "telefone": "85999990000",
  "origem": "Instagram",
  "observacao": "Quer apartamento de 2 quartos"
}
```

### Exemplo de payload (atualizar lead)

```json
{
  "status": "EM_ATENDIMENTO",
  "temperatura": "QUENTE",
  "observacao": "Agendou visita para sexta"
}
```

Notas:

- O `responsavel_id` é controlado pelo backend e não pode ser trocado via update.

## Imóveis (CRUD)

Rotas (ver `app/api/routes/imoveis.py`):

- `GET /imoveis` — lista imóveis (com filtros opcionais e paginação `skip/limit`)
- `POST /imoveis` — cria imóvel
- `GET /imoveis/{imovel_id}` — busca por id (UUID)
- `PUT /imoveis/{imovel_id}` — atualiza imóvel
- `DELETE /imoveis/{imovel_id}` — **soft delete** (preenche `deleted_at`)

### Filtros (Imóveis)

Exemplos:

- `GET /imoveis?cidade=Teresina`
- `GET /imoveis?cidade=Teresina&bairro=Centro`
- `GET /imoveis?status=DISPONIVEL&tipo=Apartamento`

## Atendimentos (CRM)

Rotas (ver `app/api/routes/atendimentos.py`):

- `GET /atendimentos` — lista atendimentos (com filtros opcionais e paginação `skip/limit`)
- `POST /atendimentos` — cria atendimento (valida `lead_id` e `imovel_id`)
- `GET /atendimentos/{atendimento_id}` — busca por id
- `PUT /atendimentos/{atendimento_id}` — atualiza atendimento (revalida `lead_id/imovel_id` quando alterados)
- `DELETE /atendimentos/{atendimento_id}` — **soft delete** (preenche `deleted_at`)
- `GET /atendimentos/{atendimento_id}/timeline` — timeline do atendimento (mensagens cronológicas)

### Filtros (Atendimentos)

Exemplos:

- `GET /atendimentos?status=EM_ATENDIMENTO`
- `GET /atendimentos?lead_id=UUID`
- `GET /atendimentos?imovel_id=UUID&responsavel_id=UUID`

### Valores permitidos (Atendimentos)

- `status`: `NOVO_LEAD`, `EM_ATENDIMENTO`, `VISITA_AGENDADA`, `VISITOU_IMOVEL`, `PROPOSTA`, `FECHADO`, `PERDIDO`

## Mensagens do Atendimento (Timeline)

Rotas (ver `app/api/routes/mensagens_atendimento.py`):

- `GET /mensagens-atendimento` — lista mensagens (com filtros, paginação `skip/limit` e ordenação por `created_at ASC`)
- `POST /mensagens-atendimento` — cria mensagem (valida atendimento; `criado_por_id` = usuário logado)
- `GET /mensagens-atendimento/{mensagem_id}` — busca por id
- `PUT /mensagens-atendimento/{mensagem_id}` — edita `mensagem/tipo/atendimento_id` (não edita `criado_por_id/created_at`)
- `DELETE /mensagens-atendimento/{mensagem_id}` — **soft delete** (preenche `deleted_at`)

### Filtros (Mensagens)

Exemplos:

- `GET /mensagens-atendimento?atendimento_id=UUID`
- `GET /mensagens-atendimento?tipo=WHATSAPP`
- `GET /mensagens-atendimento?criado_por_id=UUID`

### Tipos permitidos (Mensagens)

- `tipo`: `OBSERVACAO`, `LIGACAO`, `WHATSAPP`, `EMAIL`, `VISITA`, `PROPOSTA`, `SISTEMA`

## Auditoria

Rotas (ver `app/api/routes/auditoria.py`):

- `POST /auditoria` — cria evento de auditoria (ator = usuário logado; captura `ip` e `user-agent`)
- `GET /auditoria` — lista eventos (usuário comum vê apenas os próprios; `cargo=admin` pode filtrar por `actor_id`)

Nota: no model do banco o campo chama `meta` (coluna `metadata`) porque `metadata` é reservado no SQLAlchemy.

Filtros suportados no `GET /auditoria`:

- `actor_id` (somente admin)
- `action`
- `entity_type`
- `entity_id`
- `created_from` / `created_to` (ISO datetime)
- `skip` / `limit`

## Autenticação (JWT)

O login está em `POST /auth/login` e usa `application/x-www-form-urlencoded` (padrão OAuth2).

### Obter token

```bash
curl -X POST "http://127.0.0.1:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=joao@email.com&password=minha_senha_123"
```

Resposta:

```json
{"access_token":"...","token_type":"bearer"}
```

### Usar token nas rotas protegidas

```bash
curl "http://127.0.0.1:8000/leads" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI"
```

## Valores permitidos (Leads)

- `status`: `NOVO`, `EM_ATENDIMENTO`, `QUALIFICADO`, `VISITA_AGENDADA`, `PROPOSTA_ENVIADA`, `FECHADO`, `PERDIDO`
- `temperatura`: `FRIO`, `MORNO`, `QUENTE`

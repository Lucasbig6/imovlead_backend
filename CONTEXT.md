# Contexto do projeto (ImovLead API)

Este arquivo serve como “memória” do projeto: o que já foi feito, decisões tomadas e próximos passos. Atualize sempre que concluir uma tarefa relevante.

## Status atual

- Backend em FastAPI + SQLModel + Postgres.
- Autenticação via JWT (ver `app/api/routes/auth.py` e `app/core/deps.py`).
- Tabelas criadas automaticamente no startup (`app/main.py`).

## O que já foi implementado

### Usuários

- CRUD completo em `app/api/routes/usuarios.py`.
- Senha armazenada como hash (`gerar_hash` em `app/core/security.py`).
- Email duplicado retorna `409`.

### Leads

- CRUD completo em `app/api/routes/leads.py`:
  - `GET /leads` lista somente leads do usuário logado (`responsavel_id == current_user.id`).
  - `GET /leads/{lead_id}`, `PUT /leads/{lead_id}`, `DELETE /leads/{lead_id}` restringidos ao lead do usuário logado (retorna `404` se não existir ou não pertencer ao usuário).
- Schemas em `app/schemas/lead.py`:
  - `LeadCreate`, `LeadUpdate`, `LeadResponse` (com `created_at`/`updated_at` e `from_attributes=True`).

## Decisões e padrões

- Padrão de rotas segue o estilo de `usuarios` (validações simples, `HTTPException` com mensagens diretas).
- Para evitar vazamento de existência de dados de outros usuários, endpoints de lead retornam `404` quando o lead não pertence ao usuário logado.
- Normalização de strings no lead:
  - `nome/telefone/origem/observacao` usam `.strip()`.
  - `email` é `.strip().lower()` quando informado.

## Dívidas técnicas / melhorias desejáveis

- Validar `status` e `temperatura` (ex.: enums/valores permitidos) para evitar strings livres.
- Paginação/filtros em `GET /leads`.
- Auditoria/roles (ex.: admin pode ver todos os leads) se for requisito.
- Testes automatizados para rotas (não há suite de testes no repo no momento).

## Próximos passos (checklist)

- [ ] Definir valores válidos de `Lead.status` e `Lead.temperatura` e aplicar no schema/model.
- [ ] Adicionar migrações com Alembic (se for usar em produção) ao invés de `create_all`.
- [ ] Documentar exemplos de autenticação (como obter token e usar `Authorization: Bearer`).

## Log (atualize ao concluir)

- 2026-05-18: Adicionado CRUD de Leads (GET/POST/GET by id/PUT/DELETE) e schemas `LeadUpdate/LeadRead`.

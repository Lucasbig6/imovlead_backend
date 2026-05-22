# Contexto do projeto (ImovLead API)

Este arquivo serve como “memória” do projeto: o que já foi feito, decisões tomadas e próximos passos. Atualize sempre que concluir uma tarefa relevante.

## Status atual

- Backend em FastAPI + SQLModel + Postgres.
- Autenticação via JWT (ver `app/api/routes/auth.py` e `app/core/deps.py`).
- Banco versionado via migrações Alembic (`alembic/versions`).

## O que já foi implementado

### Usuários

- CRUD completo em `app/api/routes/usuarios.py`.
- Paginação em `GET /usuarios` via `skip/limit` (padrão `limit=20`).
- Senha armazenada como hash (`gerar_hash` em `app/core/security.py`).
- Email duplicado retorna `409`.

### Leads

- CRUD completo em `app/api/routes/leads.py`:
  - `GET /leads` lista somente leads do usuário logado (`responsavel_id == current_user.id`).
  - `GET /leads/{lead_id}`, `PUT /leads/{lead_id}`, `DELETE /leads/{lead_id}` restringidos ao lead do usuário logado (retorna `404` se não existir ou não pertencer ao usuário).
- Paginação em `GET /leads` via `skip/limit` (padrão `limit=20`).
- Schemas em `app/schemas/lead.py`:
  - `LeadCreate`, `LeadUpdate`, `LeadResponse` (com `created_at`/`updated_at` e `from_attributes=True`).

### Imóveis

- CRUD completo em `app/api/routes/imoveis.py`:
  - Rotas protegidas via JWT (`get_current_user`).
  - `GET /imoveis` com filtros opcionais: `cidade`, `bairro`, `status`, `tipo`.
  - Paginação em `GET /imoveis` via `skip/limit` (padrão `limit=20`).
  - Soft delete: `DELETE /imoveis/{id}` preenche `deleted_at` (não remove do banco).
- Schemas em `app/schemas/imovel.py`: `ImovelCreate`, `ImovelUpdate`, `ImovelResponse`.
- Model em `app/models/imovel.py` com `created_at/updated_at/deleted_at`.

### Atendimentos

- CRUD completo em `app/api/routes/atendimentos.py`:
  - Rotas protegidas via JWT (`get_current_user`).
  - `GET /atendimentos` com filtros opcionais: `status`, `lead_id`, `imovel_id`, `responsavel_id`.
  - Paginação em `GET /atendimentos` via `skip/limit` (padrão `limit=20`).
  - Soft delete: `DELETE /atendimentos/{id}` preenche `deleted_at`.
  - Regras na criação/atualização: valida existência de `lead` e `imovel` e impede vínculo com imóvel deletado (e lead deletado, quando aplicável).
- Schemas em `app/schemas/atendimento.py` (`AtendimentoCreate`, `AtendimentoUpdate`, `AtendimentoResponse`) com enum simples de status (constantes).
- Model em `app/models/atendimento.py` com FKs para `leads/imoveis/usuarios` e `created_at/updated_at/deleted_at`.

### Mensagens de Atendimento (Timeline)

- CRUD completo em `app/api/routes/mensagens_atendimento.py`:
  - Rotas protegidas via JWT.
  - Soft delete: `DELETE /mensagens-atendimento/{id}` preenche `deleted_at`.
  - `GET /mensagens-atendimento` com filtros: `atendimento_id`, `tipo`, `criado_por_id` e ordenação por `created_at ASC`.
  - Paginação em `GET /mensagens-atendimento` via `skip/limit` (padrão `limit=20`).
  - Regras na criação: valida existência do atendimento e impede criação em atendimento deletado; `criado_por_id` é o usuário logado.
- Schemas em `app/schemas/mensagem_atendimento.py` com tipos de mensagem (constantes) e response adequado para timeline.
- Model em `app/models/mensagem_atendimento.py` com FK para `atendimentos` e `usuarios` e campos de auditoria.
- Endpoint de timeline: `GET /atendimentos/{id}/timeline` retorna mensagens cronológicas ignorando deletadas.

## Decisões e padrões

- Padrão de rotas segue o estilo de `usuarios` (validações simples, `HTTPException` com mensagens diretas).
- Para evitar vazamento de existência de dados de outros usuários, endpoints de lead retornam `404` quando o lead não pertence ao usuário logado.
- Normalização de strings no lead:
  - `nome/telefone/origem/observacao` usam `.strip()`.
  - `email` é `.strip().lower()` quando informado.

## Dívidas técnicas / melhorias desejáveis

- Validar `status` e `temperatura` (ex.: enums/valores permitidos) para evitar strings livres.
- Auditoria/roles (ex.: admin pode ver todos os leads) se for requisito.
- Testes automatizados para rotas (não há suite de testes no repo no momento).

## Próximos passos (checklist)

- [x] Definir valores válidos de `Lead.status` e `Lead.temperatura` e aplicar no schema/model.
- [x] Adicionar migrações com Alembic ao invés de `create_all`.
- [x] Documentar exemplos de autenticação (como obter token e usar `Authorization: Bearer`).
- [ ] (Opcional) Adicionar validações para `Imovel.status/tipo` (valores permitidos) e constraints de domínio.
- [ ] (Opcional) Restringir visibilidade de Atendimentos por `responsavel_id` (hoje o GET lista todos; avaliar requisito).

## Log (atualize ao concluir)

- 2026-05-18: Adicionado CRUD de Leads (GET/POST/GET by id/PUT/DELETE) e schemas `LeadUpdate/LeadRead`.
- 2026-05-19: Validação de `status/temperatura` via schema (valores permitidos), scaffolding do Alembic + migração inicial, e docs de autenticação no README.
- 2026-05-19: Implementada entidade Imóveis (model/schemas/rotas CRUD), filtros no `GET /imoveis`, soft delete via `deleted_at`, router registrado no `main.py` e migração Alembic de `imoveis`.
- 2026-05-19: Implementada entidade Atendimentos (model/schemas/rotas CRUD), filtros no `GET /atendimentos`, soft delete via `deleted_at`, validação de `lead/imovel` na criação/atualização, router registrado no `main.py` e migração Alembic de `atendimentos`.
- 2026-05-19: Implementada entidade MensagensAtendimento (model/schemas/CRUD + filtros + ordenação), soft delete via `deleted_at`, validação de atendimento na criação/atualização, endpoint `GET /atendimentos/{id}/timeline`, router registrado no `main.py` e migração Alembic de `mensagens_atendimento`.
- 2026-05-19: Adicionada paginação (`skip/limit`, padrão `limit=20`) nos endpoints de listagem: usuários, leads, imóveis, atendimentos e mensagens de atendimento.

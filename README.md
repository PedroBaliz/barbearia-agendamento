# Corte Logo

<p align="center"><img src="docs/marca/logo-corte-logo.jpeg" alt="Logo do Corte Logo" width="480"></p>

Sistema web de agendamento para barbearias — Projeto Integrador Ciclo 2 de Engenharia de Software (CEUB, 2026/2).

🌐 **Site:** <https://corte-logo.vercel.app>

## Problema

Barbearias pequenas controlam horários por WhatsApp ou caderno, o que gera conflitos de agenda, faltas e perda de clientes. O sistema permite que o cliente veja horários livres e agende sozinho, e que o barbeiro gerencie a própria agenda.

## Funcionalidades principais (MVP — Must have) — v0.5.0

| Funcionalidade | Requisitos | Situação |
|---|---|---|
| Cadastro e login de clientes e barbeiros | RF01–RF04 | ✅ v0.3.0 |
| Cadastro de serviços (nome, preço, duração) e lista com preços | RF12, RF13 | ✅ v0.4.0 |
| Configuração do horário de funcionamento da barbearia | RF18 | ✅ v0.4.0 |
| Consulta de horários disponíveis e agendamento | RF05, RF06 | ✅ v0.5.0 |
| Cancelamento de agendamento | RF07 | ✅ v0.5.0 |
| Agenda do dia do barbeiro | RF09 | ✅ v0.5.0 |

## Funcionalidades complementares (Should) — v1.0.0

| Funcionalidade | Requisitos | Situação |
|---|---|---|
| Histórico do cliente (próximos e anteriores) | RF08 | ✅ v1.0.0 |
| Barbeiro bloqueia horários em que não atende | RF10 | ✅ v1.0.0 |
| Aviso no painel do barbeiro quando um cliente agenda ou cancela | RF15, RF20 | ✅ v1.0.0 |
| Admin vê todos os agendamentos e gerencia barbeiros (Django Admin) | RF16, RF17 | ✅ v1.0.0 |
| Barbeiro agenda para um cliente que pediu por mensagem, com ou sem conta | RF19 | ✅ v1.0.0 |
| Barbeiro cancela agendamentos e vê os bloqueios na agenda do dia | RF20 | ✅ v1.0.0 |
| ~~Barbeiro confirma ou recusa o agendamento~~ | ~~RF11~~ | ❌ Fora do escopo: o agendamento já nasce confirmado ([ADR 0006](docs/adr/0006-agendamento-nasce-confirmado.md)) |

## Identidade visual — v1.1.0

| O que | Situação |
|---|---|
| Nome e logo Corte Logo, tema claro (azul-marinho e dourado, Montserrat) — [marca](docs/marca/README.md) | ✅ v1.1.0 |
| Bootstrap, fonte e CSS servidos pelo próprio site, sem CDN (demo funciona sem internet externa) | ✅ v1.1.0 |
| Tela inicial, vitrine, agendar em etapas, meus agendamentos com status em cores | ✅ v1.1.0 |
| Painel do barbeiro com resumo do dia, ações rápidas e agenda em linha do tempo | ✅ v1.1.0 |

Telas:

| Quem | Telas |
|---|---|
| Visitante | `/` (início), `/servicos/` (vitrine), `/contas/cadastro/` (cadastro de cliente), `/contas/entrar/` |
| Cliente | `/agendar/?servico=` (etapas, horários livres, resumo e confirmação), `/meus-agendamentos/` (próximos, anteriores e cancelamento), `/contas/minha-conta/` |
| Barbeiro | `/barbeiro/` (painel: resumo de hoje, ações, novidades e agenda do dia com bloqueios), `/barbeiro/agendar/` (agendar para um cliente), `/barbeiro/bloqueios/` (indisponibilidades), `/barbeiro/servicos/` (serviços) |
| Admin (superusuário) | `/admin/` (agendamentos e barbeiros: RF16, RF17; ADR 0008), `/painel/horario/` (horário de funcionamento) |

Barbeiros não se cadastram sozinhos: o admin cria a conta em `/admin/` ([ADR 0008](docs/adr/0008-django-admin-como-painel-do-admin.md)).

O backlog completo (RF01 a RF20, priorizados por MoSCoW) está no GitHub Projects do repositório.

## Estrutura do repositório

```
docs/          artefatos do projeto (BPMN, modelo de dados, UML, ADRs, protótipo, gestão)
src/config/    configurações do Django (settings, urls)
src/contas/    usuários (login por e-mail, papéis cliente/barbeiro/admin)
src/core/      páginas gerais e healthcheck
src/templates/ layout base
tests/         testes automatizados (pytest)
```

## Stack

Python 3.12 · Django 5 · Bootstrap 5 · PostgreSQL (local, CI e produção) · pytest · GitHub Actions · Vercel.
Justificativa em [ADR 0001](docs/adr/0001-stack-tecnologica.md), [ADR 0002 (Vercel)](docs/adr/0002-hospedagem-vercel.md) e [ADR 0003 (PostgreSQL local)](docs/adr/0003-postgresql-no-desenvolvimento-local.md).

Decisões de projeto e de escopo:

| ADR | Decisão |
|---|---|
| [0004](docs/adr/0004-trava-de-linha-contra-reserva-dupla.md) | Trava de linha no barbeiro contra reserva dupla |
| [0005](docs/adr/0005-regras-de-negocio-em-services.md) | Regras de negócio numa camada de serviço (`services.py`) |
| [0006](docs/adr/0006-agendamento-nasce-confirmado.md) | Agendamento nasce confirmado (RF11 fora do escopo) |
| [0007](docs/adr/0007-cliente-sem-conta-no-agendamento.md) | Cliente sem conta guardado no próprio agendamento |
| [0008](docs/adr/0008-django-admin-como-painel-do-admin.md) | Django Admin como painel do admin, e só o admin cadastra barbeiros |

## Documentação

- [Configuração do ambiente](docs/ambiente.md) — como rodar, variáveis, CI, deploy na Vercel
- [Entrega da IT1 – Jornada e planejamento](docs/entregas/IT1-jornada-e-planejamento.md) — resumo da fase e mapa dos artefatos
- [Plano de gestão A01–A12](docs/gestao/) — TAP, EAP, cronograma, RACI, riscos (Kit de Artefatos preenchido)
- [BPMN do processo (To-Be)](docs/bpmn/)
- [Modelo de desenvolvimento](docs/modelo-de-desenvolvimento.md) — Scrum enxuto + Kanban, Definição de Pronto
- [Modelo de dados](docs/modelo-de-dados.md) — diagrama ER, dicionário de dados e regras de negócio
- [Arquitetura e UML](docs/arquitetura/) — casos de uso, classes, arquitetura, sequência do agendamento e rastreabilidade
- [Protótipo de interface](docs/prototipo/)
- [Decisões de arquitetura (ADRs)](docs/adr/)
- [Marca Corte Logo](docs/marca/) — logo, cores e uso
- [CHANGELOG](CHANGELOG.md)

## Como rodar

Pré-requisito: **Python 3.12**.

```bash
# 1. Ambiente virtual e dependências
python -m venv .venv
source .venv/bin/activate        # Windows (Git Bash): source .venv/Scripts/activate
pip install -r requirements-dev.txt

# 2. Variáveis de ambiente
cp .env.example .env             # depois preencha SECRET_KEY (o próprio arquivo mostra como gerar)

# 3. Banco e servidor
python src/manage.py migrate
python src/manage.py createsuperuser
python src/manage.py runserver
```

Acesse <http://127.0.0.1:8000>. O painel administrativo fica em `/admin` e o healthcheck em `/saude/`.

**Banco local:** o recomendado é PostgreSQL, igual ao CI e à produção. O passo a passo (pgAdmin ou psql) está em [docs/ambiente.md](docs/ambiente.md#postgresql-local-recomendado), e o motivo, no [ADR 0003](docs/adr/0003-postgresql-no-desenvolvimento-local.md). Sem `DATABASE_URL`, o projeto usa SQLite local. Em produção, o PostgreSQL vem da Vercel Storage (Neon).

## Testes e qualidade

```bash
pytest                 # testes + cobertura (falha abaixo de 60%, RNF04)
ruff check .           # lint
ruff format .          # formatação
```

O GitHub Actions roda lint, checagem de migrations e testes contra PostgreSQL a cada push e pull request (`.github/workflows/ci.yml`).

## Deploy

**Vercel** ([ADR 0002](docs/adr/0002-hospedagem-vercel.md)). A Vercel detecta o Django sozinha e roda `src/config/wsgi.py` como função serverless. As dependências são instaladas pelo `pyproject.toml` (mantenha-o igual ao `requirements.txt`). O banco é um PostgreSQL da Vercel Storage (Neon).

1. Na Vercel, importe o repositório e, em **Storage**, crie um banco **Neon** ligado ao projeto. Isso define `DATABASE_URL`.
2. Em **Settings → Environment Variables**, defina `SECRET_KEY` e `DEBUG=false`. Os domínios `*.vercel.app` já são aceitos automaticamente.
3. No GitHub (**Settings → Secrets → Actions**), crie `DATABASE_URL_PRODUCAO` (a mesma URL do Neon) e `SECRET_KEY_PRODUCAO`. A cada merge na `main`, o job `migrations-producao` aplica as migrations.

Cada push na `main` publica em produção, e cada pull request ganha uma URL de preview.

## Equipe

Equipe de 3 integrantes — papéis definidos no plano de gestão (`docs/`).

## Iterações

| Iteração | Foco |
|---|---|
| IT1 | Jornada e planejamento — processo, requisitos, modelo de dados, protótipo |
| IT2 | Construção e qualidade — MVP funcionando, testes, Kanban em uso |
| IT3 | Entrega e sustentação — release, ADRs, indicadores, lições aprendidas |

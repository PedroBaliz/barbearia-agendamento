# Roteiro da apresentação final (07/12/2026)

> Parte da issue #32 (roteiro de 15–20 min). A linha do tempo U1–U7 (Ficha 1) e as fichas do Caderno de Dinâmicas continuam com o Lucas.

**Formato (rubrica do professor Uender):**
- de **15 a 20 minutos**, seguidos de **perguntas individuais** a cada integrante;
- a nota é dada na defesa, considerando a evolução nas três iterações;
- a defesa tem ênfase no **C8**: **todos respondem sobre qualquer parte** e justificam as decisões **citando autor e obra**.

**Site:** <https://barbearia-agendamento-phi.vercel.app> · **Repositório:** <https://github.com/PedroBaliz/barbearia-agendamento> · **Release:** [v1.0.0](https://github.com/PedroBaliz/barbearia-agendamento/releases/tag/v1.0.0)

## Estrutura (18 minutos)

| # | Bloco | Tempo | Quem fala | Critério | O que mostrar |
|---|---|---|---|---|---|
| 1 | Problema e contexto | 1 min 30 | Lucas | — | Barbearias pequenas agendam por WhatsApp ou caderno: conflito de horário, falta e cliente perdido. Opção B, projeto pessoal |
| 2 | Jornada | 2 min 30 | Lucas | C1 | Linha do tempo U1–U7 (Ficha 1) e matriz de rastreabilidade (Ficha 3): problema → BPMN → requisitos → modelo → código → testes → release |
| 3 | Processo e requisitos | 2 min 30 | Matheus | C2 | BPMN to-be (`docs/bpmn/`), histórias com critérios de aceitação nas issues, backlog MoSCoW no GitHub Projects e **mudanças de escopo com ADR** (RF11 retirado; RF19 e RF20 novos) |
| 4 | Projeto do sistema | 2 min | Matheus | C3 | Arquitetura e UML (`docs/arquitetura/`), modelo de dados, protótipo no Figma (`docs/prototipo/`) |
| 5 | **Demo ao vivo** | 4 min | Pedro | C4 | Roteiro da demo abaixo |
| 6 | Qualidade | 1 min 30 | Pedro | C5 | CI verde no PR, **283 testes, 98% de cobertura**, os 3 testes de concorrência e o teste instável achado e corrigido (#75) |
| 7 | Gestão | 2 min | Lucas | C6 | Kit A01–A12, caminho crítico, riscos com dono, EVM, Kanban ligado aos PRs e registro de mudanças (A10) |
| 8 | Encerramento | 2 min | Pedro e Matheus | C7 | 6 releases (v0.1.0 → v1.0.0), README, **8 ADRs**, roteiro de retomada (#39), aceite e lições (#40) |
| | **Total** | **18 min** | | | Sobram 2 min de folga até os 20 |

**Regra de ouro:** cada um apresenta a sua parte, mas **todos estudam todas**. A rubrica avalia se qualquer integrante responde sobre qualquer parte.

## Roteiro da demo (4 min)

Preparar antes: o site aberto em produção, logado como cliente numa aba e como barbeiro em outra (janela anônima). As senhas ficam com o Pedro e **não vão para slides nem para este documento**.

| Passo | Tela | O que dizer |
|---|---|---|
| 1 | Vitrine `/servicos/` (deslogado) | "Qualquer pessoa vê os serviços e os preços" (RF13) |
| 2 | Agendar como cliente: serviço → data → horário | "A grade vai de 15 em 15 min e só mostra o que cabe no expediente, sem conflito nem bloqueio" (RF05). "Um toque e o horário já é seu" (RF06, ADR 0006) |
| 3 | Meus agendamentos | "Próximos e anteriores, com o preço gravado" (RF08). Mostrar o botão Cancelar (RF07) |
| 4 | Painel do barbeiro (outra aba) | "Novidades: o barbeiro é avisado" (RF15). Agenda do dia com navegação (RF09) |
| 5 | Agendar para um cliente | "Cliente que pediu por WhatsApp, mesmo sem conta" (RF19) |
| 6 | Minhas indisponibilidades | Bloquear o almoço e mostrar que o horário some da grade do cliente (RF10). Tentar bloquear em cima de um agendamento e mostrar o conflito |
| 7 | Cancelar como barbeiro | O cliente vê "Cancelado pelo barbeiro" (RF20) |
| 8 | `/admin/` | "O dono vê tudo e cadastra barbeiros; o cadastro público foi fechado" (RF16, RF17, ADR 0008) |

**Plano B (risco R5):** se a internet ou a Vercel falharem, rodar local (`python src/manage.py runserver`, PostgreSQL local já populado) ou mostrar um vídeo gravado antes. **Gravar o vídeo até 05/12.**

## Perguntas prováveis e quem precisa saber responder

Todos devem saber todas. A coluna "Base" aponta onde está a resposta preparada.

| Pergunta | Base |
|---|---|
| Como vocês garantem que dois clientes não marcam o mesmo horário? | ADR 0004; nota "DEC – PostgreSQL no desenvolvimento local" (MemorySmith) |
| Por que PostgreSQL também no desenvolvimento? | ADR 0003; Twelve-Factor, fator X (dev/prod parity) |
| Por que Django e por que Vercel? | ADRs 0001 e 0002; nota "DEC – Escolha da stack" |
| Por que tiraram um requisito aprovado (RF11)? | ADR 0006; nota "DEC – Agendamento nasce confirmado" (Manifesto Ágil) |
| O RF16 e o RF17 estão implementados? Por que outro visual? | ADR 0008; nota "DEC – Django Admin e cadastro de barbeiro" |
| Por que a regra de negócio não está na view? | ADR 0005 |
| Por que incremental e não cascata? | `docs/modelo-de-desenvolvimento.md`; nota "DEC – Modelo de desenvolvimento" |
| Como é medida a cobertura? Por que 98% se a meta era 60%? | Issue #35; RNF04 é o piso, e cada critério de aceitação vira teste |
| Qual o caminho crítico? Que risco quase aconteceu? | `docs/gestao/README.md` (A04 e A07) |
| Como outra pessoa assume o sistema amanhã? | README, `docs/ambiente.md`, ADRs e roteiro de retomada (#39) |
| E se fosse vender para várias barbearias? | Modelo de dados, decisão "Uma barbearia só": vira multi-tenant com uma tabela `barbearia` (trabalho futuro) |

## Checklist até 07/12

- [ ] **Lucas:** linha do tempo U1–U7 (Ficha 1) e fichas do Caderno de Dinâmicas (#32); A10 com as mudanças de 28/11 e 30/11; aceite e lições (#40)
- [ ] **Matheus:** roteiro de retomada (#39); revisar o UML atualizado (PR #79)
- [ ] **Pedro:** vídeo de reserva da demo; design (v1.0.x); dados de demonstração em produção revisados na véspera
- [ ] **Todos:** ler as notas DEC do MemorySmith e as 8 ADRs; ensaio cruzado em 06/12 (#42), em que cada um apresenta a parte de outro

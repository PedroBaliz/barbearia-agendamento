# Plano Simplificado de Gerenciamento (A01–A12)

O plano completo está em [`Kit_Artefatos_GP_CorteLogo.xlsx`](Kit_Artefatos_GP_CorteLogo.xlsx): é o Kit de Artefatos do professor (v2.0), preenchido com os dados deste projeto. As fórmulas do kit foram mantidas (término, gráfico de barras, exposição dos riscos, RACI, PERT, EVM).

Esta página resume o plano para leitura rápida no GitHub. Base: SOMMERVILLE, *Engenharia de Software*, 10. ed., Parte 4 (cap. 22–25).

> **Apresentação única em 07/12/2026** (IT1, IT2 e IT3 juntas). As iterações viraram marcos internos: **IT1 27/11 · IT2 03/12 · IT3 06/12**. O A04 usa dias corridos, porque o plano inclui o fim de semana de 05–06/12. Mudança registrada no A10 (M03).

## Equipe

| Papel | Integrante | Responde por |
|---|---|---|
| GP · Gestão e Jornada | Lucas | C1, C6: plano de gestão, Kanban, status, aceite, lições |
| Analista · Processo, Requisitos e Projeto | Matheus | C2, C3: BPMN, requisitos, UML, protótipo, handover |
| Dev · Código e Qualidade | Pedro | C4, C5, C7: código, testes, pipeline, deploy, release |

## Situação dos artefatos

| Código | Artefato | Situação |
|---|---|---|
| A01 | Termo de Abertura (TAP) | ✅ Preenchido. Falta a assinatura do patrocinador |
| A02 | Partes interessadas | ✅ 5 partes, com estratégia calculada |
| A03 | EAP | ✅ 7 pacotes e 27 itens |
| A04 | Cronograma | ✅ 22 atividades, 4 marcos e caminho crítico, tudo até 06/12 |
| A05 | Estimativas (PERT e cone) | ✅ 6 atividades estimadas |
| A06 | RACI | ✅ 11 entregas, um "A" por linha |
| A07 | Riscos | ✅ 7 riscos, cada um com dono e indicador |
| A08 | Comunicação | ✅ 7 fluxos |
| A09 | Status e EVM | 🔄 Valor planejado definido. Valor agregado e custo real são preenchidos toda sexta |
| A10 | Mudanças | 🔄 3 registradas (M01 e M03 aprovadas, M02 adiada) |
| A11 | Aceite | ⏳ Checklist pronto. É usado no encerramento (IT3) |
| A12 | Lições aprendidas | 🔄 4 lições da IT1 |

## A01 · TAP (resumo)

- **Objetivo (SMART):** publicar, até a defesa final, a versão 1.0 com os 11 requisitos Must, cobertura de testes ≥ 60% e deploy em link público.
- **Fora do escopo:** pagamento online, fila de espera, avaliação de barbeiros, app mobile nativo, várias barbearias.
- **Premissas:** 3 integrantes; Python + Django + PostgreSQL; ferramentas gratuitas.

## A03 · EAP

```mermaid
flowchart TD
    P[Corte Logo] --> G[1 Gestão]
    P --> C[2 Concepção]
    P --> PS[3 Projeto do sistema]
    P --> CO[4 Construção]
    P --> Q[5 Qualidade]
    P --> I[6 Implantação e sustentação]
    P --> D[7 Defesa]
    G --> G1[1.1 Iniciação] & G2[1.2 Planejamento] & G3[1.3 Monitoramento] & G4[1.4 Encerramento]
    C --> C1[2.1 BPMN] & C2[2.2 Requisitos] & C3[2.3 Critérios de aceitação]
    PS --> P1[3.1 Arquitetura] & P2[3.2 Modelo de dados] & P3[3.3 UML] & P4[3.4 Protótipo]
    CO --> O1[4.1 Ambiente] & O2[4.2 Cadastros e acesso] & O3[4.3 Agendamento] & O4[4.4 Should]
    Q --> Q1[5.1 Testes] & Q2[5.2 Defeitos]
    I --> I1[6.1 Deploy] & I2[6.2 Release e handover]
    D --> D1[7.1 Apresentações]
```

## A04 · Marcos e caminho crítico

| Marco | Data | Depende de |
|---|---|---|
| IT1 · jornada e planejamento | 27/11 | UML, telas restantes, linha do tempo |
| IT2 · MVP com os Must | 03/12 | Cadastros, agendamento e testes |
| IT3 · entrega e sustentação | 06/12 | Should, deploy, release v1.0.0, handover, aceite |
| **Apresentação final (única)** | **07/12** | Ensaio cruzado em 06/12 |

**Caminho crítico:** stack e modelo de dados → ambiente Django → cadastros → agendamento → IT2 → Should/defeitos → deploy e release → IT3 → defesa. Não há folga para contingência e os Should continuam no escopo, o que está registrado como o risco R1 (Alto). Se algum Must estiver aberto em 03/12, os Should saem do plano.

O cronograma também está no [GitHub Projects](https://github.com/users/PedroBaliz/projects/3), com datas de início e término.

## A07 · Riscos principais

| ID | Risco | Nível | Estratégia | Dono |
|---|---|---|---|---|
| R1 | 8 dias úteis até 07/12 com Must e Should → MVP incompleto | Alto (9) | Minimizar: Must até 03/12, Should depois; código em paralelo à IT1 | Pedro |
| R2 | Código concentrado em um integrante → colegas sem domínio do código | Alto (6) | Minimizar: todo PR revisado por outro; ensaio cruzado | Lucas |
| R3 | Regra de horários livres mais complexa que o previsto | Alto (6) | Minimizar: testes das 4 regras primeiro | Pedro |
| R5 | Deploy falha na véspera | Alto (6) | Contingência: primeiro deploy já em 27/11; demo local ensaiada na véspera (sem CDN, funciona sem internet externa). Sem vídeo, decisão de 02/12 | Pedro |
| R4 | Escopo cresce por pedidos informais | Médio (4) | Evitar: toda mudança passa pelo A10 | Lucas |
| R6 | Integrante indisponível em semana de provas | Médio (4) | Minimizar: daily assíncrona, WIP ≤ 2 | Lucas |
| R7 | Dependência atualizada quebra o build | Baixo (1) | Minimizar: versões fixas, CI | Pedro |

## A06 · RACI (resumo)

| Entrega | Lucas (GP) | Matheus | Pedro | Professor |
|---|---|---|---|---|
| Plano de gestão | **A/R** | C | C | I |
| BPMN, requisitos, UML, protótipo | C | **A/R** | C | I |
| Arquitetura, código, testes, deploy | I | C | **A/R** | I |
| Handover | **A** | R | R | I |
| Aceite do projeto | R | I | I | **A** |

Equipe de 3 pessoas → 6 vias de comunicação (n × (n − 1)): tamanho adequado (Sommerville, p. 627).

# Aceite do Projeto (A11) e Lições Aprendidas (A12)

* **Projeto:** Corte Logo
* **Pacote EAP (A03):** 1.4 | **Tarefa Cronograma (A04):** T
* **Responsável (GP):** Lucas Agra
* **Data de Fechamento (IT3):** 06/12/2026 · **Apresentação Única:** 07/12/2026

---

## 1. Checklist de Aceite Formal (A11)

Critérios verificados para aprovação da versão `v1.0.0` conforme o Termo de Abertura (A01):

### 1.1 Escopo Funcional (11 Requisitos *Must Have*)
- [ ] **RF01** — Cadastro de cliente com nome, e-mail válido e senha (hash).
- [ ] **RF02** — Login de cliente com autenticação e sessão ativa.
- [ ] **RF03** — Login de barbeiro com redirecionamento ao painel profissional.
- [ ] **RF04** — Cadastro de barbeiro com nome e especialidade.
- [ ] **RF05** — Consulta de horários disponíveis por barbeiro e data (respeitando duração do serviço e expediente).
- [ ] **RF06** — Criação de agendamento sem permitir conflito/duplicidade de horário.
- [ ] **RF07** — Cancelamento de agendamento pelo cliente com liberação imediata do horário.
- [ ] **RF09** — Visualização da agenda diária cronológica pelo barbeiro.
- [ ] **RF12** — Cadastro e gestão de serviços pelo barbeiro (nome, preço e duração).
- [ ] **RF13** — Listagem pública de serviços disponíveis com preços.
- [ ] **RF18** — Configuração do horário de funcionamento da barbearia (dias da semana, abertura e fechamento) pelo admin.

### 1.2 Critérios Técnicos, Qualidade e Documentação
- [ ] **Cobertura de Testes:** Suíte automatizada executando via CI com cobertura **≥ 60%** (meta A01 / Issue #35).
- [ ] **Deploy e Release:** Aplicação publicada em ambiente público funcional (PostgreSQL + Django) com tag **`v1.0.0`** (Issue #38).
- [ ] **Rastreabilidade e Documentação:** Plano de gestão (`A01–A12`), BPMN, UML, protótipo (9 telas) e Handover (`README.md`, ADRs e roteiro de retomada) atualizados em `docs/` (Issue #39).
- [ ] **Ensaio Cruzado:** Validação realizada entre os 3 integrantes (Lucas, Matheus e Pedro) em 06/12/2026 garantindo que todos dominam o fluxo completo para a defesa (Issue #42).

### 1.3 Termo de Aceite
* **Status do Aceite:** *(Preencher em 06/12/2026: Aprovado / Aprovado com ressalvas)*
* **Validado por (GP):** Lucas Agra — Data: `06/12/2026`
* **Aprovador (Patrocinador / Professor):** ___________________________ — Data: `07/12/2026`

---

## 2. Registro de Lições Aprendidas (A12)

Consolidado das 4 lições iniciais da IT1 somadas às práticas de construção e entrega (IT2 e IT3):

| ID | Fase | Categoria | O que aconteceu (Situação) | Impacto no Projeto | Ação / Recomendação para Futuros Projetos |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **L01** | IT1 | Planejamento / Cronograma | A apresentação única em 07/12/2026 comprimiu as iterações em marcos curtos (27/11, 03/12 e 06/12) e exigiu uso de dias corridos no fim de semana (Mudança M03). | Eliminou folgas de contingência no caminho crítico e aumentou a pressão sobre os requisitos *Should*. | Definir marcos internos curtos desde o início e estabelecer regra rígida de corte de *Should* caso algum *Must* atrase. |
| **L02** | IT1 | Processos / Requisitos | Modelar o BPMN To-Be e escrever critérios de aceitação detalhados antes de codar deixou explícitas as 4 regras de cálculo de horários livres. | Evitou retrabalho na modelagem do banco de dados e alinhou o escopo entre Analista, GP e Dev. | Nunca iniciar o desenvolvimento da regra central do negócio sem validar os critérios de aceitação e o fluxo BPMN. |
| **L03** | IT1 | Gestão / Rastreabilidade | Centralizar o backlog no GitHub Projects vinculado às issues, labels MoSCoW e códigos da EAP (`A03`) facilitou o acompanhamento diário. | Reduziu ruído de comunicação na equipe de 3 pessoas (6 vias) e manteve visibilidade clara do WIP. | Manter automação de Kanban vinculada a Pull Requests (`Closes #ID`) e limitar tarefas simultâneas (WIP ≤ 2). |
| **L04** | IT1 | Prototipação | A criação inicial de 5 telas no Figma seguida do complemento das 4 telas restantes padronizou a interface antes da implementação. | Agilizou a construção dos templates HTML e garantiu consistência visual entre perfis (Cliente, Barbeiro, Admin). | Validar o fluxo completo de ponta a ponta no protótipo antes de dividir as telas para codificação. |
| **L05** | IT2 | Engenharia / Qualidade | Implementação paralela de testes automatizados junto com os requisitos *Must* e deploy antecipado (Risco R5). | Permitiu detectar falhas de integração cedo e garantiu estabilidade antes da véspera da defesa. | Configurar CI e ambiente de deploy já na primeira iteração, sem deixar infraestrutura para o final. |
| **L06** | IT3 | Equipe / Entrega | Revisão cruzada de Pull Requests e ensaio geral da apresentação entre os 3 integrantes (mitigação do Risco R2). | Garantiu que GP, Analista e Dev dominassem tanto a gestão quanto o funcionamento técnico do sistema. | Exigir revisão de código por outro membro da equipe em todo PR e realizar ensaio técnico antes da entrega final. |

# Linha do Tempo (U1–U7), Fichas do Caderno de Dinâmicas e Roteiro de Defesa

* **Projeto:** Corte Logo — Sistema Web de Agendamento para Barbearias
* **Repositório:** `PedroBaliz/corte-logo`
* **Tarefa do Cronograma (A04):** I | **Pacotes da EAP (A03):** 1.2, 7.1
* **Responsável (GP):** Lucas Agra
* **Marco Vinculado:** IT1 (`#33`) · **Defesa Única:** 07/12/2026

---

## 1. Linha do Tempo da Jornada do Usuário (`U1–U7`)

Mapeamento ponta a ponta da experiência dos perfis (**Cliente**, **Barbeiro** e **Administrador**) no **Corte Logo**, substituindo o agendamento manual via WhatsApp/caderno:

| Etapa | Perfil | Ação na Jornada | Como era antes (AS-IS) | Como funciona no Corte Logo (TO-BE) | Requisitos |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **U1** | Cliente | **Acesso e Cadastro** | Cliente mandava mensagem no WhatsApp sem saber se o barbeiro estava atendendo. | Cliente cria sua conta com nome, e-mail e senha (hash) e entra autenticado na plataforma. | `RF01`, `RF02` |
| **U2** | Admin / Barbeiro | **Configuração da Barbearia e Serviços** | Horários de atendimento e preços ficavam soltos em conversas ou cartazes físicos. | Admin define o expediente da semana (`RF18`) e o barbeiro cadastra serviços com preço e duração (`RF12`). | `RF03`, `RF04`, `RF12`, `RF18` |
| **U3** | Cliente | **Exploração do Catálogo** | Cliente precisava perguntar valores e tempo de cada corte antes de pedir horário. | Cliente visualiza a vitrine pública de serviços com preços e duração estimada. | `RF13` |
| **U4** | Cliente | **Consulta de Horários Livres** | Barbeiro folheava o caderno manualmente para achar brechas entre atendimentos. | Sistema cruza expediente, bloqueios e duração do serviço, exibindo apenas horários livres. | `RF05` |
| **U5** | Cliente | **Reserva do Atendimento** | Risco constante de dois clientes serem marcados no mesmo horário (conflito de agenda). Cliente revisa o resumo, toca em **Confirmar horário** e o agendamento já nasce confirmado, sem esperar o barbeiro (ADR 0006). O sistema trava o horário e impede duplicidade, inclusive em reservas simultâneas. | `RF06` |
| **U6** | Cliente | **Gestão e Cancelamento** | Desistências eram avisadas em cima da hora ou esquecidas, gerando horário ocioso. | Cliente consulta seus agendamentos e pode cancelar, liberando a vaga imediatamente na agenda. | `RF07`, `RF08` |
| **U7** | Barbeiro | **Execução da Agenda Diária** | Barbeiro não tinha visão consolidada do dia e perdia controle de faltas (*no-show*). | Barbeiro acompanha a agenda do dia em linha do tempo, vê no painel os agendamentos novos e os cancelamentos, bloqueia imprevistos, agenda para quem pediu por WhatsApp e cancela quando precisa. | `RF09`, `RF10`, `RF15`, `RF19`, `RF20` |

---

## 2. Fichas do Caderno de Dinâmicas (Síntese de Concepção)

### Ficha 1 — Canvas de Problema, Proposta de Valor e Escopo (A01)
* **Problema:** Barbearias de pequeno e médio porte perdem tempo interrompendo cortes para responder mensagens no WhatsApp, sofrem com choques de horário e têm alta taxa de horários ociosos por cancelamentos não registrados.
* **Solução (Corte Logo):** Plataforma web responsiva onde o cliente visualiza serviços e horários reais disponíveis e agenda de forma autônoma, enquanto o barbeiro controla sua agenda diária e o admin gerencia o funcionamento da unidade.
* **Meta SMART (A01):** Publicar até **07/12/2026** a versão `v1.0.0` em link público contendo os **11 requisitos Must Have**, cobertura de testes automatizados **≥ 60%** e documentação completa de engenharia e gestão.
* **Resultado:** meta cumprida antes do prazo. A `v1.0.0 · MVP` saiu em 30/11 com os 11 *Must* e os *Should*, e a `v1.1.0 · Identidade e experiência` em 02/12. São **318 testes e 98,5% de cobertura**.
* **Fora de Escopo (v1.0):** Pagamento online, fila de espera em tempo real, sistema de avaliação/estrelas, aplicativo mobile nativo e suporte multi-barbearias.

### Ficha 2 — Backlog Priorizado (MoSCoW) e Critérios de Aceitação
* **Must Have (11 requisitos — Marco IT2 em 03/12):**
  * *Autenticação:* `RF01` (Cadastro cliente), `RF02` (Login cliente), `RF03` (Login barbeiro), `RF04` (Cadastro barbeiro).
  * *Serviços e Operação:* `RF12` (Cadastrar serviços), `RF13` (Listar serviços), `RF18` (Horário de funcionamento).
  * *Agendamento:* `RF05` (Ver horários disponíveis), `RF06` (Agendar horário), `RF07` (Cancelar agendamento), `RF09` (Agenda diária do barbeiro).
* **Should Have (Marco IT3 em 06/12 — sujeito à regra de corte do Risco R1):**
  * `RF08` (Histórico do cliente), `RF10` (Bloqueio manual de horário), `RF15` (Aviso no painel do barbeiro), `RF16` (Visão geral admin, pelo Django Admin), `RF17` (Gerenciar barbeiros, pelo Django Admin), `RF19` (Barbeiro agenda para um cliente) e `RF20` (Barbeiro cancela, com avisos e bloqueios na agenda). Todos entregues na `v1.0.0`.
* **Won't (retirado):** `RF11` (Confirmar/recusar agendamento). Saiu em 28/11: o agendamento nasce confirmado (ADR 0006).
* **Could Have:** `RF14` (E-mail de confirmação), não implementado. O `RF15` era e-mail (*Could*) e virou aviso no painel (*Should*).
* **Mudanças de escopo:** registradas com ADR (0006 a 0008) e no A10.

### Ficha 3 — Rastreabilidade (Jornada × Processo × Arquitetura × Testes)
* **Processo (BPMN To-Be):** 3 raias (*Cliente, Sistema Corte Logo, Barbeiro*) cobrindo desde a consulta de disponibilidade (`U4`) até a atualização da agenda (`U7`).
* **Stack Tecnológica:** Python + Django + PostgreSQL (com fallback/demo local ensaiada sem dependência de CDN externa — mitigação do Risco R5).
* **Garantia de Qualidade:** Cada requisito *Must* possui critérios de aceitação testáveis (Dado/Quando/Então) vinculados à suíte automatizada. O piso do RNF04 é `≥ 60%`, e a suíte atual tem **318 testes e 98,5%**, com 3 testes de concorrência real.

---

## 3. Roteiro da Apresentação Única (15–20 minutos — 07/12/2026)

Como as entregas **IT1, IT2 e IT3** foram unificadas na defesa final de **07/12/2026** (Mudança M03), a apresentação tem **8 blocos cronometrados (17 min 30)**, com participação ativa dos 3 integrantes (mitigação do Risco R2). O roteiro completo, com a demo passo a passo e as perguntas prováveis, está em [`docs/entregas/roteiro-apresentacao.md`](../entregas/roteiro-apresentacao.md), que é a fonte oficial.

| # | Bloco | Tempo | Responsável | Critério |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Problema e contexto (Ficha 1) | 1 min 30 | **Lucas (GP)** | — |
| 2 | Jornada `U1–U7` e rastreabilidade (Fichas 1 e 3), com a página de releases | 2 min 30 | **Lucas (GP)** | C1 |
| 3 | Processo e requisitos: BPMN, MoSCoW e mudanças de escopo com ADR (ADR 0006 aberta) | 2 min 30 | **Matheus (Analista)** | C2 |
| 4 | Projeto do sistema: arquitetura, UML, modelo de dados e protótipo, com as ADRs de arquitetura | 2 min | **Matheus (Analista)** | C3 |
| 5 | **Demo ao vivo da `v1.1.0`** no link público (plano B: demo local ensaiada, Risco R5) | 4 min | **Pedro (Dev)** | C4 |
| 6 | Qualidade: CI, 318 testes, 98,5%, testes de concorrência e uso do Claude (IA) nos testes | 2 min | **Pedro (Dev)** | C5 |
| 7 | Gestão: Kit `A01–A12`, riscos, Kanban e registro de mudanças (A10) | 2 min | **Lucas (GP)** | C6 |
| 8 | Encerramento: README e handover (`#39`), aceite (`A11`) e uma lição (`L01–L06`) | 1 min | **Pedro e Matheus** | C7 |

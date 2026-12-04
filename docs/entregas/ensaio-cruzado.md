# Ensaio cruzado (06/12) · banco de perguntas

Material para o ensaio da issue #42. A rubrica (C8) avalia se **todos respondem sobre qualquer parte do projeto** e justificam as decisões **citando autor e obra**. Por isso, no ensaio, cada um responde sobre a área **do outro**.

- Roteiro da apresentação e da demo: [`roteiro-apresentacao.md`](roteiro-apresentacao.md). As 15 perguntas prováveis de lá continuam valendo; este banco complementa por critério.
- Respostas longas, com as alternativas descartadas: notas **DEC** do MemorySmith e as 8 ADRs em [`docs/adr/`](../adr/).

## Como fazer o ensaio (60 min)

| Etapa | Tempo | Como |
|---|---|---|
| 1. Rodada cruzada | 30 min | Quem pergunta lê a pergunta; **quem responde é sorteado entre os dois que não são donos do critério**. Responda em até 1 min, sem olhar a resposta |
| 2. Correção | 15 min | O dono do critério completa o que faltou. Marque ❌ nas perguntas em que travaram |
| 3. Repetição | 10 min | Refaçam só as ❌, trocando quem responde |
| 4. Fechamento | 5 min | Cada um diz de cor uma referência (autor e obra) de cada critério |

**Quem é dono de quê** (A06 · RACI): Lucas responde por C1 e C6; Matheus por C2 e C3; Pedro por C4, C5 e C7. No ensaio, o dono **não** responde as perguntas da própria área na primeira rodada.

**Regra para citar:** as referências marcadas como paráfrase nas notas DEC não são citações literais. Diga "segundo Sommerville…" e explique com suas palavras. Só use aspas no trecho do Manifesto Ágil, que é literal.

---

## C1 · Jornada evidenciada (dono: Lucas)

| # | Pergunta | Resposta curta | Onde está |
|---|---|---|---|
| 1.1 | O que são as etapas U1 a U7? | A jornada do usuário de ponta a ponta: acesso, configuração da barbearia, catálogo, horários livres, reserva, gestão e cancelamento, e a agenda do barbeiro. Cada etapa diz como era antes (WhatsApp, caderno) e como fica no Corte Logo, com os RF ligados | `docs/gestao/README.md`, seção Linha do Tempo |
| 1.2 | Escolha uma etapa e mostre a rastreabilidade até o teste | Ex.: U5 (reserva) → BPMN to-be → RF06 → critérios de aceitação na issue #6 → `services.py` com trava de linha → `test_criar_agendamento.py` (incluindo o teste com duas threads) → release v0.5.0 | Ficha 3 (matriz de rastreabilidade) |
| 1.3 | Qual dor do usuário motivou o projeto? | Barbeiro interrompendo o corte para responder mensagem, marcação dupla no caderno e horário ocioso por desistência não avisada | Ficha 1 |
| 1.4 | A jornada mudou depois que o sistema rodou? | Sim. Na U7, o barbeiro não confirma mais (RF11 saiu): ele bloqueia horários, é avisado no painel e pode cancelar (RF10, RF15, RF20). E ganhou o RF19, agendar para quem pede pelo WhatsApp | ADR 0006, ADR 0007 |

## C2 · Processo e requisitos (dono: Matheus)

| # | Pergunta | Resposta curta | Onde está |
|---|---|---|---|
| 2.1 | O que o BPMN to-be mostra? | O agendamento com raias para cliente, sistema e barbeiro: da consulta de horários livres até a atualização da agenda. O no-show ficou fora (mudança M02 adiada) | `docs/bpmn/` |
| 2.2 | Leia um critério de aceitação no formato Dado/Quando/Então | Ex. RF06: **dado** que outro cliente reservou o mesmo horário antes de eu confirmar, **quando** confirmo, **então** vejo "Horário não está mais disponível" e nada é gravado | Issue #6 |
| 2.3 | Como decidiram o que era Must e o que era Should? | MoSCoW: Must é o mínimo para alguém agendar (cadastro, login, serviços, horário de funcionamento, horários livres, agendar, cancelar, agenda do dia: 11 RF). Should melhora, mas o sistema funciona sem. Regra de corte: se algum Must estivesse aberto em 03/12, os Should saíam (risco R1) | GitHub Projects (campo MoSCoW) |
| 2.4 | Por que tiraram o RF11, que estava aprovado? | Testando o sistema rodando, o "pendente" deixava o cliente sem resposta e dava trabalho ao barbeiro no meio do atendimento. Ajustamos antes da entrega e registramos na ADR 0006. **"Responder a mudanças mais que seguir um plano"** (BECK et al., *Manifesto Ágil*, 2001) | ADR 0006; DEC – Agendamento nasce confirmado |
| 2.5 | Por que incremental e não cascata, se os requisitos já estavam levantados? | O risco maior, a regra de horários livres, só aparece com código rodando. Segundo Sommerville, o incremental barateia mudar requisito e permite avaliar partes cedo; cascata só cabe com requisitos estáveis (SOMMERVILLE, *Engenharia de Software*, 10. ed., cap. 2 e 3) | `docs/modelo-de-desenvolvimento.md` |
| 2.6 | Usaram Scrum? | Scrum adaptado: sprint de 1 semana, daily assíncrona, revisão e retrospectiva (SCHWABER; SUTHERLAND, *The Scrum Guide*, 2020). E Kanban com limite de 2 cards em andamento por pessoa (ANDERSON, *Kanban*, 2010) | DEC – Modelo de desenvolvimento |

## C3 · Projeto do sistema (dono: Matheus)

| # | Pergunta | Resposta curta | Onde está |
|---|---|---|---|
| 3.1 | Por que Django e não uma API com React? | O problema não pede interface rica nem vários clientes. Django traz login, admin, ORM e migrations prontos, e o tempo foi para a regra de agendamento. Segundo Sommerville, reusar framework reduz custo e prazo e aumenta a confiabilidade (*Engenharia de Software*, 10. ed., cap. de reúso) | ADR 0001; DEC – Escolha da stack |
| 3.2 | Django na Vercel? Ela não é só para front-end? | A Vercel roda Python como função serverless, e o Django é uma dessas funções. Ajustes: banco externo (Neon), estáticos pelo WhiteNoise e migrations no GitHub Actions | ADR 0002 |
| 3.3 | Quais são as entidades principais? | Usuário (com papel), Barbeiro, Serviço, Horário de funcionamento, Bloqueio e Agendamento. O agendamento guarda o preço do dia, para mudar o preço do serviço não alterar o histórico | `docs/modelo-de-dados.md` |
| 3.4 | Por que a regra de negócio não está na view? | Fica em `services.py` (ADR 0005): a mesma regra serve ao cliente e ao barbeiro (RF06 e RF19) e é testada sem passar por HTTP | ADR 0005 |
| 3.5 | Por que registrar decisões em ADR? | Para quem chegar depois entender por que o sistema é assim. Formato curto com contexto, decisão e consequências (NYGARD, *Documenting Architecture Decisions*, 2011). Decisão trocada vira ADR nova, não apaga a antiga | `docs/adr/` (8 ADRs) |
| 3.6 | O protótipo bate com o sistema? | O protótipo do Figma guiou as telas. Diferenças conhecidas: o nome antigo (BarberBook) no protótipo e os botões confirmar/recusar, que saíram com o RF11 | `docs/prototipo/` |
| 3.7 | E se fossem várias barbearias? | Hoje é uma barbearia só (decisão do modelo de dados). Viraria multi-tenant com uma tabela `barbearia` ligada a barbeiros e horários: trabalho futuro | `docs/modelo-de-dados.md` |

## C4 · Ambiente, implementação e versionamento (dono: Pedro)

| # | Pergunta | Resposta curta | Onde está |
|---|---|---|---|
| 4.1 | Como outra pessoa roda o projeto do zero? | Clona, cria o ambiente virtual, instala `requirements-dev.txt`, cria o banco PostgreSQL local, copia `.env.example` para `.env`, roda `migrate` e `runserver` | README; `docs/ambiente.md` |
| 4.2 | Por que PostgreSQL também no desenvolvimento? | A proteção contra reserva dupla usa trava de linha, que o SQLite ignora: o teste passaria com o código errado. Paridade entre desenvolvimento e produção (WIGGINS, *The Twelve-Factor App*, fator X, 2011) | ADR 0003; DEC – PostgreSQL no desenvolvimento local |
| 4.3 | Como funciona o fluxo de Git? | Uma branch por issue, PR com `Closes #N`, merge só com o CI verde (lint, migrations, testes contra PostgreSQL e GitGuardian). A `main` faz deploy sozinha na Vercel, e cada PR ganha uma URL de preview | Histórico de PRs no GitHub |
| 4.4 | Como dois clientes não marcam o mesmo horário? | Numa transação, o sistema trava a linha do barbeiro (`SELECT ... FOR UPDATE`) e confere a agenda de novo antes de gravar. O segundo espera e encontra o horário ocupado | ADR 0004 |
| 4.5 | Onde ficam as senhas e chaves? | Em variáveis de ambiente: `.env` local (fora do Git) e as variáveis do projeto na Vercel. O GitGuardian verifica cada PR | `.env.example`; `.gitignore` |

## C5 · Qualidade e testes (dono: Pedro)

| # | Pergunta | Resposta curta | Onde está |
|---|---|---|---|
| 5.1 | Quantos testes e qual a cobertura? | 318 testes e 98,5% de cobertura, medidos pelo pytest-cov no GitHub Actions. O piso do RNF04 é 60% e o CI falha abaixo disso | Aba Actions; issue #35 |
| 5.2 | Por que 98% se a meta era 60%? | Porque cada critério de aceitação virou pelo menos um teste. A cobertura alta é consequência, não meta | Issue #35 |
| 5.3 | Como testaram a concorrência? | Três testes com threads reais no PostgreSQL: dois clientes no mesmo horário, barbeiro contra cliente e bloqueio contra agendamento. Sem a trava, o primeiro deu `['gravado', 'gravado']`; com ela, `['gravado', 'recusado']` | `test_criar_agendamento.py`, `test_agendar_pelo_barbeiro.py`, `test_bloquear_horario.py`; ADR 0004 |
| 5.4 | Defeitos foram registrados? | Sim, como issues ou dentro do PR que os achou. Ex.: a #82 (tela inicial ainda dizia "Em construção", label `bug`) e o teste instável corrigido no PR #75 | Issues com label `bug`; PR #75 |
| 5.5 | E os testes de interface? | Desde a v1.1.0, as telas são testadas com dados extremos: nomes longos, listas vazias, 30 agendamentos, dia cheio. E um teste garante que nenhuma página puxa arquivo de fora (plano B sem internet) | `test_visual_base.py`, `test_painel_visual.py` |

## C6 · Gerenciamento do projeto (dono: Lucas)

| # | Pergunta | Resposta curta | Onde está |
|---|---|---|---|
| 6.1 | Qual é o caminho crítico? | Stack e modelo de dados → ambiente → cadastros → agendamento → IT2 → Should → deploy e release → IT3 → defesa. Sem folga, por isso o risco R1 é Alto | A04 em `docs/gestao/README.md` |
| 6.2 | Qual risco quase aconteceu e o que fizeram? | R5, deploy falhar na véspera. Mitigação: primeiro deploy já em 27/11 e deploy a cada merge. Contingência: demo local ensaiada, sem CDN | A07 |
| 6.3 | Como o quadro reflete o repositório? | Cada card é uma issue; o PR com `Closes #N` move o card para Done. Limite de 2 cards em andamento por pessoa | GitHub Projects |
| 6.4 | Como mediram o andamento? | Valor planejado no A09 e valor agregado nas sextas (EVM); burndown pelas issues fechadas por marco | A09 no kit |
| 6.5 | Como trataram mudanças de escopo? | Toda mudança passa pelo A10 (registro de mudanças), com motivo e impacto; as de arquitetura e requisito também viram ADR | A10; ADRs 0006 a 0008 |
| 6.6 | Por que 3 pessoas é um tamanho bom? | 3 pessoas têm 6 vias de comunicação, n × (n − 1), o que mantém a coordenação simples (SOMMERVILLE, *Engenharia de Software*, 10. ed., p. 627) | A06 |
| 6.7 | Qual a meta do TAP e foi cumprida? | Versão 1.0 com os 11 Must, cobertura ≥ 60% e link público até a defesa. Cumprida em 30/11 (v1.0.0), e a v1.1.0 saiu em 02/12 | A01 |

## C7 · Sustentação e encerramento (dono: Pedro)

| # | Pergunta | Resposta curta | Onde está |
|---|---|---|---|
| 7.1 | Quantas releases e por que tantas? | 7 (v0.1.0 a v1.1.0), uma por bloco entregue. Cada uma é demonstrável, serve de ponto de volta e é evidência para o aceite | Releases; CHANGELOG |
| 7.2 | Por que a v1.1.0 é *minor* e não *patch*? | Pelo Versionamento Semântico, *patch* é só correção. O design trouxe funcionalidade nova (resumo antes de confirmar, atalhos, resumo do dia) sem quebrar URL nem dado | CHANGELOG |
| 7.3 | Como alguém assume o sistema amanhã? | README, `docs/ambiente.md`, 8 ADRs e o roteiro de retomada (#39) | `docs/` |
| 7.4 | O que foi o aceite? | O checklist do A11 confere os 11 Must, a cobertura, a release e a documentação, item por item com evidência. Quem aceita é o professor (A06) | A11 |
| 7.5 | Uma lição aprendida que vocês levariam para o próximo projeto | Ex. L05: CI e deploy desde a primeira semana, para achar falhas de integração cedo. Ou: testar o incremento rodando antes de dar o requisito por certo (o caso do RF11) | A12 (L01 a L06) |

## C8 · Perguntas "pegadinha" para treinar

| Pergunta | Ponto principal da resposta |
|---|---|
| "Quem escreveu o código? Os outros sabem explicar?" | O código passou por PR revisado (risco R2), e o ensaio cruzado existe para isso. Qualquer um explica a trava de linha (4.4) e o fluxo do agendamento |
| "O Django Admin não é preguiça?" | RF16 e RF17 estão feitos e testados (18 testes). É a ferramenta do framework para gestão interna, e o tempo foi para o que o cliente vê (YAGNI: BECK, *Extreme Programming Explained*, 1999). ADR 0008 |
| "Tem um botão 'Confirmar horário'. O RF11 não voltou?" | Não. O RF11 era o **barbeiro** confirmar depois. O botão é o **cliente** revisar antes de gravar, uma prevenção de erro (NIELSEN, *10 Usability Heuristics*, 1994, heurística 5) |
| "Por que o barbeiro não se cadastra sozinho?" | Segurança: aberto, qualquer pessoa aparecia na vitrine como barbeiro. Menor privilégio: só o admin cria contas com mais poder |
| "Usaram IA? Então quem fez foi o Claude?" | Usamos o Claude como assistente: ele rascunhava testes a partir dos nossos critérios de aceitação, sugeria casos de borda e ajudou a achar a causa do teste instável (#75). Cada mudança passou por revisão e pelo CI, e o uso está declarado nos commits. Prova de domínio: tiramos a trava e o teste de concorrência falhou |
| "Se o site cair agora?" | Rodamos local: sem CDN, funciona sem internet externa, e a demo local foi ensaiada na véspera (R5) |
| "Por que mudaram o nome duas vezes?" | Identidade da equipe; não mexeu em requisito. Repositório e Vercel renomeados com redirecionamento, e está registrado no CHANGELOG e no A10 |

## Referências citadas

| Referência | Usada em |
|---|---|
| SOMMERVILLE, I. *Engenharia de Software*. 10. ed. Pearson, 2018 | 2.5, 3.1, 6.6 e plano de gestão (cap. 22–25) |
| BECK, K. et al. *Manifesto para Desenvolvimento Ágil de Software*, 2001 | 2.4 (citação literal) |
| SCHWABER, K.; SUTHERLAND, J. *The Scrum Guide*, 2020 | 2.6 |
| ANDERSON, D. J. *Kanban*. Blue Hole Press, 2010 | 2.6, 6.3 |
| NYGARD, M. *Documenting Architecture Decisions*, 2011 | 3.5 |
| WIGGINS, A. *The Twelve-Factor App*, fator X, 2011 | 4.2 |
| BECK, K. *Extreme Programming Explained*, 1999 (YAGNI) | C8 |
| NIELSEN, J. *10 Usability Heuristics*, 1994 | C8 |
| KRUG, S. *Não me faça pensar*, 2000 | DEC – Agendamento nasce confirmado |
| Django Software Foundation. *The Django admin site* (Django 5.2) | ADR 0008 |

# Roteiro da apresentação final (07/12/2026)

> Parte da issue #32 (roteiro de 15–20 min). A linha do tempo U1–U7 (Ficha 1) e as fichas do Caderno de Dinâmicas continuam com o Lucas.

**Formato (rubrica do professor Uender):**
- de **15 a 20 minutos**, seguidos de **perguntas individuais** a cada integrante;
- a nota é dada na defesa, considerando a evolução nas três iterações;
- a defesa tem ênfase no **C8**: **todos respondem sobre qualquer parte** e justificam as decisões **citando autor e obra**.

**Site:** <https://corte-logo.vercel.app> · **Repositório:** <https://github.com/PedroBaliz/corte-logo> · **Releases:** [v1.0.0 · MVP](https://github.com/PedroBaliz/corte-logo/releases/tag/v1.0.0) (escopo) e [v1.1.0 · Identidade e experiência](https://github.com/PedroBaliz/corte-logo/releases/tag/v1.1.0) (identidade visual, versão da demo)

**Slides (Google Slides):** <https://docs.google.com/presentation/d/15-VGo_p6Rqp4UDYhnW-bRohs7_pmlZTUttiSO_dV4ag/edit>. São 11 slides, um por bloco, com a fala nas anotações do apresentador. Na véspera, baixar em PDF (Arquivo → Fazer download → PDF) para o plano B sem internet.

## Estrutura (17 min 30)

| # | Bloco | Tempo | Quem fala | Critério | O que mostrar |
|---|---|---|---|---|---|
| 1 | Problema e contexto | 1 min 30 | Lucas | — | Barbearias pequenas agendam por WhatsApp ou caderno: conflito de horário, falta e cliente perdido. Opção B, projeto pessoal |
| 2 | Jornada | 2 min 30 | Lucas | C1 | Linha do tempo U1–U7 (Ficha 1) e matriz de rastreabilidade (Ficha 3): problema → BPMN → requisitos → modelo → código → testes → release. **Mostrar a página de releases** (v0.1.0 → v1.1.0): a evolução nas três iterações |
| 3 | Processo e requisitos | 2 min 30 | Matheus | C2 | BPMN to-be (`docs/bpmn/`), histórias com critérios de aceitação nas issues, backlog MoSCoW no GitHub Projects e **mudanças de escopo com ADR** (RF11 retirado; RF19 e RF20 novos). **Abrir a ADR 0006** ao falar do RF11: é a prova de que a mudança foi registrada com o motivo |
| 4 | Projeto do sistema | 2 min | Matheus | C3 | Arquitetura e UML (`docs/arquitetura/`), modelo de dados, protótipo no Figma (`docs/prototipo/`). **Citar as ADRs de arquitetura** junto de cada escolha: 0001 (Django), 0002 (Vercel), 0004 (trava contra reserva dupla) e 0005 (regras em `services.py`) |
| 5 | **Demo ao vivo** | 4 min | Pedro | C4 | Roteiro da demo abaixo. Abrir dizendo "esta é a v1.1.0, a 7ª release" |
| 6 | Qualidade | 2 min | Pedro | C5 | CI verde no PR, **318 testes, 98,5% de cobertura**, os 3 testes de concorrência, o teste instável achado e corrigido (#75), **como o Claude (IA) ajudou nos testes** e os testes de interface com dados extremos (v1.1.0). Fala completa abaixo |
| 7 | Gestão | 2 min | Lucas | C6 | Kit A01–A12, caminho crítico, riscos com dono, EVM, Kanban ligado aos PRs e registro de mudanças (A10) |
| 8 | Encerramento | 1 min | Pedro e Matheus | C7 | Como outra pessoa assume o projeto: README (20 s) e roteiro de retomada (#39); aceite e uma lição aprendida (#40); frase final |
| | **Total** | **17 min 30** | | | Sobram 2 min 30 de folga até os 20 |

**Releases e ADRs não ficam para o final** (ajuste de 04/12): cada ADR aparece junto da decisão que registra (blocos 3 e 4) e as releases aparecem na rastreabilidade e na demo (blocos 2 e 5). O C7 continua coberto, e o encerramento fica curto.

**Regra de ouro:** cada um apresenta a sua parte, mas **todos estudam todas**. A rubrica avalia se qualquer integrante responde sobre qualquer parte.

## Roteiro da demo (4 min)

A demo usa a **v1.1.0**, com a identidade Corte Logo. As telas mudaram em relação à v1.0.0: quem ensaiou antes de 02/12 precisa ensaiar de novo.

**Preparar antes (na véspera, em produção):**
- uma aba logada como **cliente** e outra, em janela anônima, como **barbeiro**. As senhas ficam com o Pedro e **não vão para slides nem para este documento**;
- o barbeiro com pelo menos 2 serviços ativos e **um bloqueio de almoço hoje**, para a linha do tempo mostrar o bloqueio listrado;
- o cliente **sem agendamento futuro**, para o "Horário confirmado" aparecer limpo na demo;
- conferir que o horário escolhido no passo 3 está livre e que a barbearia abre no dia.

| Passo | Tempo | Tela | O que fazer | O que dizer |
|---|---|---|---|---|
| 1 | 0:20 | Início `/` (deslogado) | Mostrar a chamada e o "Como agendar", que fecha com "Ver horários livres" | "A proposta em uma frase: agendar sem mensagem nem espera. Esta é a identidade da v1.1.0, com as cores da logo" |
| 2 | 0:20 | Vitrine `/servicos/` | Filtrar por barbeiro | "Qualquer pessoa vê serviços, preços, duração e barbeiro" (RF13) |
| 3 | 0:50 | Agendar (aba do cliente) | Escolher o serviço, tocar num dia nos atalhos, escolher um horário, mostrar o resumo e **Confirmar horário** | "As etapas mostram onde o cliente está. A grade vai de 15 em 15 min e só mostra o que cabe no expediente, sem conflito nem bloqueio (RF05). Ele confere o resumo e confirma; o horário já nasce confirmado, sem esperar o barbeiro (RF06, ADR 0006)" |
| 4 | 0:20 | Meus agendamentos | Apontar o cartão "Horário confirmado" e as cores dos status | "Próximos e anteriores, com o preço gravado e o status em cores (RF08). Dá para cancelar o que ainda não começou (RF07)" |
| 5 | 0:40 | Painel do barbeiro (outra aba) | Recarregar: aparece a novidade. Mostrar o resumo de hoje e a linha do tempo | "O barbeiro é avisado (RF15) e clica em Entendi. No topo, quantos atendimentos tem hoje e qual é o próximo. A agenda do dia vira uma linha do tempo, com o almoço bloqueado em listras (RF09, RF20). As setas navegam entre os dias" |
| 6 | 0:30 | Agendar para um cliente | Ação rápida no painel; agendar só com nome e telefone | "Cliente que pediu por WhatsApp, mesmo sem conta, com as mesmas regras e a mesma trava (RF19)" |
| 7 | 0:20 | Bloquear horário | Tentar bloquear por cima de um agendamento | "Não deixa: mostra o conflito. Bloqueio e agendamento nunca ficam no mesmo horário (RF10, ADR 0004)" |
| 8 | 0:20 | Cancelar como barbeiro | Cancelar o agendamento do passo 3 e voltar à aba do cliente | "O cliente vê 'Cancelado pelo barbeiro', em vermelho (RF20)" |
| 9 | 0:20 | `/admin/` | Lista de agendamentos com filtros | "O dono vê tudo e cadastra barbeiros; o cadastro público foi fechado (RF16, RF17, ADR 0008)" |
| | **4:00** | | | |

**Se o tempo apertar:** pule o passo 7 e diga a frase dele no passo 6.

**Plano B (risco R5):** o Bootstrap, a fonte e o CSS são servidos pelo próprio site, sem CDN, então a demo local funciona mesmo sem internet externa. Se a Vercel falhar, rodar local (`python src/manage.py runserver`, PostgreSQL local com dados de demonstração preparados antes). **Não haverá vídeo** (decisão de 02/12): a apresentação é ao vivo na sala, e o plano B é a demo local, **ensaiada na véspera** no notebook que vai para a sala.

## Fala do bloco 6 · Qualidade (2 min, Pedro)

**Abas abertas antes:** um PR com o CI verde (ex.: #105), o log do `pytest` no Actions (318 passed e a cobertura) e o PR #75.

| Tempo | Tela | O que dizer |
|---|---|---|
| 0:00–0:20 | PR com o CI verde | "Nenhum código entra na `main` sem o CI verde. A cada PR, o GitHub Actions roda o lint, confere se falta migration, roda todos os testes contra **PostgreSQL**, o mesmo banco de produção, e passa o GitGuardian, que procura senha vazada" |
| 0:20–0:40 | Log do pytest | "São **318 testes** e **98,5% de cobertura**. O RNF04 pedia 60%, e o CI falha abaixo disso. Passamos muito do piso porque **cada critério de aceitação das issues virou pelo menos um teste**" |
| 0:40–1:00 | (fala) | "Os mais importantes são os de **concorrência**: três testes com duas threads reais ao mesmo tempo (dois clientes, barbeiro contra cliente, bloqueio contra agendamento). Sem a trava, o primeiro gravou **dois** agendamentos no mesmo horário; com a trava, um grava e o outro é recusado. É a prova de que a ADR 0004 funciona" |
| 1:00–1:15 | PR #75 | "Os testes também acharam defeito: um teste dos avisos passava 2 vezes em 5. No Windows, o relógio tem resolução de cerca de 15 ms e dois eventos empatavam na ordenação. Corrigimos ordenando pelo horário do atendimento" |
| 1:15–1:45 | (fala) | "Usamos o **Claude**, um assistente de IA para programação, e ele deixou essa parte bem mais fácil. Ele transformava cada critério de aceitação (Dado/Quando/Então) num rascunho de teste e sugeria os casos de borda: horário no passado, serviço inativo, conflito. Montou o teste de concorrência com threads, que é trabalhoso de configurar, e rodava a suíte e o lint antes de cada PR. No teste instável, ele repetiu o teste até achar o padrão e chegou na causa do relógio. **Mas a responsabilidade é nossa**: todo teste foi conferido, o CI decide o merge, e para provar que o teste de concorrência vale, tiramos a trava e vimos ele falhar. Os commits em que ele ajudou estão marcados como coautoria no histórico" |
| 1:45–2:00 | (fala) | "Na v1.1.0, testamos as telas com **dados extremos** (nome longo, lista vazia, dia cheio), e um teste garante que **nenhuma página carrega arquivo de fora**: é o que permite a demo local se a Vercel cair" |

**Passagem:** "Isso é a qualidade do código. Agora o Lucas mostra como a gente geriu o projeto."

**Se faltar tempo:** corte os dados extremos (1:45–2:00). A concorrência e o Claude ficam.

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
| O RF11 saiu, mas agora tem um botão "Confirmar horário". Não é contraditório? | Não: o RF11 era o **barbeiro** confirmar depois (o cliente ficava sem resposta). O botão é o **cliente** revisar o que escolheu antes de gravar, uma prevenção de erro (Nielsen, *10 Usability Heuristics*, 1994, heurística 5). Ao confirmar, o horário já é dele (ADR 0006) |
| Por que mudar o visual depois da entrega final? Isso não é mudança de escopo? | Não mudou requisito, URL nem dado: só a apresentação. Por isso é *minor* (v1.1.0), pelo Versionamento Semântico. Registrado no CHANGELOG e no A10 |
| Como vocês decidiram as cores e garantiram que dá para ler? | Cores medidas na logo (`docs/marca/`); contraste conferido pelo nível AA da WCAG 2.1 (4,5:1 para texto). Por isso o texto dourado é mais escuro (`#8A6100`) e o botão dourado tem texto azul-marinho |
| E se a internet da sala cair? | Risco R5: sem CDN, tudo é servido pelo próprio site; um teste garante que nenhuma página aponta para endereço externo. E a demo local, ensaiada na véspera |
| Se o Claude escreveu os testes, vocês entendem o que eles fazem? | Sim: o Claude fez rascunhos a partir dos **nossos** critérios de aceitação, e cada teste foi lido, ajustado e aprovado no CI. A prova é o teste de concorrência: tiramos a trava de propósito e ele falhou. Qualquer um explica a trava (ADR 0004) e o fluxo do agendamento. O uso está declarado nos commits (coautoria) |
| E se fosse vender para várias barbearias? | Modelo de dados, decisão "Uma barbearia só": vira multi-tenant com uma tabela `barbearia` (trabalho futuro) |

## Checklist até 07/12

- [ ] **Lucas:** linha do tempo U1–U7 (Ficha 1) e fichas do Caderno de Dinâmicas (#32); A10 com as mudanças de 28/11, 30/11, 01/12 e 02/12 (troca de nome e o passo de confirmação no agendar da v1.1.0); aceite e lições (#40)
- [ ] **Matheus:** roteiro de retomada (#39); revisar o UML atualizado (PR #79)
- [x] **Pedro:** design publicado na v1.1.0 (02/12)
- [ ] **Pedro:** dados de demonstração preparados na véspera, em produção e no PostgreSQL local (bloqueio de almoço, cliente sem agendamento futuro); ensaiar a demo local (`runserver`) no notebook que vai para a sala
- [ ] **Todos:** ler as notas DEC do MemorySmith e as 8 ADRs; ensaiar a demo da v1.1.0 (as telas mudaram); ensaio cruzado em 06/12 (#42), em que cada um apresenta a parte de outro, com o banco de perguntas em [`ensaio-cruzado.md`](ensaio-cruzado.md)

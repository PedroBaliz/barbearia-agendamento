# Changelog

Mudanças relevantes de cada versão. O formato segue o [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e as versões seguem o [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [Não lançado]

Documentação e gestão para a defesa de 07/12, e um ajuste na tela inicial.

### Adicionado

- **Banco de perguntas do ensaio cruzado** (#42), em `docs/entregas/ensaio-cruzado.md`: roteiro de 60 min e perguntas por critério (C1 a C8), com resposta curta, onde está a evidência e as referências (autor e obra).
- **Linha do tempo da jornada U1–U7** (Ficha 1), com a síntese das Fichas 1 a 3 e o roteiro da apresentação, em `docs/gestao/README.md` (#32, PR #99, Lucas). Com isso, o Marco IT1 (#33) foi fechado.

### Alterado

- **Fala do bloco de Qualidade** no roteiro (2 min), incluindo como o Claude (IA) ajudou nos testes, e a pergunta correspondente no roteiro e no banco do ensaio. A apresentação passa a 17 min 30.
- **Roteiro da apresentação:** releases e ADRs saem do encerramento e aparecem junto do que provam (releases nos blocos 2 e 5, ADRs nos blocos 3 e 4). O encerramento cai para 1 min, e a apresentação para 17 min.
- **Tela inicial: "Como agendar" no lugar dos serviços em destaque** (#102). A seção com 3 cartões e um botão "Agendar" em cada saiu, porque disputava atenção com o botão principal e repetia a vitrine. No lugar dela entra "Como agendar": os 3 passos e uma faixa azul-marinho com "Ver horários livres". A tela inicial não consulta mais o banco.
- **Roteiro da apresentação revisado para a v1.1.0** (PR #96): demo em 9 passos com tempo marcado (4 min), preparação na véspera, números atualizados (318 testes, 7 releases) e 4 perguntas novas sobre o design.
- **Plano B do risco R5 sem vídeo** (PR #97): a apresentação é ao vivo na sala, e a contingência passa a ser a demo local ensaiada na véspera. Atualizado no roteiro, no A07 (`docs/gestao/README.md`) e no kit.
- **Novos nomes das releases** (PR #98): `v1.0.0 · MVP` e `v1.1.0 · Identidade e experiência`, também nos milestones. As tags não mudaram.
- **Linha do tempo e fichas alinhadas com o sistema atual** (PR #100): RF11 marcado como retirado; RF15, RF19 e RF20 na jornada e no MoSCoW; resultado da meta SMART; roteiro igual ao oficial, de 8 blocos.

### Corrigido

- A frase "Equipe de 3 pessoas → 6 vias de comunicação" voltou para baixo da tabela RACI, no plano de gestão (PR #100).

## [1.1.0] – 2026-12-02 · Identidade e experiência

Novo nome, logo nova e todas as telas principais redesenhadas com a identidade da marca, **sem mudar o escopo**: os requisitos, as URLs e os dados continuam os mesmos da v1.0.0. É *minor* (e não *patch*) porque traz funcionalidade nova para quem usa: resumo e ações no painel, atalhos por perfil, confirmação antes de gravar o horário. Fecha as issues #82, #87, #88, #89 e #90.

### Adicionado

- **Identidade visual Corte Logo** (#87): tema claro com azul-marinho `#0B2A4A` e dourado `#E3AC33` (cores medidas na logo), fonte Montserrat, favicon e ícone para celular. Contraste AA: texto dourado em `#8A6100` e botão dourado com texto azul-marinho.
- **Bootstrap, fonte e CSS servidos pelo próprio site**, sem CDN, para a demonstração funcionar sem internet externa (plano B, risco R5). Um teste garante que nenhuma página aponta para endereço externo.
- Barra de navegação por perfil (visitante, cliente, barbeiro, admin) com a página atual marcada, e rodapé (#87).
- **Tela inicial** (#88): para o visitante, chamada com a logo, "Como funciona" em 3 passos e até 3 serviços em destaque; para quem está logado, boas-vindas e atalhos do perfil em cartões.
- **Vitrine** em grade de cartões (preço, duração, barbeiro e "Agendar"), com contagem e estado vazio que oferece ver todos os barbeiros (#88).
- **Agendar em etapas** (#89): serviço → data → horário, atalhos para os próximos 7 dias, horários separados em manhã, tarde e noite, e **resumo antes de confirmar** (tocar no horário não grava mais na hora).
- Depois de agendar, cartão **"Horário confirmado"** com serviço, barbeiro, data, hora e preço (#89).
- **Meus agendamentos** com bloco de data, contagem e **status em cores**: confirmado, concluído, cancelado por você, cancelado pelo barbeiro (#89).
- **Painel do barbeiro** (#90): resumo de hoje (atendimentos e próximo horário), barra de ações (agendar para cliente, bloquear horário, meus serviços), novidades em destaque e agenda em **linha do tempo** com bloqueios listrados.
- Testes de interface: `test_visual_base.py`, `test_inicio_vitrine.py`, `test_agendar_visual.py` e `test_painel_visual.py`, incluindo dados extremos (nomes longos, listas vazias, 30 agendamentos, dia cheio). **318 testes, 98,5% de cobertura.**

### Alterado

- **O projeto passou a se chamar Corte Logo**, com logo nova (`docs/marca/`). Em 01/12 ele tinha virado BarberBook, e em 02/12 a equipe trocou de novo, junto com a logo:
  - repositório renomeado para `PedroBaliz/corte-logo` (os endereços antigos, `barbearia-agendamento` e `barberbook`, redirecionam);
  - projeto da Vercel renomeado para `corte-logo`;
  - site no novo endereço <https://corte-logo.vercel.app> (os antigos, `barberbook-br.vercel.app` e `barbearia-agendamento-phi.vercel.app`, continuam funcionando);
  - telas, documentação, `pyproject.toml` e kit de gestão (`Kit_Artefatos_GP_CorteLogo.xlsx`) atualizados.
- Telas de bloqueios, agendar para um cliente e cancelar no mesmo visual (#90).
- Alvos de toque de no mínimo 44 px e campos de 16 px no celular (evita o zoom automático), e animações desligadas para quem pede menos movimento.

### Corrigido

- A tela inicial não mostra mais "Em construção" nem os textos da v0.3.0 (#82).
- A seta de "próximo dia" do painel foi conferida: navega corretamente, e agora há um teste que segue o link (#90).

## [1.0.0] – 2026-11-30 · MVP

Fecha o escopo do MVP. Os 11 Must já estavam prontos desde a v0.5.0; esta versão entrega os Should restantes, ajusta o escopo depois de testar o sistema rodando e registra as decisões em ADRs. Fecha as issues #8, #10, #15, #16, #17, #67 e #71. O #11 foi retirado do escopo.

### Adicionado

- RF08: "Meus agendamentos" mostra duas listas: **próximos** (do mais perto ao mais longe, inclusive o que está em andamento) e **anteriores** (do mais recente ao mais antigo). Cada item mostra data, horário, barbeiro, serviço, preço gravado no agendamento e status (#8).
- RF10: tela "Minhas indisponibilidades" no painel do barbeiro. Ele bloqueia um período (início, fim e motivo opcional), vê os próximos bloqueios e remove os seus, e os horários bloqueados somem da grade. Não é possível bloquear por cima de agendamento ativo: a tela lista os conflitos. O bloqueio usa a mesma trava de linha da reserva, então bloqueio e agendamento nunca ficam no mesmo horário (#10).
- RF15 (revisado): o painel do barbeiro mostra os agendamentos novos feitos por clientes, com o botão "Entendi" (#15).
- RF16: o admin vê os agendamentos de todos os barbeiros no Django Admin, com filtros por status, barbeiro e data e busca pelo cliente, com ou sem conta (#16).
- RF17: o admin cadastra barbeiros num passo só (conta + perfil, com as regras do RF04) e os desativa. A exclusão fica bloqueada para não quebrar o histórico, e o admin é avisado ao desativar um barbeiro com agendamentos futuros (#17).
- RF19: o barbeiro agenda para um cliente que pediu por mensagem, seja pela conta do cliente (e-mail) ou só com nome e telefone. Mesmas regras e mesma trava do RF06 (#67).
- RF20: o barbeiro cancela os próprios agendamentos que ainda não começaram, e o cliente vê "Cancelado pelo barbeiro". O painel avisa quando o cliente cancela ("Novidades") e mostra os bloqueios na agenda do dia (#71).
- ADRs 0004 (trava de linha contra reserva dupla), 0005 (regras em `services.py`), 0006 (agendamento nasce confirmado), 0007 (cliente sem conta no agendamento) e 0008 (Django Admin como painel do admin).
- Migrations `0003_cliente_sem_conta`, `0004_confirmado_direto_e_aviso` e `0005_cancelado_por`.
- Testes de aceitação de todos os RFs novos, com mais dois testes de concorrência real: barbeiro contra cliente no mesmo horário, e bloqueio contra agendamento.

### Alterado

- **O agendamento nasce confirmado** (decisão de 28/11, ADR 0006): a etapa de confirmar ou recusar deixava o cliente sem resposta. Os pendentes antigos viraram confirmados na migration 0004.
- **Só o admin cadastra barbeiros** (decisão de 30/11, ADR 0008): o cadastro público em `/contas/cadastro/barbeiro/` foi removido, porque deixava qualquer pessoa aparecer na vitrine como barbeiro. As regras do RF04 continuam no formulário usado pelo admin.
- `agendamento.cliente` passou a ser opcional, com `cliente_nome` e `cliente_telefone` para o cliente sem conta e uma constraint que exige um dos dois (ADR 0007).
- O modelo de dados ganhou os campos novos e as regras 5 a 7 revisadas.

### Removido

- RF11 (barbeiro confirma ou recusa): fechado como não planejado (ADR 0006).
- Rota pública de cadastro de barbeiro (`/contas/cadastro/barbeiro/`).

### Corrigido

- Os avisos do painel passaram a sair em ordem de horário do agendamento: a ordem anterior, por horário de alteração, empatava quando duas mudanças caíam no mesmo instante e deixava um teste instável (#75).

## [0.5.0] – 2026-11-28 · Agendamento

O coração do sistema: o cliente vê os horários livres, agenda sem conflito e cancela; o barbeiro vê a agenda do dia. Fecha as issues #5, #6, #7, #9 e #60. Com esta versão, **os 11 Must estão prontos** e o Marco IT2 (#37) está cumprido, 5 dias antes de 03/12.

### Adicionado

- ADR 0003 – PostgreSQL também no desenvolvimento local e passo a passo em `docs/ambiente.md` (pgAdmin 4 ou psql: usuário e banco `barbearia`, `DATABASE_URL`, `migrate`, problemas comuns) (#60).

- RF05: em `/agendar/?servico=`, o cliente escolhe a data e vê os horários livres do barbeiro, de 15 em 15 minutos. Um início só aparece se o serviço inteiro cabe no horário de funcionamento do dia, não se sobrepõe a agendamento pendente ou confirmado, não cruza bloqueio e ainda não passou; dia fechado mostra "Barbearia fechada neste dia". Regras em `agendamentos/services.py` (`horarios_livres`). Novas tabelas `agendamento` e `bloqueio_horario` (CheckConstraint `fim > inicio`), com bloqueios lançados pelo admin até o RF10 (#5).
- RF06: o cliente toca no horário livre e o agendamento é gravado como pendente, com `fim = início + duração` e o preço do serviço congelado. A conferência e a gravação ficam numa transação que trava a linha do barbeiro (`SELECT ... FOR UPDATE`): duas reservas simultâneas do mesmo horário resultam em uma gravada e outra recusada com "Horário não está mais disponível". O barbeiro vem sempre do serviço; serviço ou barbeiro inativo, passado e horário fora da grade são recusados; só clientes agendam. Nova tela `/meus-agendamentos/` com os próximos agendamentos (#6).
- RF07: em "Meus agendamentos", o botão Cancelar aparece só em agendamento pendente ou confirmado que ainda não começou; uma tela pede a confirmação e o cancelamento libera o horário na hora. Agendamento de outro cliente responde 404, mesmo trocando o ID na URL. A lista passa a mostrar também o que está em andamento (sem o botão) (#7).
- RF09: o painel do barbeiro mostra a agenda do dia em ordem de horário, com cliente, serviço, status e contagem; setas para o dia anterior e o próximo, e "Voltar para hoje". Cancelados e recusados não aparecem, e cada barbeiro vê só a própria agenda (`agenda_do_dia` em `agendamentos/services.py`) (#9).
- Teste de concorrência real (duas threads no PostgreSQL), que falha sem a trava; e o teste completo do critério 4 do RF18 (fechar o dia não cancela agendamentos).
- Testes de aceitação `test_listar_horarios.py`, `test_criar_agendamento.py`, `test_cancelar_agendamento.py` e `test_agenda_barbeiro.py`: 186 testes no total, cobertura de ~99%.
- Testes: tela de edição de serviço (GET) e healthcheck respondendo 503 quando o banco cai (#35).

### Alterado

- Ambiente local passa a usar PostgreSQL, como o CI e a produção. Motivo: o RF06 vai impedir reservas simultâneas do mesmo horário com trava de linha (`select_for_update`), que o SQLite ignora; com SQLite, um teste de concorrência passaria mesmo com a proteção errada. O SQLite continua disponível com `DATABASE_URL` vazia. Verificado em 26/11: 22 migrations e 114 testes passando no PostgreSQL 18 local (#60).

### Removido

- Checagem redundante de especialidade só com espaços no cadastro de barbeiro: o Django já remove os espaços e acusa "obrigatório" antes (código morto apontado na #35).

## [0.4.0] – 2026-11-26 · Serviços e horário

O que o agendamento precisa para calcular horários: os serviços de cada barbeiro, com preço e duração, a vitrine pública e o horário de funcionamento da barbearia. Fecha as issues #12, #13 e #18. Com esta versão, 7 dos 11 Must estão prontos.

### Adicionado

- RF12: o barbeiro cadastra, edita, desativa e reativa os próprios serviços em `/barbeiro/servicos/` (nome, descrição, preço e duração de 5 a 480 min). Nova tabela `servico` com CheckConstraint de preço e duração; `Servico.objects.disponiveis()` para a vitrine e o agendamento (#12).
- RF13: vitrine pública `/servicos/` com nome, barbeiro, descrição, preço em reais e duração; filtro por barbeiro; botão Agendar que abre `/agendar/?servico=` com o serviço já escolhido (pede login e volta depois). Nova app `agendamentos` (#13).
- RF18: o admin define em `/painel/horario/`, para cada dia da semana, se a barbearia abre e o horário de abertura e fechamento. Os 7 dias são salvos numa transação: um erro em qualquer dia não grava nenhum. Nova tabela `horario_funcionamento` com CheckConstraint (`fechamento > abertura`) e `HorarioFuncionamento.intervalo_do_dia()`, base do cálculo de horários livres do RF05 (#18).
- Mensagens de sucesso (`django.contrib.messages`) no layout base.
- Testes de aceitação `test_cadastro_servico.py`, `test_listar_servicos.py` e `test_horario_funcionamento.py`: 114 testes no total, cobertura de ~96%.

### Alterado

- Home: botão Ver serviços para todos e atalho Horário de funcionamento para o admin; painel do barbeiro com Meus serviços.
- Campos de formulário desenhados pelo filtro `bootstrap` (`core/templatetags/formularios.py`), que aceita qualquer widget: textarea, número, hora, checkbox e select.

## [0.3.0] – 2026-11-25 · Cadastro e acesso

Primeiros requisitos funcionais: os 4 Must de cadastro e acesso (RF01–RF04). Cliente e barbeiro criam conta, entram e saem, e o barbeiro tem um painel próprio. Fecha as issues #1, #2, #3 e #4.

### Adicionado

- RF01: cadastro de cliente em `/contas/cadastro/` com nome, e-mail e senha; a conta nasce com papel cliente e o usuário entra logado (#1).
- RF02: login por e-mail e senha em `/contas/entrar/`, logout por POST em `/contas/sair/` e página restrita `/contas/minha-conta/` (#2).
- RF04: cadastro de barbeiro em `/contas/cadastro/barbeiro/` com especialidade; tabela `barbeiro` (migration `0002_barbeiro`) e `Barbeiro.objects.disponiveis()` para o agendamento (#4).
- RF03: barbeiro entra pelo mesmo login e vai para o painel `/barbeiro/`; cliente ou barbeiro com perfil inativo recebem 403 no painel; página 403 no visual do sistema (#3).
- Testes de aceitação por requisito (`tests/test_cadastro_cliente.py`, `test_login_cliente.py`, `test_cadastro_barbeiro.py`, `test_login_barbeiro.py`): 55 testes, cobertura de ~95%.

### Alterado

- Home: botões Entrar e Criar conta para visitantes; Minha conta, Meu painel (barbeiro) e Sair para quem está logado. O botão do painel administrativo só aparece para staff.
- Testes de tela rodam em HTTPS (fixture `cliente_https`), como em produção atrás da Vercel.

### Segurança

- Login com mensagem única "E-mail ou senha inválidos" (não revela se o e-mail existe), logout só por POST e `next` restrito ao próprio site.

## [0.2.0] – 2026-11-25 · Ambiente, CI e deploy

Primeira versão com código: o ambiente completo, com o site no ar em <https://corte-logo.vercel.app>. Guia: [docs/ambiente.md](docs/ambiente.md). Fecha a issue #34.

### Adicionado

- Projeto Django 5.2 em `src/` (`config`, `contas`, `core`), configurado por variáveis de ambiente (`.env.example`).
- Usuário customizado com login por e-mail e papéis cliente, barbeiro e admin (tabela `usuario` do modelo de dados).
- Senhas com bcrypt (RNF02), página inicial responsiva no visual do protótipo (RNF03) e healthcheck `/saude/`.
- Testes com pytest + pytest-django e cobertura mínima de 60% (RNF04); lint e formatação com ruff.
- GitHub Actions: lint, checagem de migrations e testes contra PostgreSQL; job que aplica as migrations em produção a cada merge na `main`.
- Deploy na Vercel com PostgreSQL Neon; preview automático por pull request.
- ADR 0002 – Hospedagem na Vercel; guia `docs/ambiente.md`.

### Alterado

- Hospedagem prevista no ADR 0001 (Railway) substituída pela Vercel (mudança M04 do plano de gestão).
- Cronograma reajustado para a apresentação única em 07/12/2026 (mudança M03).

## [0.1.0] – 2026-11-25 · IT1 – Jornada e planejamento

Primeira versão. Contém só documentação, sem código ainda. Resumo da fase: [docs/entregas/IT1-jornada-e-planejamento.md](docs/entregas/IT1-jornada-e-planejamento.md).

### Adicionado

- Estrutura do repositório (`docs/`, `src/`, `tests/`), README e `.gitignore`.
- Backlog com 18 requisitos funcionais como issues (#1–#18), priorizados por MoSCoW, com critérios de aceitação *Dado/Quando/Então*, no GitHub Projects.
- BPMN To-Be do processo de agendamento (`docs/bpmn/`), em BPMN 2.0, com a v1 original e o registro das correções.
- ADR 0001 – Stack tecnológica: Python 3.12 + Django 5 + PostgreSQL, pytest e GitHub Actions.
- Modelo de dados: diagrama ER, dicionário de dados e regras de negócio.
- Modelo de desenvolvimento: iterativo e incremental, Scrum enxuto + Kanban, Definição de Pronto.
- Protótipo de interface (`docs/prototipo/`).

[1.1.0]: https://github.com/PedroBaliz/corte-logo/releases/tag/v1.1.0
[1.0.0]: https://github.com/PedroBaliz/corte-logo/releases/tag/v1.0.0
[0.5.0]: https://github.com/PedroBaliz/corte-logo/releases/tag/v0.5.0
[0.4.0]: https://github.com/PedroBaliz/corte-logo/releases/tag/v0.4.0
[0.3.0]: https://github.com/PedroBaliz/corte-logo/releases/tag/v0.3.0
[0.2.0]: https://github.com/PedroBaliz/corte-logo/releases/tag/v0.2.0
[0.1.0]: https://github.com/PedroBaliz/corte-logo/releases/tag/v0.1.0

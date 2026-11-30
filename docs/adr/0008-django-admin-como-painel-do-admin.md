# ADR 0008 – Django Admin como painel do administrador

- **Status:** aceita
- **Data:** 2026-11-30
- **Decidido por:** Pedro (Dev), para apertar o escopo e liberar tempo para o design antes de 06/12
- **Critérios relacionados:** C4 (implementação), C6 (gestão de escopo, A10)
- **Issues e PRs:** #16 (RF16) e #17 (RF17) · PRs #73 e #74

## Contexto

Faltando seis dias para a entrega, ainda havia três Should abertos (RF08, RF16 e RF17) e uma demanda nova: o visual do sistema precisava melhorar bastante, principalmente a tela inicial, a vitrine e o painel do barbeiro.

O RF16 (admin vê todos os agendamentos) e o RF17 (admin cadastra e remove barbeiros) são telas de **uso interno**, usadas só pelo dono da barbearia. O projeto já tinha o **Django Admin** configurado desde a v0.3.0, e ele já oferecia listas, filtros, busca e formulários para essas tabelas.

## Decisão

O **painel do administrador é o Django Admin** (`/admin/`). O RF16 e o RF17 são atendidos configurando-o, sem telas próprias:

| RF | Configuração |
|---|---|
| RF16 | `AgendamentoAdmin`: todos os agendamentos, filtros por status, barbeiro e data, busca pelo cliente com ou sem conta (ADR 0007), coluna "cancelado por" |
| RF17 | `BarbeiroAdmin`: cadastro num passo só (conta + perfil, com as regras do RF04); "remover" é a ação **Desativar**; **a exclusão está bloqueada** para não quebrar o histórico; aviso ao desativar um barbeiro com agendamentos futuros |

- O **admin da barbearia é o superusuário**, criado com `python manage.py createsuperuser`, que já recebe o papel `admin`.
- **Critério ajustado no RF17:** a issue pedia confirmação **antes** de desativar um barbeiro com agendamentos futuros; o admin mostra um **aviso depois**, e os agendamentos continuam marcados.
- **Só o admin cadastra barbeiros.** O cadastro público do RF04 (`/contas/cadastro/barbeiro/`) foi fechado: ele deixava qualquer pessoa criar uma conta de barbeiro e aparecer na vitrine. As regras do RF04 continuam as mesmas, no mesmo formulário, agora usado pelo admin.
- O RF18 (horário de funcionamento) continua com tela própria, porque já estava pronto desde a v0.4.0.

## Alternativas consideradas

| Alternativa | Por que não |
|---|---|
| Telas próprias no visual do app | De 1 a 2 dias de trabalho para telas que só o dono usa, tirados do design que o cliente vê |
| Tirar o RF16 e o RF17 do escopo | Perderia dois Should, e o admin teria só o Django Admin sem configuração e sem testes |

## Consequências

- **Positivas:**
  - os dois Should foram fechados em cerca de 1h30, com 18 testes, e o tempo foi para o design;
  - fechar o cadastro público eliminou um risco de segurança: um desconhecido se passar por barbeiro na vitrine.
- **Negativas:**
  - o painel do admin tem o visual padrão do Django, diferente do resto do app;
  - o admin precisa ser superusuário: não há um papel de admin com permissões limitadas;
  - um barbeiro novo depende do dono da barbearia para ganhar acesso.
- **Gestão:** a mudança precisa entrar no **registro de mudanças (A10)**, junto com a do [ADR 0006](0006-agendamento-nasce-confirmado.md).

# ADR 0006 – Agendamento nasce confirmado (sem etapa de confirmação)

- **Status:** aceita
- **Data:** 2026-11-28 (registrada em 2026-11-30)
- **Decidido por:** Pedro (Dev), depois de testar o fluxo no ambiente local
- **Substitui:** o RF11 (barbeiro confirma ou recusa), fechado como não planejado
- **Critérios relacionados:** C2 (requisitos), C4 (implementação), C6 (gestão de mudanças, A10)
- **Issues e PRs:** #11, #15 (revisado), #71 · PRs #69/#70 e #72

## Contexto

No backlog original, o agendamento do cliente nascia **pendente**, e o barbeiro confirmava ou recusava (RF11, Should). Ao testar o sistema rodando, apareceram três problemas:

1. **O cliente fica sem saber se tem horário.** "Pendente" não é uma resposta: ele pode desistir ou marcar em outra barbearia enquanto espera.
2. **O barbeiro ganha uma tarefa a mais no meio do atendimento**, e não há nada que force a confirmação a acontecer. Antes do RF11 existir, todo agendamento ficaria pendente para sempre.
3. **Recusar depois é pior do que impedir antes.** Se o barbeiro não pode atender num horário, o certo é esse horário nem aparecer.

## Decisão

- Todo agendamento **nasce `confirmado`**, seja do cliente (RF06) ou do barbeiro (RF19).
- O **RF11 sai do escopo** (MoSCoW Won't).
- O barbeiro mantém o controle com três recursos:
  - **bloqueia antes** os horários em que não vai atender (RF10);
  - é **avisado no painel** quando um cliente agenda ou cancela (RF15 e RF20);
  - **cancela** o agendamento se surgir um imprevisto (RF20), e o cliente vê "Cancelado pelo barbeiro".
- A migration `0004_confirmado_direto_e_aviso` converteu os agendamentos pendentes que já existiam em confirmados. Os valores `pendente` e `recusado` continuam aceitos no banco, só para não invalidar o histórico.

## Alternativas consideradas

| Alternativa | Por que não |
|---|---|
| Manter o RF11 como estava | Os três problemas do contexto |
| Confirmação automática depois de X horas sem resposta | Mantém a incerteza do cliente durante X horas e acrescenta uma tarefa agendada, que o deploy serverless (ADR 0002) não tem de forma simples |
| Confirmação opcional, configurável por barbeiro | Duplica os fluxos e os testes sem um pedido real |

## Consequências

- **Positivas:** o fluxo do cliente fica com um passo a menos e a resposta é imediata; o código perde um estado intermediário.
- **Negativas:** o barbeiro não pode recusar um cliente específico; ele precisa cancelar, e o cliente vê o cancelamento.
- **Gestão:** é uma mudança de escopo sobre um Should aprovado, por isso precisa entrar no **registro de mudanças (A10)**. O detalhe está na seção "Mudança de escopo (28/11)" do README do GitHub Projects.

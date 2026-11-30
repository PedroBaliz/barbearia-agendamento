# ADR 0007 – Cliente sem conta guardado no próprio agendamento

- **Status:** aceita
- **Data:** 2026-11-28 (registrada em 2026-11-30)
- **Critérios relacionados:** C3 (projeto e modelo de dados), C4 (implementação)
- **Issue:** #67 (RF19) · PR #68

## Contexto

O RF19 permite que o barbeiro agende para um cliente que pediu por WhatsApp, telefone ou no balcão. Muitas vezes essa pessoa **nunca se cadastrou** no sistema, e o barbeiro sabe só o nome e o telefone dela.

No modelo original, `agendamento.cliente_id` era obrigatório e apontava para uma conta de usuário, que exige e-mail único e senha.

## Decisão

- `agendamento.cliente_id` passa a ser **opcional**.
- Entram os campos **`cliente_nome`** e **`cliente_telefone`**, preenchidos só quando não há conta.
- A constraint **`agendamento_com_cliente_ou_nome`** garante, no próprio banco, que todo agendamento tem uma conta **ou** um nome.
- A propriedade `Agendamento.nome_do_cliente` devolve o nome certo nos dois casos, e as telas usam só ela.
- Se o barbeiro informa um e-mail, ele precisa ser de uma conta de **cliente** ativa; e-mail de barbeiro ou de admin é recusado.

Migration: `0003_cliente_sem_conta`.

## Alternativas consideradas

| Alternativa | Por que não |
|---|---|
| Criar uma conta "fantasma" para o cliente sem cadastro | Exigiria inventar um e-mail único, criaria contas que ninguém usa, e a pessoa não conseguiria se cadastrar depois com o e-mail verdadeiro sem um processo de fusão de contas |
| Tabela separada `cliente_avulso` | Uma tabela e um relacionamento a mais para guardar dois campos, sem ganho para o MVP |
| Obrigar o barbeiro a cadastrar o cliente antes | Atrito justamente no caso de uso (atender rápido pelo WhatsApp) |

## Consequências

- **Positivas:** o barbeiro agenda em segundos, e o modelo continua com uma tabela de agendamento só.
- **Negativas:**
  - o cliente sem conta não vê os próprios agendamentos nem pode cancelar; quem cancela é o barbeiro (RF20);
  - se a pessoa criar uma conta depois, os agendamentos antigos não são ligados a ela automaticamente.

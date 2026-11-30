# ADR 0005 – Regras de negócio numa camada de serviço

- **Status:** aceita
- **Data:** 2026-11-28 (registrada em 2026-11-30)
- **Critérios relacionados:** C4 (implementação), C5 (qualidade e testes)
- **Issues:** #5 a #10, #15, #67, #71

## Contexto

As regras de horário (regras 1 a 4 do [modelo de dados](../modelo-de-dados.md)) são usadas em vários lugares:

- a grade de horários do cliente (RF05) e a do barbeiro (RF19);
- a reserva do cliente (RF06) e a do barbeiro (RF19);
- o bloqueio de horários (RF10), que precisa saber se há agendamento no período;
- o cancelamento, pelo cliente (RF07) ou pelo barbeiro (RF20).

O padrão do Django seria escrever cada regra dentro da view que a usa, mas assim a mesma regra ficaria copiada em várias views, e testá-la exigiria simular uma requisição HTTP inteira.

## Decisão

As regras ficam em **`src/agendamentos/services.py`**, em funções Python comuns. As views só leem o formulário, chamam o serviço e mostram o resultado.

| Função | Regra |
|---|---|
| `horarios_livres()` | Grade de 15 min: dentro do funcionamento, sem conflito, fora de bloqueios e no futuro |
| `_reservar()` | Trava de linha, conferência e gravação ([ADR 0004](0004-trava-de-linha-contra-reserva-dupla.md)), usada por `criar_agendamento()` e `agendar_pelo_barbeiro()` |
| `_cancelar()` | Só agendamento ativo que não começou; registra quem cancelou. Usada por `cancelar_agendamento()` e `cancelar_pelo_barbeiro()` |
| `criar_bloqueio()` | Recusa o período que cruza agendamento ativo |
| `agenda_do_dia()`, `bloqueios_do_dia()`, `avisos_do_barbeiro()` | Consultas do painel do barbeiro |

Os erros de regra são **exceções com a mensagem para o usuário** (`HorarioIndisponivel`, `NaoCancelavel`, `ConflitoComAgendamento`). A view só faz `except` e mostra a mensagem.

## Alternativas consideradas

| Alternativa | Por que não |
|---|---|
| Regras nas views (padrão do Django) | Duplicaria a regra entre o fluxo do cliente e o do barbeiro, e todo teste precisaria de uma requisição |
| Regras nos models (`Agendamento.save()`, `clean()`) | `save()` não é o lugar para uma transação com trava sobre outra tabela (o barbeiro), e esconderia efeitos colaterais de quem só quer gravar um registro |
| Arquitetura em camadas completa (repositórios, casos de uso, injeção de dependência) | Burocracia demais para um MVP de seis telas. Um módulo de funções resolve |

## Consequências

- **Positivas:**
  - quando o RF19 e o RF20 chegaram, a regra que já existia foi extraída para uma função comum (a reserva do RF06 virou `_reservar`, e o cancelamento do RF07 virou `_cancelar`), sem copiar código;
  - cada regra tem testes que chamam a função de serviço diretamente, além dos testes das telas.
- **Negativas:** quem conhece só o Django "de tutorial" precisa saber que a regra não está na view. O comentário no topo de `services.py` explica isso.

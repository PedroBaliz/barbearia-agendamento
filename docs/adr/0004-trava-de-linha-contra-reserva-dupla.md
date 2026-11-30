# ADR 0004 – Trava de linha no barbeiro contra reserva dupla

- **Status:** aceita
- **Data:** 2026-11-28 (registrada em 2026-11-30)
- **Depende de:** [ADR 0003](0003-postgresql-no-desenvolvimento-local.md) (PostgreSQL também no desenvolvimento local)
- **Critérios relacionados:** C4 (implementação), C5 (qualidade e testes)
- **Issues:** #6 (RF06), #67 (RF19), #10 (RF10)

## Contexto

A regra mais sensível do sistema é a **regra 1 do [modelo de dados](../modelo-de-dados.md)**: um barbeiro não pode ter dois agendamentos ativos que se sobreponham.

Conferir a agenda e depois gravar não basta. Se dois clientes confirmam o mesmo horário ao mesmo tempo, os dois conferem antes de qualquer um gravar, os dois veem o horário livre, e os dois são gravados. O mesmo vale para um cliente agendando enquanto o barbeiro bloqueia aquele período (RF10).

A sobreposição é entre **intervalos** (09:30–10:00 bate com 09:45–10:15), e por isso uma constraint `unique` no banco não resolve: ela só compara valores iguais.

## Decisão

Toda operação que **ocupa** a agenda de um barbeiro roda numa transação que, **antes** de conferir a agenda, trava a linha desse barbeiro:

```python
with transaction.atomic():
    barbeiro = Barbeiro.objects.select_for_update().get(pk=servico.barbeiro_id)
    if inicio not in horarios_livres(barbeiro, servico, data):
        raise HorarioIndisponivel(...)
    Agendamento.objects.create(...)
```

- Quem chega segundo **espera** a transação do primeiro terminar. Ao conferir, já encontra o horário ocupado e recebe "Horário não está mais disponível. Escolha outro."
- A mesma trava é usada pela reserva do cliente (RF06), pela do barbeiro (RF19, via `_reservar()`) e pelo bloqueio de horários (RF10, `criar_bloqueio()`). Por isso as três nunca se cruzam.
- A trava é **por barbeiro**: reservas com barbeiros diferentes não esperam umas pelas outras.

## Alternativas consideradas

| Alternativa | Por que não |
|---|---|
| Só conferir e gravar, sem trava | É exatamente a corrida descrita no contexto |
| Constraint de exclusão do PostgreSQL (`EXCLUDE USING gist` com `tstzrange`) | Garante no próprio banco, mas exige a extensão `btree_gist` no Neon e uma migration em SQL puro, e não cobre o bloqueio, que fica em outra tabela. A trava resolve os três casos com código Django comum |
| Nível de isolamento `SERIALIZABLE` | Protege, mas obriga a repetir a transação quando há conflito, e afeta todas as consultas, não só a reserva |
| Trava na tabela inteira de agendamentos | Um barbeiro esperaria pelo outro sem necessidade |

## Consequências

- **Positivas:** a regra 1 fica garantida mesmo com acessos simultâneos, e a mesma solução cobre o cliente, o barbeiro e o bloqueio.
- **Negativas:** só funciona num banco com trava de linha. No SQLite o Django ignora o `select_for_update`, e foi isso que motivou o [ADR 0003](0003-postgresql-no-desenvolvimento-local.md).
- **Verificação:** três testes disparam duas threads reais ao mesmo tempo no PostgreSQL: `test_duas_reservas_simultaneas_do_mesmo_horario`, `test_barbeiro_e_cliente_disputam_o_mesmo_horario` e `test_bloqueio_e_agendamento_ao_mesmo_tempo`. O primeiro e o terceiro foram conferidos **sem a trava** e falharam, gravando os dois lados. O segundo usa a mesma função de reserva (`_reservar`) do primeiro. Com a trava, um dos lados é sempre recusado.

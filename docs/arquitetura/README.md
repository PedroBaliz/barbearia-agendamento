# Arquitetura e Modelagem UML — Sistema Web de Agendamento para Barbearia

> **Artefato referente à Issue #30 (IT1)**, elaborado por Matheus (PR #53). Contempla: Diagrama de Casos de Uso, Diagrama de Classes (Django ORM), Diagrama de Arquitetura, Fluxo de Sequência e Matriz de Rastreabilidade (`RF01`–`RF20`).
> **Base tecnológica:** ADR 0001 (Python 3.12, Django 5.2, Bootstrap 5, PostgreSQL, pytest e GitHub Actions) e ADR 0002 (hospedagem na Vercel com PostgreSQL Neon).
>
> **Atualizado em 01/12/2026 (issue #55)** para refletir o código da release `v1.0.0`:
> - Vercel + Neon no lugar do Railway;
> - CI contra PostgreSQL 16;
> - classes e nomes de campos como estão no código e no [modelo de dados](../modelo-de-dados.md);
> - RF14 e RF15 como `«extend»`;
> - mudanças de escopo de 28/11 e 30/11 (ADRs 0006 a 0008): RF11 retirado, RF15 no painel, RF19 e RF20 novos, RF16 e RF17 no Django Admin.

## Sumário

1. [Premissas de Modelagem e Domínio](#1-premissas-de-modelagem-e-domínio)
2. [Diagrama de Casos de Uso (UML)](#2-diagrama-de-casos-de-uso-uml)
3. [Diagrama de Classes — Django ORM (UML)](#3-diagrama-de-classes--django-orm-uml)
4. [Diagrama de Arquitetura e Fluxo Principal](#4-diagrama-de-arquitetura-e-fluxo-principal)
5. [Tabela de Rastreabilidade (Requisitos × Diagramas)](#5-tabela-de-rastreabilidade-requisitos--diagramas)

---

## 1. Premissas de Modelagem e Domínio

As entidades abaixo são as de `models.py`, com os mesmos nomes de campo do [modelo de dados oficial](../modelo-de-dados.md):

- **Usuário único (`Usuario`):** estende `AbstractUser` **sem** `username`, `first_name` e `last_name`. O login é pelo `email` (único) e o nome fica em `nome`. O campo `papel` vale `cliente`, `barbeiro` ou `admin` (`RF01`–`RF03`). O admin da barbearia é o superusuário, que opera pelo Django Admin ([ADR 0008](../adr/0008-django-admin-como-painel-do-admin.md)).
- **Barbeiro (`Barbeiro`):** perfil `OneToOne` com `Usuario` (`on_delete=CASCADE`), com `especialidade` e `ativo`. **Não tem `nome`**: o nome vem de `usuario.nome`.
  - Desde 30/11, **só o admin cadastra barbeiros** (`RF04`/`RF17`), e a rota pública foi removida (ADR 0008).
  - A remoção é **lógica** (`ativo = False`), e a exclusão fica bloqueada no admin para preservar o histórico.
- **Serviço (`Servico`):** FK para o barbeiro (`PROTECT`), com `nome`, `descricao`, `preco`, `duracao_min` (de 5 a 480) e `ativo` (`RF12`). A vitrine (`RF13`) mostra só os serviços ativos de barbeiros ativos (`Servico.objects.disponiveis()`).
- **Agendamento (`Agendamento`):** guarda `inicio` e `fim` (`inicio + servico.duracao_min`) e `preco`, uma cópia do preço no momento da reserva.
  - **Desde 28/11, nasce `confirmado`** ([ADR 0006](../adr/0006-agendamento-nasce-confirmado.md)). `pendente` e `recusado` continuam aceitos só para o histórico.
  - `cancelado_por` diz quem cancelou: `cliente` ou `barbeiro`.
  - `visto_pelo_barbeiro` alimenta os avisos do painel (`RF15`, `RF20`).
  - O cliente pode ser uma conta (`cliente`, opcional) **ou** só nome e telefone (`cliente_nome`, `cliente_telefone`), quando o barbeiro agenda para quem não tem conta (`RF19`, [ADR 0007](../adr/0007-cliente-sem-conta-no-agendamento.md)).
- **Regras de horário em `agendamentos/services.py`** ([ADR 0005](../adr/0005-regras-de-negocio-em-services.md)): funções Python, não classes. `horarios_livres()` cruza o horário de funcionamento (`RF18`), os bloqueios (`RF10`), os agendamentos ativos e a duração do serviço (`RF12`) numa grade de 15 em 15 minutos.
- **Controle de concorrência** ([ADR 0004](../adr/0004-trava-de-linha-contra-reserva-dupla.md)):
  - a reserva (`_reservar()`) e o bloqueio (`criar_bloqueio()`) rodam em `transaction.atomic` e **travam a linha do barbeiro** (`select_for_update`) antes de conferir a agenda;
  - quem chega segundo espera e encontra o horário ocupado.
- **Notificações:** não há envio de e-mail. O `RF14` (Could) ficou fora, e o `RF15` virou **aviso no painel do barbeiro** (cartão "Novidades").

---

## 2. Diagrama de Casos de Uso (UML)

Representação dos três atores (**Cliente**, **Barbeiro** e **Administrador**) e dos requisitos funcionais entregues na `v1.0.0`, com as relações de inclusão (`«include»`) e extensão (`«extend»`). O `RF11` foi retirado do escopo, e o `RF14` (Could) não foi implementado; os dois aparecem riscados para manter a rastreabilidade.

```mermaid
flowchart LR
    Cliente(["Cliente"])
    Barbeiro(["Barbeiro"])
    Admin(["Administrador"])

    subgraph Sistema["Sistema Web de Agendamento para Barbearia"]
        direction TB

        RF01(["RF01 - Cadastrar-se como cliente"])
        RF02(["RF02 - Login do cliente"])
        RF03(["RF03 - Login do barbeiro"])
        RF04(["RF04 - Cadastrar barbeiro (pelo admin)"])
        RF05(["RF05 - Consultar horarios disponiveis"])
        RF06(["RF06 - Agendar horario"])
        RF07(["RF07 - Cancelar agendamento"])
        RF08(["RF08 - Ver meus agendamentos (proximos e anteriores)"])
        RF09(["RF09 - Ver agenda do dia"])
        RF10(["RF10 - Bloquear horarios"])
        RF11(["~~RF11 - Confirmar ou recusar~~ (fora do escopo)"])
        RF12(["RF12 - Cadastrar servicos"])
        RF13(["RF13 - Ver servicos e precos"])
        RF14(["~~RF14 - E-mail de confirmacao~~ (Could, nao feito)"])
        RF15(["RF15 - Aviso de novo agendamento no painel"])
        RF16(["RF16 - Ver todos os agendamentos"])
        RF17(["RF17 - Cadastrar e desativar barbeiros"])
        RF18(["RF18 - Configurar horario de funcionamento"])
        RF19(["RF19 - Agendar para um cliente"])
        RF20(["RF20 - Cancelar como barbeiro e ver avisos e bloqueios"])
    end

    Cliente --- RF01
    Cliente --- RF02
    Cliente --- RF05
    Cliente --- RF06
    Cliente --- RF07
    Cliente --- RF08
    Cliente --- RF13

    Barbeiro --- RF03
    Barbeiro --- RF09
    Barbeiro --- RF10
    Barbeiro --- RF12
    Barbeiro --- RF19
    Barbeiro --- RF20

    Admin --- RF04
    Admin --- RF16
    Admin --- RF17
    Admin --- RF18

    RF06 -.->|"«include»"| RF05
    RF19 -.->|"«include»"| RF05
    RF05 -.->|"«include»"| RF10
    RF05 -.->|"«include»"| RF18
    RF05 -.->|"«include»"| RF12
    RF14 -.->|"«extend»"| RF06
    RF15 -.->|"«extend»"| RF06
    RF07 -.->|"«extend»"| RF08
    RF15 -.->|"«extend»"| RF09
    RF17 -.->|"«include»"| RF04
```

### Leitura das Relações UML

| Relação | Tipo | Justificativa |
| :--- | :--- | :--- |
| `RF06`, `RF19` $\rightarrow$ `RF05` | `«include»` | Todo agendamento, do cliente ou do barbeiro, exige conferir a disponibilidade do horário. |
| `RF14`, `RF15` $\rightarrow$ `RF06` | `«extend»` | Avisos são comportamentos opcionais que estendem o agendamento. Eram Could; o `RF15` virou aviso no painel, e o `RF14` não foi feito. Antes estavam como `«include»`, o que os tornaria obrigatórios. |
| `RF05` $\rightarrow$ `RF10`, `RF18`, `RF12` | `«include»` | O cálculo de horários livres depende dos bloqueios, do horário de funcionamento e da duração do serviço. |
| `RF07` $\rightarrow$ `RF08` | `«extend»` | O cancelamento é acionado opcionalmente a partir da lista de agendamentos do cliente. |
| `RF15` $\rightarrow$ `RF09` | `«extend»` | Os avisos ("Novidades") aparecem no painel, junto da agenda do dia. |
| `RF17` $\rightarrow$ `RF04` | `«include»` | Gerenciar barbeiros inclui cadastrá-los, e desde 30/11 só o admin faz isso. |

---

## 3. Diagrama de Classes — Django ORM (UML)

Entidades persistentes (`models.py`), enumerações e as funções de regra de negócio (`agendamentos/services.py`), como estão no código da `v1.0.0`.

```mermaid
classDiagram
    direction LR

    class PapelUsuario {
        <<enumeration>>
        CLIENTE
        BARBEIRO
        ADMIN
    }

    class StatusAgendamento {
        <<enumeration>>
        CONFIRMADO
        CANCELADO
        CONCLUIDO
        PENDENTE [historico]
        RECUSADO [historico]
    }

    class CanceladoPor {
        <<enumeration>>
        CLIENTE
        BARBEIRO
    }

    class Usuario {
        <<Model - AbstractUser sem username>>
        +BigAutoField id
        +EmailField email [unico, login]
        +CharField nome
        +CharField telefone
        +CharField papel
        +BooleanField is_active
        +BooleanField is_staff
        +BooleanField is_superuser
        +DateTimeField criado_em
        +barbeiro_ativo() bool
        +eh_cliente() bool
        +eh_admin() bool
        +destino_inicial() str
    }

    class Barbeiro {
        <<Model>>
        +BigAutoField id
        +OneToOneField usuario [CASCADE]
        +CharField especialidade
        +BooleanField ativo
        +disponiveis() QuerySet
    }

    class Servico {
        <<Model>>
        +BigAutoField id
        +ForeignKey barbeiro [PROTECT]
        +CharField nome
        +TextField descricao
        +DecimalField preco
        +PositiveSmallIntegerField duracao_min
        +BooleanField ativo
        +disponiveis() QuerySet
        +duracao_legivel() str
    }

    class Agendamento {
        <<Model>>
        +BigAutoField id
        +ForeignKey cliente [opcional, PROTECT]
        +CharField cliente_nome
        +CharField cliente_telefone
        +ForeignKey barbeiro [PROTECT]
        +ForeignKey servico [PROTECT]
        +DateTimeField inicio
        +DateTimeField fim
        +CharField status
        +CharField cancelado_por
        +BooleanField visto_pelo_barbeiro
        +DecimalField preco
        +DateTimeField criado_em
        +DateTimeField atualizado_em
        +nome_do_cliente() str
        +pode_cancelar(agora) bool
    }

    class BloqueioHorario {
        <<Model>>
        +BigAutoField id
        +ForeignKey barbeiro [CASCADE]
        +DateTimeField inicio
        +DateTimeField fim
        +CharField motivo
    }

    class HorarioFuncionamento {
        <<Model>>
        +BigAutoField id
        +PositiveSmallIntegerField dia_semana [unico]
        +BooleanField aberto
        +TimeField abertura
        +TimeField fechamento
        +intervalo_do_dia(data) tuple
    }

    class services {
        <<modulo agendamentos/services.py>>
        +horarios_livres(barbeiro, servico, data) list
        +criar_agendamento(cliente, servico_id, inicio) Agendamento
        +agendar_pelo_barbeiro(barbeiro, servico_id, inicio, cliente, nome, telefone) Agendamento
        +cancelar_agendamento(cliente, agendamento_id) Agendamento
        +cancelar_pelo_barbeiro(barbeiro, agendamento_id) Agendamento
        +criar_bloqueio(barbeiro, inicio, fim, motivo) BloqueioHorario
        +remover_bloqueio(barbeiro, bloqueio_id) void
        +agenda_do_dia(barbeiro, data) QuerySet
        +bloqueios_do_dia(barbeiro, data) QuerySet
        +avisos_do_barbeiro(barbeiro) QuerySet
        +marcar_como_vistos(barbeiro, ids) int
        -_reservar(servicos, servico_id, inicio, campos) Agendamento
        -_cancelar(agendamento, por) Agendamento
    }

    Usuario --> PapelUsuario : papel
    Agendamento --> StatusAgendamento : status
    Agendamento --> CanceladoPor : cancelado_por

    Barbeiro "0..1" --> "1" Usuario : usuario OneToOne
    Servico "0..*" --> "1" Barbeiro : barbeiro FK
    BloqueioHorario "0..*" --> "1" Barbeiro : barbeiro FK
    Agendamento "0..*" --> "0..1" Usuario : cliente FK
    Agendamento "0..*" --> "1" Barbeiro : barbeiro FK
    Agendamento "0..*" --> "1" Servico : servico FK

    services ..> HorarioFuncionamento : le
    services ..> BloqueioHorario : le e grava
    services ..> Agendamento : le e grava
    services ..> Barbeiro : trava a linha (select_for_update)
```

### Regras de Integridade do Banco de Dados

| Modelo | Regra de Negócio | Implementação Django ORM |
| :--- | :--- | :--- |
| `Usuario` | E-mail único por conta (é o login) | `email = EmailField(unique=True)`, `USERNAME_FIELD = "email"` |
| `Barbeiro` | Um perfil de barbeiro por usuário | `OneToOneField(Usuario, on_delete=CASCADE)` |
| `Servico` | Preço positivo e duração de 5 a 480 minutos | `CheckConstraint` `servico_preco_positivo` e `servico_duracao_entre_5_e_480` |
| `HorarioFuncionamento` | Um registro por dia da semana; dia aberto tem fechamento depois da abertura | `dia_semana` com `unique=True` e `CheckConstraint` `horario_aberto_com_fechamento_depois_da_abertura` |
| `Agendamento` | Horário final posterior ao inicial | `CheckConstraint` `agendamento_fim_depois_do_inicio` |
| `Agendamento` | Todo agendamento tem um cliente com conta **ou** um nome | `CheckConstraint` `agendamento_com_cliente_ou_nome` (ADR 0007) |
| `Agendamento` | Sem sobreposição de horário ativo para o mesmo barbeiro | `_reservar()` em `transaction.atomic` com `select_for_update` no barbeiro (ADR 0004) |
| `Agendamento` | Preservação do histórico | Chaves estrangeiras com `on_delete=PROTECT` e remoção lógica do barbeiro (`ativo=False`) |
| `BloqueioHorario` | Horário final posterior ao inicial; não cruza agendamento ativo | `CheckConstraint` `bloqueio_fim_depois_do_inicio`; `criar_bloqueio()` com a mesma trava da reserva |

### Máquina de Estados (`StatusAgendamento`)

Revisada em 28/11 (ADR 0006): não há mais etapa de confirmação.

| Estado Anterior | Novo Estado | Transição | Ator Responsável |
| :--- | :--- | :--- | :--- |
| *(novo registro)* | `CONFIRMADO` | `criar_agendamento()` / `agendar_pelo_barbeiro()` | Cliente (`RF06`) ou Barbeiro (`RF19`) |
| `CONFIRMADO` | `CANCELADO` (`cancelado_por=cliente`) | `cancelar_agendamento()` | Cliente (`RF07`), só antes de começar |
| `CONFIRMADO` | `CANCELADO` (`cancelado_por=barbeiro`) | `cancelar_pelo_barbeiro()` | Barbeiro (`RF20`), só antes de começar |
| `CONFIRMADO` | `CONCLUIDO` | Encerramento após o atendimento | Admin (Django Admin) |
| `PENDENTE` | — | Não é mais criado; os antigos viraram `CONFIRMADO` na migration `0004` | — |

---

## 4. Diagrama de Arquitetura e Fluxo Principal

Visão de implantação e integração entre camadas: monolito Django 5.2 rodando como função serverless na Vercel, PostgreSQL Neon e pipeline CI/CD no GitHub Actions ([ADR 0002](../adr/0002-hospedagem-vercel.md)).

```mermaid
flowchart TB
    subgraph Cliente_Web["Camada de Apresentacao - Navegador"]
        UI["Templates HTML Django + Bootstrap 5"]
    end

    subgraph Vercel["Vercel - funcao serverless Python"]
        direction TB
        MW["Auth, CSRF e HTTPS - django.contrib.auth e middleware"]
        VIEWS["Views - agendamentos, servicos, contas"]
        SVC["Regras de negocio - agendamentos/services.py"]
        ADMIN["Django Admin - RF16, RF17"]
        ORM["Django ORM - models.py"]
        STATIC["WhiteNoise - arquivos estaticos"]

        MW --> VIEWS
        VIEWS --> SVC
        VIEWS --> ORM
        SVC --> ORM
        ADMIN --> ORM
    end

    subgraph Persistencia["Camada de Persistencia - Neon"]
        PG[("PostgreSQL gerenciado (Neon)")]
    end

    subgraph Dev["Fluxo de Desenvolvimento e CI"]
        direction LR
        DEV["Desenvolvedor"] -->|"push ou PR"| GH["GitHub"]
        GH --> GA["GitHub Actions"]
        GA --> LINT["ruff + checagem de migrations"]
        GA --> PT["pytest + pytest-django + pytest-cov - minimo 60%"]
        PT --> SQ[("PostgreSQL 16 - testes")]
        GA -->|"merge na main"| MIG["Aplica migrations no Neon"]
    end

    UI -->|"HTTPS - requisicao e CSRF token"| MW
    VIEWS -->|"HTML renderizado"| UI
    ORM -->|"SQL"| PG
    MIG -->|"migrate"| PG
    GH -->|"deploy automatico a cada merge; preview a cada PR"| Vercel
```

### Descrição das Camadas

| Camada | Responsabilidade |
| :--- | :--- |
| **Navegador (Templates + Bootstrap 5)** | Interface responsiva renderizada no servidor. Formulários protegidos com `{% csrf_token %}`: vitrine, grade de horários, meus agendamentos, painel do barbeiro e indisponibilidades. |
| **Auth, CSRF e HTTPS** | `django.contrib.auth` gerencia cadastro, login e sessões (`RF01`–`RF03`). Os decoradores `barbeiro_requerido` e `admin_requerido` controlam o acesso por papel. Em produção, HTTPS obrigatório. |
| **Views** | Leem o formulário, chamam as regras de negócio e mostram o resultado: agendar, cancelar, histórico, agenda do dia, agendar para um cliente, bloqueios e avisos. |
| **Regras de negócio (`services.py`)** | Horários livres, reserva com trava de linha, cancelamento, bloqueio e avisos (ADRs 0004 e 0005). |
| **Django Admin** | Painel do administrador (superusuário): todos os agendamentos (`RF16`) e cadastro e desativação de barbeiros (`RF17`), com exclusão bloqueada (ADR 0008). O horário de funcionamento (`RF18`) tem tela própria em `/painel/horario/`. |
| **Django ORM & PostgreSQL** | PostgreSQL nos três ambientes: local (PostgreSQL 18, [ADR 0003](../adr/0003-postgresql-no-desenvolvimento-local.md)), CI (PostgreSQL 16) e produção (Neon). |
| **CI/CD (GitHub Actions + Vercel)** | Cada push ou PR roda ruff, a checagem de migrations e o `pytest`, com cobertura mínima de 60%. A Vercel faz o deploy automático a cada merge na `main`, com uma URL de preview por PR, e o CI aplica as migrations no Neon depois do merge. |

### Fluxo de Sequência: Agendamento com trava de concorrência (`RF05`, `RF06`, `RF15`)

```mermaid
sequenceDiagram
    actor C as Cliente
    participant N as Navegador
    participant V as View agendar
    participant S as services.py
    participant DB as PostgreSQL (Neon)
    actor B as Barbeiro

    C->>N: Escolhe servico e data
    N->>V: GET /agendar/?servico=&data=
    V->>S: horarios_livres(barbeiro, servico, data)
    S->>DB: le funcionamento, bloqueios e agendamentos ativos
    DB-->>S: dados
    S-->>V: inicios livres (grade de 15 min)
    V-->>N: HTML com a grade de horarios
    C->>N: Toca no horario
    N->>V: POST com token CSRF
    V->>S: criar_agendamento(cliente, servico_id, inicio)
    S->>DB: BEGIN; SELECT barbeiro FOR UPDATE (trava a linha)
    S->>DB: confere de novo os horarios livres
    S->>DB: INSERT agendamento CONFIRMADO, visto_pelo_barbeiro=false
    DB-->>S: COMMIT (libera a trava)
    V-->>N: redireciona para Meus agendamentos
    B->>N: Abre o painel
    N->>V: GET /barbeiro/
    V->>S: avisos_do_barbeiro(barbeiro)
    S-->>V: "Novidades: Novo - Ana - Corte"
```

---

## 5. Tabela de Rastreabilidade (Requisitos × Diagramas)

| RF | Issue | Caso de Uso (Seção 2) | Classes / Funções (Seção 3) | Componentes da Arquitetura (Seção 4) |
| :--- | :--- | :--- | :--- | :--- |
| **RF01** Cliente se cadastra | `#1` | `RF01` (Cliente) | `Usuario` (`papel=cliente`) | Templates, Auth/CSRF, Views, ORM |
| **RF02** Cliente faz login | `#2` | `RF02` (Cliente) | `Usuario` | Templates, Auth/CSRF |
| **RF03** Barbeiro faz login | `#3` | `RF03` (Barbeiro) | `Usuario` (`papel=barbeiro`), `Barbeiro` | Templates, Auth/CSRF |
| **RF04** Cadastro de barbeiro (pelo admin) | `#4` | `RF04` (Administrador) | `Barbeiro` (`especialidade`), `Usuario` (`nome`) | Django Admin, ORM |
| **RF05** Ver horários disponíveis | `#5` | `RF05` (Cliente) $\rightarrow$ `«include»` `RF10`, `RF12`, `RF18` | `horarios_livres()`, `HorarioFuncionamento`, `BloqueioHorario`, `Agendamento`, `Servico` | Views, Regras de negócio, ORM |
| **RF06** Agendar horário | `#6` | `RF06` (Cliente) $\rightarrow$ `«include»` `RF05` | `criar_agendamento()`, `_reservar()`, `Agendamento` (`CONFIRMADO`) | Views, Regras de negócio (trava de linha), ORM |
| **RF07** Cancelar agendamento | `#7` | `RF07` (Cliente) $\rightarrow$ `«extend»` `RF08` | `cancelar_agendamento()`, `_cancelar()`, `Agendamento.pode_cancelar` | Views, Regras de negócio, ORM |
| **RF08** Ver agendamentos futuros e passados | `#8` | `RF08` (Cliente) | `Agendamento` (FK `cliente`) | Templates, Views, ORM |
| **RF09** Barbeiro vê agenda do dia | `#9` | `RF09` (Barbeiro) | `agenda_do_dia()`, `Agendamento` | Templates, Views, Regras de negócio |
| **RF10** Barbeiro bloqueia horários | `#10` | `RF10` (Barbeiro) | `criar_bloqueio()`, `remover_bloqueio()`, `BloqueioHorario` | Templates, Views, Regras de negócio (trava de linha) |
| ~~**RF11** Confirmar ou recusar~~ | `#11` | Retirado do escopo (ADR 0006) | — | — |
| **RF12** Barbeiro cadastra serviços | `#12` | `RF12` (Barbeiro) | `Servico` (`nome`, `preco`, `duracao_min`, FK `barbeiro`) | Templates, Views, ORM |
| **RF13** Cliente vê serviços e preços | `#13` | `RF13` (Cliente) | `Servico.objects.disponiveis()` | Templates, Views, ORM |
| ~~**RF14** E-mail de confirmação~~ | `#14` | `«extend»` de `RF06`, não implementado (Could) | — | — |
| **RF15** Aviso de novo agendamento no painel | `#15` | `RF15` `«extend»` `RF06` e `RF09` | `avisos_do_barbeiro()`, `marcar_como_vistos()`, `Agendamento.visto_pelo_barbeiro` | Templates, Views, Regras de negócio |
| **RF16** Admin vê todos os agendamentos | `#16` | `RF16` (Administrador) | `Agendamento` (`AgendamentoAdmin`) | Django Admin, ORM |
| **RF17** Admin cadastra e desativa barbeiros | `#17` | `RF17` (Administrador) $\rightarrow$ `«include»` `RF04` | `Barbeiro` (`ativo`), `Usuario` (`BarbeiroAdmin`) | Django Admin, ORM |
| **RF18** Admin configura horário de funcionamento | `#18` | `RF18` (Administrador) | `HorarioFuncionamento` | Templates (`/painel/horario/`), Views, ORM |
| **RF19** Barbeiro agenda para um cliente | `#67` | `RF19` (Barbeiro) $\rightarrow$ `«include»` `RF05` | `agendar_pelo_barbeiro()`, `_reservar()`, `Agendamento` (`cliente_nome`, `cliente_telefone`) | Templates, Views, Regras de negócio (trava de linha) |
| **RF20** Barbeiro cancela; avisos e bloqueios no painel | `#71` | `RF20` (Barbeiro) | `cancelar_pelo_barbeiro()`, `bloqueios_do_dia()`, `Agendamento.cancelado_por` | Templates, Views, Regras de negócio |

### Cobertura Transversal (Requisitos Não Funcionais)

| Aspecto Arquitetural | Onde está endereçado |
| :--- | :--- |
| **Segurança (autenticação, CSRF, HTTPS e autorização por papel)** | Camada `Auth, CSRF e HTTPS` (Seção 4), campo `Usuario.papel` e decoradores por papel (Seção 3). Agendamento, bloqueio ou serviço de outro usuário responde 404. |
| **Qualidade e cobertura de testes ($\ge 60\%$)** | Pipeline `GitHub Actions` com `pytest-cov` contra **PostgreSQL 16** (Seção 4). Na `v1.0.0`: 283 testes e 98% de cobertura. |
| **Concorrência (sem reserva dupla)** | Trava de linha no barbeiro (ADR 0004), verificada por 3 testes de concorrência real no PostgreSQL. |
| **Mesmo banco nos três ambientes** | PostgreSQL local, no CI e na produção (ADR 0003). As `CheckConstraint` são validadas pelo mesmo motor de produção. |

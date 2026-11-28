from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from contas.models import Barbeiro
from servicos.models import Servico


class HorarioFuncionamento(models.Model):
    """Tabela `horario_funcionamento` do modelo de dados: um registro por dia da semana (RF18)."""

    class DiaSemana(models.IntegerChoices):
        SEGUNDA = 0, "Segunda-feira"
        TERCA = 1, "Terça-feira"
        QUARTA = 2, "Quarta-feira"
        QUINTA = 3, "Quinta-feira"
        SEXTA = 4, "Sexta-feira"
        SABADO = 5, "Sábado"
        DOMINGO = 6, "Domingo"

    dia_semana = models.PositiveSmallIntegerField("dia da semana", choices=DiaSemana.choices, unique=True)
    aberto = models.BooleanField(default=False)
    abertura = models.TimeField(null=True, blank=True)
    fechamento = models.TimeField(null=True, blank=True)

    class Meta:
        db_table = "horario_funcionamento"
        ordering = ["dia_semana"]
        verbose_name = "horário de funcionamento"
        verbose_name_plural = "horários de funcionamento"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(aberto=False)
                | models.Q(abertura__isnull=False, fechamento__isnull=False, fechamento__gt=models.F("abertura")),
                name="horario_aberto_com_fechamento_depois_da_abertura",
            ),
        ]

    def __str__(self):
        if not self.aberto:
            return f"{self.get_dia_semana_display()}: fechado"
        return f"{self.get_dia_semana_display()}: {self.abertura:%H:%M}–{self.fechamento:%H:%M}"

    def clean(self):
        if self.aberto:
            if not self.abertura or not self.fechamento:
                raise ValidationError("Informe a abertura e o fechamento do dia aberto.")
            if self.fechamento <= self.abertura:
                raise ValidationError({"fechamento": "O fechamento precisa ser depois da abertura."})

    @classmethod
    def intervalo_do_dia(cls, data):
        """(abertura, fechamento) da data, ou None se a barbearia não abre nesse dia.

        Dia sem configuração conta como fechado. É a base do cálculo de horários livres (RF05).
        """
        dia = cls.objects.filter(dia_semana=data.weekday(), aberto=True).first()
        return (dia.abertura, dia.fechamento) if dia else None


class Agendamento(models.Model):
    """Tabela `agendamento` do modelo de dados: o registro central do sistema (RF05–RF09)."""

    class Status(models.TextChoices):
        PENDENTE = "pendente", "Pendente"
        CONFIRMADO = "confirmado", "Confirmado"
        RECUSADO = "recusado", "Recusado"
        CANCELADO = "cancelado", "Cancelado"
        CONCLUIDO = "concluido", "Concluído"

    class CanceladoPor(models.TextChoices):
        CLIENTE = "cliente", "Cliente"
        BARBEIRO = "barbeiro", "Barbeiro"

    # Só estes ocupam a agenda do barbeiro (regra 1 do modelo de dados).
    ATIVOS = (Status.PENDENTE, Status.CONFIRMADO)

    # Cliente com conta. Fica vazio quando o barbeiro agenda para alguém sem conta (RF19): aí valem
    # cliente_nome e cliente_telefone.
    cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="agendamentos", null=True, blank=True
    )
    cliente_nome = models.CharField("nome do cliente", max_length=120, blank=True)
    cliente_telefone = models.CharField("telefone do cliente", max_length=20, blank=True)
    barbeiro = models.ForeignKey(Barbeiro, on_delete=models.PROTECT, related_name="agendamentos")
    servico = models.ForeignKey(Servico, on_delete=models.PROTECT, related_name="agendamentos")
    inicio = models.DateTimeField("início")
    fim = models.DateTimeField()
    # Desde 28/11 todo agendamento nasce confirmado (o RF11 saiu do escopo). `pendente` fica só para
    # o histórico; os pendentes antigos viraram confirmados na migration 0004.
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.CONFIRMADO)
    cancelado_por = models.CharField(max_length=10, choices=CanceladoPor.choices, blank=True)
    # RF15/RF20: o barbeiro já viu a última novidade deste agendamento (criado ou cancelado pelo cliente).
    visto_pelo_barbeiro = models.BooleanField(default=False)
    preco = models.DecimalField("preço (R$)", max_digits=8, decimal_places=2)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "agendamento"
        ordering = ["inicio"]
        verbose_name = "agendamento"
        verbose_name_plural = "agendamentos"
        indexes = [models.Index(fields=["barbeiro", "inicio", "fim"], name="agendamento_barbeiro_intervalo")]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(fim__gt=models.F("inicio")), name="agendamento_fim_depois_do_inicio"
            ),
            models.CheckConstraint(
                condition=models.Q(cliente__isnull=False) | ~models.Q(cliente_nome=""),
                name="agendamento_com_cliente_ou_nome",
            ),
        ]

    def __str__(self):
        return f"{self.servico.nome} com {self.barbeiro.usuario.nome} em {timezone.localtime(self.inicio):%d/%m %H:%M}"

    @property
    def nome_do_cliente(self):
        """Nome da conta do cliente ou, sem conta (RF19), o nome informado pelo barbeiro."""
        return self.cliente.nome if self.cliente_id else self.cliente_nome

    def pode_cancelar(self, agora=None):
        """RF07 (regra 5): só agendamento ativo que ainda não começou."""
        return self.status in self.ATIVOS and self.inicio > (agora or timezone.now())


class BloqueioHorario(models.Model):
    """Tabela `bloqueio_horario`: intervalo em que o barbeiro não atende.

    O RF05 respeita os bloqueios; o barbeiro os cadastra em "Minhas indisponibilidades" (RF10).
    """

    barbeiro = models.ForeignKey(Barbeiro, on_delete=models.CASCADE, related_name="bloqueios")
    inicio = models.DateTimeField("início")
    fim = models.DateTimeField()
    motivo = models.CharField(max_length=200, blank=True)

    class Meta:
        db_table = "bloqueio_horario"
        ordering = ["inicio"]
        verbose_name = "bloqueio de horário"
        verbose_name_plural = "bloqueios de horário"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(fim__gt=models.F("inicio")), name="bloqueio_fim_depois_do_inicio"
            ),
        ]

    def __str__(self):
        inicio, fim = timezone.localtime(self.inicio), timezone.localtime(self.fim)
        return f"{self.barbeiro.usuario.nome}: {inicio:%d/%m %H:%M}–{fim:%H:%M}"

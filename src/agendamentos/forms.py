from django import forms

ERRO_FECHAMENTO = "O fechamento precisa ser depois da abertura."
ERRO_OBRIGATORIO = "Obrigatório quando o dia está aberto."


class DiaFuncionamentoForm(forms.Form):
    """RF18: um dia da semana: aberto ou fechado e, se aberto, abertura e fechamento."""

    aberto = forms.BooleanField(label="Aberto", required=False)
    abertura = forms.TimeField(
        label="Abertura", required=False, widget=forms.TimeInput(attrs={"type": "time"}, format="%H:%M")
    )
    fechamento = forms.TimeField(
        label="Fechamento", required=False, widget=forms.TimeInput(attrs={"type": "time"}, format="%H:%M")
    )

    def __init__(self, *args, dia, nome_dia, **kwargs):
        super().__init__(*args, **kwargs)
        self.dia = dia
        self.nome_dia = nome_dia
        for campo in ("abertura", "fechamento"):
            self.fields[campo].error_messages["invalid"] = "Informe um horário, como 09:00."

    def clean(self):
        dados = super().clean()
        if not dados.get("aberto"):
            # Dia fechado não guarda horário: evita lixo e mantém a constraint do banco simples.
            dados["abertura"] = dados["fechamento"] = None
            return dados
        abertura, fechamento = dados.get("abertura"), dados.get("fechamento")
        for campo, valor in (("abertura", abertura), ("fechamento", fechamento)):
            if valor is None and campo not in self.errors:
                self.add_error(campo, ERRO_OBRIGATORIO)
        if abertura and fechamento and fechamento <= abertura:
            self.add_error("fechamento", ERRO_FECHAMENTO)
        return dados


class ClienteDoBarbeiroForm(forms.Form):
    """RF19: para quem o barbeiro está agendando: a conta do cliente (pelo e-mail) ou só nome e telefone."""

    email = forms.EmailField(
        label="E-mail do cliente", required=False, help_text="Se o cliente tem conta. Senão, deixe em branco."
    )
    nome = forms.CharField(label="Nome do cliente", max_length=120, required=False)
    telefone = forms.CharField(label="Telefone (opcional)", max_length=20, required=False)

    def clean(self):
        from contas.models import Usuario  # import local: contas não depende de agendamentos

        dados = super().clean()
        email = dados.get("email")
        dados["cliente"] = None
        if email:
            dados["cliente"] = Usuario.objects.filter(
                email__iexact=email, papel=Usuario.Papel.CLIENTE, is_active=True
            ).first()
            if dados["cliente"] is None:
                self.add_error("email", "Nenhuma conta de cliente com este e-mail. Deixe em branco e use o nome.")
        elif "email" not in self.errors and not (dados.get("nome") or "").strip():
            self.add_error("nome", "Informe o nome do cliente ou o e-mail da conta dele.")
        return dados


def _campo_data_hora(rotulo):
    return forms.DateTimeField(
        label=rotulo,
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
        error_messages={"invalid": "Informe data e hora, como 02/12/2030 09:00."},
    )


class BloqueioForm(forms.Form):
    """RF10: período em que o barbeiro não vai atender."""

    inicio = _campo_data_hora("Início")
    fim = _campo_data_hora("Fim")
    motivo = forms.CharField(label="Motivo (opcional)", max_length=200, required=False)

    def clean(self):
        from django.utils import timezone

        dados = super().clean()
        inicio, fim = dados.get("inicio"), dados.get("fim")
        if inicio and fim:
            if fim <= inicio:
                self.add_error("fim", "O fim precisa ser depois do início.")
            elif fim <= timezone.now():
                self.add_error("fim", "Esse período já passou.")
        return dados

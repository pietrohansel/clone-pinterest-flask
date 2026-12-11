from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, FileField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError
from pinterest.models import Usuario


class FormLogin(FlaskForm):
    email = StringField(
        "E-mail",
        validators=[
            DataRequired(message="Informe seu e-mail"),
            Email(message="E-mail inválido"),
        ],
    )
    senha = PasswordField(
        "Senha", validators=[DataRequired(message="Informe sua senha")]
    )
    botao = SubmitField("Fazer Login")


class FormCriarConta(FlaskForm):
    email = StringField(
        "E-mail",
        validators=[
            DataRequired(message="Informe um e-mail válido"),
            Email(message="Digite um e-mail válido"),
        ],
    )
    username = StringField(
        "Nome de Usuário",
        validators=[DataRequired(message="Informe um nome de usuário")],
    )
    senha = PasswordField(
        "Senha",
        validators=[
            DataRequired(message="Crie uma senha"),
            Length(6, 20, message="A senha deve ter entre 6 e 20 caracteres"),
        ],
    )
    confirmacao_senha = PasswordField(
        "Confirmação de Senha",
        validators=[
            DataRequired(message="Confirme sua senha"),
            EqualTo("senha", message="As senhas devem ser iguais"),
        ],
    )
    botao_confirmacao = SubmitField("Criar Conta")

    def validate_email(self, email):
        usuario = Usuario.query.filter_by(email=email.data).first()
        if usuario:
            # Mensagem neutra de propósito: não confirma se o e-mail já existe.
            # (Enumerar e-mails ainda é possível pelo comportamento da tela;
            # a mitigação completa exige confirmação por e-mail.)
            raise ValidationError(
                "Não foi possível concluir o cadastro com este e-mail. "
                "Se você já tem uma conta, faça login."
            )


class FormFotos(FlaskForm):
    foto = FileField("Foto", validators=[DataRequired(message="Selecione uma imagem")])
    botao = SubmitField("Enviar Foto")

import os
import uuid

from flask import render_template, url_for, redirect, flash, request
from pinterest import app, database, bcrypt
from pinterest.models import Usuario, Foto
from flask_login import login_required, login_user, logout_user, current_user
from pinterest.forms import FormLogin, FormCriarConta, FormFotos
from pinterest.security import (
    imagem_valida,
    limitador_cadastro,
    limitador_login,
)
from werkzeug.utils import secure_filename

# Hash fictício usado quando o e-mail não existe. Serve para o login gastar o
# mesmo tempo verificando a senha nos dois casos e não revelar, por timing,
# quais e-mails estão cadastrados.
_HASH_FICTICIO = bcrypt.generate_password_hash(
    "hash-ficticio-para-tempo-constante"
).decode("utf-8")


@app.route("/", methods=["GET", "POST"])
def homepage():
    form_login = FormLogin()

    if form_login.validate_on_submit():
        chave = f"login:{request.remote_addr}:{form_login.email.data.lower()}"
        bloqueado, restante = limitador_login.bloqueado(chave)

        if bloqueado:
            minutos = max(1, restante // 60)
            flash(
                f"Muitas tentativas de login. Tente novamente em {minutos} minuto(s).",
                "alert-warning",
            )
            return render_template("homepage.html", form=form_login)

        usuario = Usuario.query.filter_by(email=form_login.email.data).first()

        # Verifica a senha mesmo quando o e-mail não existe (contra um hash
        # fictício) para que o tempo de resposta seja o mesmo nos dois casos.
        senha_confere = bcrypt.check_password_hash(
            usuario.senha if usuario else _HASH_FICTICIO,
            form_login.senha.data,
        )

        if usuario and senha_confere:
            limitador_login.limpar(chave)
            login_user(usuario)
            return redirect(url_for("perfil", id_usuario=usuario.id))

        limitador_login.registrar(chave)
        flash("E-mail ou senha incorretos. Tente novamente.", "alert-danger")

    return render_template("homepage.html", form=form_login)


@app.route("/criar-conta", methods=["GET", "POST"])
def criarconta():
    form_criarconta = FormCriarConta()

    if form_criarconta.validate_on_submit():
        chave = f"cadastro:{request.remote_addr}"
        bloqueado, restante = limitador_cadastro.bloqueado(chave)

        if bloqueado:
            minutos = max(1, restante // 60)
            flash(
                f"Muitos cadastros seguidos. Tente novamente em {minutos} minuto(s).",
                "alert-warning",
            )
            return render_template("criarconta.html", form=form_criarconta)

        senha = bcrypt.generate_password_hash(form_criarconta.senha.data).decode("utf-8")

        usuario = Usuario(
            username=form_criarconta.username.data,
            senha=senha,
            email=form_criarconta.email.data,
        )

        database.session.add(usuario)
        database.session.commit()
        limitador_cadastro.registrar(chave)
        login_user(usuario, remember=True)

        return redirect(url_for("perfil", id_usuario=usuario.id))

    return render_template("criarconta.html", form=form_criarconta)


@app.route("/perfil/<int:id_usuario>", methods=["GET", "POST"])
@login_required
def perfil(id_usuario):
    usuario = database.session.get(Usuario, id_usuario)

    if usuario is None:
        flash("Usuário não encontrado.", "alert-warning")
        return redirect(url_for("homepage"))

    form_foto = FormFotos()

    if form_foto.validate_on_submit():
        arquivo = form_foto.foto.data

        if not imagem_valida(arquivo):
            flash(
                "Envie uma imagem válida nos formatos PNG, JPG, GIF ou WEBP.",
                "alert-danger",
            )
            return redirect(url_for("perfil", id_usuario=current_user.id))

        nome_seguro = secure_filename(arquivo.filename or "")
        # Nome único para não sobrescrever fotos com o mesmo nome
        nome_seguro = f"{uuid.uuid4().hex[:8]}-{nome_seguro}"

        pasta = os.path.join(app.root_path, app.config["UPLOAD_FOLDER"])
        os.makedirs(pasta, exist_ok=True)
        arquivo.save(os.path.join(pasta, nome_seguro))

        foto = Foto(imagem=nome_seguro, id_usuario=current_user.id)
        database.session.add(foto)
        database.session.commit()

        flash("Foto enviada com sucesso!", "alert-success")
        return redirect(url_for("perfil", id_usuario=current_user.id))

    return render_template("perfil.html", usuario=usuario, form=form_foto)


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("Você saiu da sua conta.", "alert-info")
    return redirect(url_for("homepage"))


@app.route("/feed")
@login_required
def feed():
    fotos = Foto.query.order_by(Foto.data_criacao.desc()).all()
    return render_template("feed.html", fotos=fotos, form=FormFotos())

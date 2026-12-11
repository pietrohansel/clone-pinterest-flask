import os
import secrets
from datetime import timedelta

from flask import Flask, request, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from flask_wtf.csrf import CSRFProtect


def _carregar_secret_key(instancia):
    """Usa SECRET_KEY do ambiente ou gera/guarda uma chave local fora do código."""
    chave = os.environ.get("SECRET_KEY")
    if chave:
        return chave

    os.makedirs(instancia, exist_ok=True)
    caminho = os.path.join(instancia, "secret_key")
    if os.path.exists(caminho):
        with open(caminho, "r", encoding="utf-8") as arquivo:
            chave = arquivo.read().strip()
        if chave:
            return chave

    chave = secrets.token_hex(32)
    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write(chave)
    os.chmod(caminho, 0o600)
    return chave


app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///comunidade.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = _carregar_secret_key(app.instance_path)
app.config["UPLOAD_FOLDER"] = "static/fotos_posts"
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB por upload

# Cookies de sessão
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["REMEMBER_COOKIE_HTTPONLY"] = True
app.config["REMEMBER_COOKIE_SAMESITE"] = "Lax"
app.config["REMEMBER_COOKIE_DURATION"] = timedelta(days=7)

# Em produção (HTTPS), defina COOKIE_SECURE=1 para marcar os cookies como Secure
if os.environ.get("COOKIE_SECURE", "0") == "1":
    app.config["SESSION_COOKIE_SECURE"] = True
    app.config["REMEMBER_COOKIE_SECURE"] = True

# Garantir que a pasta de upload exista
upload_path = os.path.join(
    os.path.abspath(os.path.dirname(__file__)), app.config["UPLOAD_FOLDER"]
)
os.makedirs(upload_path, exist_ok=True)

# CSP compatível com Bootstrap/Bootstrap Icons via CDN
CSP_PADRAO = (
    "default-src 'self'; "
    "img-src 'self' data: https:; "
    "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
    "script-src 'self' https://cdn.jsdelivr.net; "
    "font-src 'self' data: https://cdn.jsdelivr.net; "
    "connect-src 'self'; "
    "frame-ancestors 'none'; "
    "base-uri 'self'; "
    "form-action 'self'"
)


@app.after_request
def aplicar_headers(resposta):
    resposta.headers.setdefault("X-Content-Type-Options", "nosniff")
    resposta.headers.setdefault("X-Frame-Options", "DENY")
    resposta.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    resposta.headers.setdefault("Content-Security-Policy", CSP_PADRAO)

    # Arquivos enviados por usuários nunca devem executar script/HTML
    if request.path.startswith("/static/fotos_posts/"):
        resposta.headers["Content-Security-Policy"] = "default-src 'none'; sandbox"
        resposta.headers["X-Content-Type-Options"] = "nosniff"

    if app.config.get("SESSION_COOKIE_SECURE"):
        resposta.headers.setdefault(
            "Strict-Transport-Security", "max-age=31536000; includeSubDomains"
        )

    return resposta


@app.errorhandler(413)
def arquivo_muito_grande(_erro):
    return (
        render_template(
            "erro.html",
            codigo=413,
            titulo="Arquivo muito grande",
            mensagem="A imagem enviada excede o limite de 5 MB.",
        ),
        413,
    )


database = SQLAlchemy(app)
bcrypt = Bcrypt(app)
csrf = CSRFProtect(app)
login_manager = LoginManager(app)
login_manager.login_view = "homepage"
login_manager.login_message = "Por favor, faça login para acessar esta página."
login_manager.login_message_category = "alert-info"

from pinterest import routes

# Fake Pinterest

Clone didático do Pinterest feito com **Flask**, **SQLAlchemy/SQLite**, **Flask-Login**, **Flask-WTF** e **Bootstrap 5**.

## Funcionalidades

- Cadastro e login de usuários (senhas com bcrypt)
- Perfil do usuário e upload de fotos
- Feed com as fotos publicadas
- Interface responsiva em Bootstrap

## Screenshots

### Login

<img src="docs/screenshots/login.png" alt="Tela de login" width="600">

### Cadastro

<img src="docs/screenshots/cadastro.png" alt="Tela de cadastro" width="600">

### Feed

<img src="docs/screenshots/feed.png" alt="Feed com fotos" width="800">

### Perfil

<img src="docs/screenshots/perfil.png" alt="Perfil do usuário" width="800">

### Upload de foto

<img src="docs/screenshots/upload.png" alt="Modal de upload de foto" width="700">

### Perfil com foto publicada

<img src="docs/screenshots/perfil-com-foto.png" alt="Perfil com foto publicada" width="800">

## Requisitos

- Python 3.11 ou superior
- Dependências em `requirements.txt`

## Como rodar

```bash
# 1. Crie e ative o ambiente virtual
python -m venv .venv
source .venv/bin/activate        # Linux/macOS
# .venv\Scripts\activate         # Windows

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Crie as tabelas do banco
python criar_banco.py

# 4. Inicie o servidor
python main.py
```

Acesse em <http://127.0.0.1:5000>.

## Variáveis de ambiente

| Variável | Padrão | Descrição |
|---|---|---|
| `SECRET_KEY` | gerada em `instance/secret_key` | Chave de assinatura das sessões. Em produção, defina uma própria. |
| `FLASK_DEBUG` | `0` | Use `1` para ativar o modo debug (apenas em desenvolvimento). |
| `COOKIE_SECURE` | `0` | Use `1` atrás de HTTPS para marcar os cookies como `Secure` e enviar HSTS. |

Exemplo para produção:

```bash
COOKIE_SECURE=1 SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')" \
  python main.py
```

## Estrutura

```
main.py                 # ponto de entrada
criar_banco.py          # cria as tabelas do SQLite
pinterest/
  __init__.py           # configuração do app, cookies e headers de segurança
  models.py             # modelos Usuario e Foto
  forms.py              # formulários (login, cadastro e upload)
  routes.py             # rotas da aplicação
  security.py           # validação de imagens e rate limiting
  templates/            # templates Jinja2
  static/               # CSS e uploads
layout/                 # protótipos de layout em Bootstrap
docs/screenshots/       # imagens usadas na documentação
instance/               # banco e chave local (não versionados)
```

## Segurança

- `SECRET_KEY` fora do código (variável de ambiente ou arquivo local com permissão `600`)
- Validação de upload por extensão **e** assinatura do arquivo (PNG, JPG, GIF, WEBP)
- Limite de 5 MB por upload
- Rate limiting no login e no cadastro
- CSRF ativo em todos os formulários
- Cookies `HttpOnly` e `SameSite=Lax`
- Headers `CSP`, `X-Frame-Options`, `X-Content-Type-Options` e `Referrer-Policy`
- Logout via `POST`
- Mensagens de login genéricas e tempo de resposta constante

## Aviso

Este projeto é um estudo. Antes de publicar em produção, use HTTPS, um servidor WSGI
(gunicorn/waitress), rate limiting distribuído (Redis) e confirmação de e-mail no cadastro.

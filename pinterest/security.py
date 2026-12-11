import threading
import time

EXTENSOES_IMAGEM = {"png", "jpg", "jpeg", "gif", "webp"}


class LimitadorTentativas:
    """Limitador em memória de tentativas (por chave) dentro de uma janela de tempo."""

    def __init__(self, maximo=5, janela_segundos=15 * 60):
        self.maximo = maximo
        self.janela = janela_segundos
        self._registros = {}
        self._lock = threading.Lock()

    def _marcas_validas(self, chave, agora):
        marcas = [t for t in self._registros.get(chave, []) if agora - t < self.janela]
        if marcas:
            self._registros[chave] = marcas
        else:
            self._registros.pop(chave, None)
        return marcas

    def bloqueado(self, chave):
        with self._lock:
            agora = time.time()
            marcas = self._marcas_validas(chave, agora)
            if len(marcas) >= self.maximo:
                restante = int(self.janela - (agora - marcas[0])) + 1
                return True, restante
            return False, 0

    def registrar(self, chave):
        with self._lock:
            agora = time.time()
            marcas = self._marcas_validas(chave, agora)
            marcas.append(agora)
            self._registros[chave] = marcas

    def limpar(self, chave):
        with self._lock:
            self._registros.pop(chave, None)


limitador_login = LimitadorTentativas(maximo=5, janela_segundos=15 * 60)
limitador_cadastro = LimitadorTentativas(maximo=10, janela_segundos=60 * 60)


def _extensao_de(nome):
    if not nome or "." not in nome:
        return ""
    return nome.rsplit(".", 1)[1].lower()


def imagem_valida(arquivo):
    """Valida extensão e assinatura (magic bytes) de uma imagem enviada."""
    extensao = _extensao_de(arquivo.filename or "")
    if extensao not in EXTENSOES_IMAGEM:
        return False

    try:
        cabecalho = arquivo.stream.read(16)
        arquivo.stream.seek(0)
    except Exception:
        return False

    if cabecalho.startswith(b"\xff\xd8\xff"):
        return extensao in {"jpg", "jpeg"}
    if cabecalho.startswith(b"\x89PNG\r\n\x1a\n"):
        return extensao == "png"
    if cabecalho.startswith((b"GIF87a", b"GIF89a")):
        return extensao == "gif"
    if cabecalho[:4] == b"RIFF" and cabecalho[8:12] == b"WEBP":
        return extensao == "webp"
    return False

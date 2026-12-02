# CAMADA: Segurança
# RESPONSABILIDADE: exigir token válido em toda escrita e nas leituras restritas,
#                   antes do Controller. Nega por padrão: rota de escrita nova já
#                   nasce protegida.
# SITUAÇÃO: implementada.
import re
from http import HTTPStatus
from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.security import HTTPBearer
from starlette.responses import Response

from api.controller.api_exception_handler import responder
from api.model.usuario import Usuario
from api.repository.usuario_repository import UsuarioRepository
from api.seguranca.tokens import ler_usuario_id
from api.service.nao_autenticado_exception import NaoAutenticadoException

METODOS_DE_LEITURA = {"GET", "HEAD", "OPTIONS"}
ESCRITAS_PUBLICAS = {"/auth/cadastro", "/auth/login"}
LEITURAS_PROTEGIDAS = re.compile(r"^(/turmas/[^/]+/estatisticas|/usuarios(/[^/]*)?)/?$")
MENSAGEM_SEM_TOKEN = "Token ausente, inválido ou expirado. Faça login."

esquema_bearer = HTTPBearer(auto_error=False)


def proteger_escritas(app: FastAPI) -> None:
    @app.middleware("http")
    async def exigir_token(request: Request, chamar_rota) -> Response:
        if _dispensa_token(request):
            return await chamar_rota(request)
        tipo, _, token = request.headers.get("Authorization", "").partition(" ")
        usuario_id = ler_usuario_id(token) if tipo.lower() == "bearer" else None
        if usuario_id is None:
            return responder(
                HTTPStatus.UNAUTHORIZED,
                MENSAGEM_SEM_TOKEN,
                request,
                cabecalhos={"WWW-Authenticate": "Bearer"},
            )
        request.state.usuario_id = usuario_id
        return await chamar_rota(request)


def _dispensa_token(request: Request) -> bool:
    caminho = request.url.path
    if request.method in METODOS_DE_LEITURA:
        return not LEITURAS_PROTEGIDAS.match(caminho)
    return caminho in ESCRITAS_PUBLICAS


def obter_usuario_logado(
    request: Request,
    repository: Annotated[UsuarioRepository, Depends()],
    _: Annotated[object, Depends(esquema_bearer)],
) -> Usuario:
    usuario = repository.find_by_id(request.state.usuario_id)
    if usuario is None:
        raise NaoAutenticadoException(MENSAGEM_SEM_TOKEN)
    return usuario


UsuarioLogado = Annotated[Usuario, Depends(obter_usuario_logado)]

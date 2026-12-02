# CAMADA: Controller
# RESPONSABILIDADE: receber as requisições de /usuarios, repassar ao UsuarioService
#                   e devolver o DTO com o status certo. Todas exigem login.
# ROTAS ATENDIDAS: GET /usuarios, GET, PUT e DELETE /usuarios/{id}.
# SITUAÇÃO: implementada.
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from api.dto.erro_dto import ErroDTO
from api.dto.pagina_response_dto import PaginaResponseDTO
from api.dto.usuario_filtro_dto import UsuarioFiltroDTO
from api.dto.usuario_response_dto import UsuarioResponseDTO
from api.dto.usuario_update_request_dto import UsuarioUpdateRequestDTO
from api.seguranca.guardiao import UsuarioLogado
from api.service.usuario_service import UsuarioService

router = APIRouter(prefix="/usuarios", tags=["Usuários"])

SEM_TOKEN = {401: {"model": ErroDTO, "description": "Sem token válido"}}


@router.get(
    "",
    summary="Lista as contas de login",
    responses={**SEM_TOKEN, 403: {"model": ErroDTO, "description": "Não é professor"}},
)
def listar(
    filtro: Annotated[UsuarioFiltroDTO, Query()],
    usuario: UsuarioLogado,
    service: Annotated[UsuarioService, Depends()],
) -> PaginaResponseDTO[UsuarioResponseDTO]:
    return service.listar(filtro, usuario)


@router.get(
    "/{id}",
    summary="Busca uma conta pelo id",
    responses={
        **SEM_TOKEN,
        403: {"model": ErroDTO, "description": "Aluno buscando outra conta"},
        404: {"model": ErroDTO, "description": "Usuário não encontrado"},
    },
)
def buscar_por_id(
    id: int,
    usuario: UsuarioLogado,
    service: Annotated[UsuarioService, Depends()],
) -> UsuarioResponseDTO:
    return service.buscar_por_id(id, usuario)


@router.put(
    "/{id}",
    summary="Atualiza a própria conta, com a senha atual",
    responses={
        **SEM_TOKEN,
        400: {"model": ErroDTO, "description": "Campo inválido, senha atual errada ou e-mail em uso"},
        403: {"model": ErroDTO, "description": "Não é o dono da conta"},
        404: {"model": ErroDTO, "description": "Usuário não encontrado"},
    },
)
def atualizar(
    id: int,
    request: UsuarioUpdateRequestDTO,
    usuario: UsuarioLogado,
    service: Annotated[UsuarioService, Depends()],
) -> UsuarioResponseDTO:
    return service.atualizar(id, request, usuario)


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove uma conta de login",
    responses={
        **SEM_TOKEN,
        400: {"model": ErroDTO, "description": "Professor com turmas"},
        403: {"model": ErroDTO, "description": "Sem permissão sobre a conta"},
        404: {"model": ErroDTO, "description": "Usuário não encontrado"},
    },
)
def remover(
    id: int,
    usuario: UsuarioLogado,
    service: Annotated[UsuarioService, Depends()],
) -> None:
    service.remover(id, usuario)

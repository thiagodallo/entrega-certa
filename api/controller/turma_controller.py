# CAMADA: Controller
# RESPONSABILIDADE: receber as requisições de /turmas, repassar ao TurmaService
#                   e devolver o DTO com o status certo.
# ROTAS ATENDIDAS: POST e GET /turmas, GET, PUT e DELETE /turmas/{id}.
# SITUAÇÃO: implementada.
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from api.dto.erro_dto import ErroDTO
from api.dto.pagina_response_dto import PaginaResponseDTO
from api.dto.turma_filtro_dto import TurmaFiltroDTO
from api.dto.turma_request_dto import TurmaRequestDTO
from api.dto.turma_response_dto import TurmaResponseDTO
from api.seguranca.guardiao import UsuarioLogado
from api.service.turma_service import TurmaService

router = APIRouter(prefix="/turmas", tags=["Turmas"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Cadastra uma turma",
    responses={
        400: {"model": ErroDTO, "description": "Campo inválido"},
        401: {"model": ErroDTO, "description": "Sem token válido"},
        403: {"model": ErroDTO, "description": "Não é professor"},
    },
)
def criar(
    request: TurmaRequestDTO,
    usuario: UsuarioLogado,
    service: Annotated[TurmaService, Depends()],
) -> TurmaResponseDTO:
    return service.criar(request, usuario)


@router.get("", summary="Lista as turmas")
def listar(
    filtro: Annotated[TurmaFiltroDTO, Query()],
    service: Annotated[TurmaService, Depends()],
) -> PaginaResponseDTO[TurmaResponseDTO]:
    return service.listar(filtro)


@router.get(
    "/{id}",
    summary="Busca uma turma pelo id",
    responses={404: {"model": ErroDTO, "description": "Turma não encontrada"}},
)
def buscar_por_id(id: int, service: Annotated[TurmaService, Depends()]) -> TurmaResponseDTO:
    return service.buscar_por_id(id)


@router.put(
    "/{id}",
    summary="Atualiza uma turma",
    responses={
        400: {"model": ErroDTO, "description": "Campo inválido"},
        401: {"model": ErroDTO, "description": "Sem token válido"},
        403: {"model": ErroDTO, "description": "Não é o professor da turma"},
        404: {"model": ErroDTO, "description": "Turma não encontrada"},
    },
)
def atualizar(
    id: int,
    request: TurmaRequestDTO,
    usuario: UsuarioLogado,
    service: Annotated[TurmaService, Depends()],
) -> TurmaResponseDTO:
    return service.atualizar(id, request, usuario)


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove uma turma sem alunos e sem atividades",
    responses={
        400: {"model": ErroDTO, "description": "Turma com alunos ou atividades"},
        401: {"model": ErroDTO, "description": "Sem token válido"},
        403: {"model": ErroDTO, "description": "Não é o professor da turma"},
        404: {"model": ErroDTO, "description": "Turma não encontrada"},
    },
)
def remover(
    id: int,
    usuario: UsuarioLogado,
    service: Annotated[TurmaService, Depends()],
) -> None:
    service.remover(id, usuario)

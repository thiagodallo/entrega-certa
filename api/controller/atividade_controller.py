# CAMADA: Controller
# RESPONSABILIDADE: receber as requisições de /atividades, repassar ao
#                   AtividadeService e devolver o DTO com o status certo.
# ROTAS ATENDIDAS: POST e GET /atividades, GET, PUT e DELETE /atividades/{id}.
# SITUAÇÃO: implementada.
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from api.dto.atividade_filtro_dto import AtividadeFiltroDTO
from api.dto.atividade_request_dto import AtividadeRequestDTO
from api.dto.atividade_response_dto import AtividadeResponseDTO
from api.dto.erro_dto import ErroDTO
from api.dto.pagina_response_dto import PaginaResponseDTO
from api.seguranca.guardiao import UsuarioLogado
from api.service.atividade_service import AtividadeService

router = APIRouter(prefix="/atividades", tags=["Atividades"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Cadastra uma atividade para uma turma",
    responses={
        400: {"model": ErroDTO, "description": "Campo inválido"},
        401: {"model": ErroDTO, "description": "Sem token válido"},
        403: {"model": ErroDTO, "description": "Não é o professor da turma"},
        404: {"model": ErroDTO, "description": "Turma não encontrada"},
    },
)
def criar(
    request: AtividadeRequestDTO,
    usuario: UsuarioLogado,
    service: Annotated[AtividadeService, Depends()],
) -> AtividadeResponseDTO:
    return service.criar(request, usuario)


@router.get("", summary="Lista as atividades")
def listar(
    filtro: Annotated[AtividadeFiltroDTO, Query()],
    service: Annotated[AtividadeService, Depends()],
) -> PaginaResponseDTO[AtividadeResponseDTO]:
    return service.listar(filtro)


@router.get(
    "/{id}",
    summary="Busca uma atividade pelo id",
    responses={404: {"model": ErroDTO, "description": "Atividade não encontrada"}},
)
def buscar_por_id(
    id: int, service: Annotated[AtividadeService, Depends()]
) -> AtividadeResponseDTO:
    return service.buscar_por_id(id)


@router.put(
    "/{id}",
    summary="Atualiza uma atividade",
    responses={
        400: {"model": ErroDTO, "description": "Campo inválido ou atividade com entregas"},
        401: {"model": ErroDTO, "description": "Sem token válido"},
        403: {"model": ErroDTO, "description": "Não é o professor da turma"},
        404: {"model": ErroDTO, "description": "Atividade ou turma não encontradas"},
    },
)
def atualizar(
    id: int,
    request: AtividadeRequestDTO,
    usuario: UsuarioLogado,
    service: Annotated[AtividadeService, Depends()],
) -> AtividadeResponseDTO:
    return service.atualizar(id, request, usuario)


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove uma atividade sem entregas",
    responses={
        400: {"model": ErroDTO, "description": "Atividade com entregas"},
        401: {"model": ErroDTO, "description": "Sem token válido"},
        403: {"model": ErroDTO, "description": "Não é o professor da turma"},
        404: {"model": ErroDTO, "description": "Atividade não encontrada"},
    },
)
def remover(
    id: int,
    usuario: UsuarioLogado,
    service: Annotated[AtividadeService, Depends()],
) -> None:
    service.remover(id, usuario)

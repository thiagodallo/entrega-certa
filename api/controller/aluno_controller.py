# CAMADA: Controller
# RESPONSABILIDADE: receber as requisições de /alunos, repassar ao AlunoService
#                   e devolver o DTO com o status certo.
# ROTAS ATENDIDAS: POST e GET /alunos, GET, PUT e DELETE /alunos/{id}.
# SITUAÇÃO: implementada.
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from api.dto.aluno_filtro_dto import AlunoFiltroDTO
from api.dto.aluno_request_dto import AlunoRequestDTO
from api.dto.aluno_response_dto import AlunoResponseDTO
from api.dto.erro_dto import ErroDTO
from api.dto.pagina_response_dto import PaginaResponseDTO
from api.seguranca.guardiao import UsuarioLogado
from api.service.aluno_service import AlunoService

router = APIRouter(prefix="/alunos", tags=["Alunos"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Cadastra um aluno em uma turma",
    responses={
        400: {"model": ErroDTO, "description": "Campo inválido ou e-mail já cadastrado"},
        401: {"model": ErroDTO, "description": "Sem token válido"},
        403: {"model": ErroDTO, "description": "Não é o professor da turma"},
        404: {"model": ErroDTO, "description": "Turma não encontrada"},
    },
)
def criar(
    request: AlunoRequestDTO,
    usuario: UsuarioLogado,
    service: Annotated[AlunoService, Depends()],
) -> AlunoResponseDTO:
    return service.criar(request, usuario)


@router.get("", summary="Lista os alunos")
def listar(
    filtro: Annotated[AlunoFiltroDTO, Query()],
    service: Annotated[AlunoService, Depends()],
) -> PaginaResponseDTO[AlunoResponseDTO]:
    return service.listar(filtro)


@router.get(
    "/{id}",
    summary="Busca um aluno pelo id",
    responses={404: {"model": ErroDTO, "description": "Aluno não encontrado"}},
)
def buscar_por_id(id: int, service: Annotated[AlunoService, Depends()]) -> AlunoResponseDTO:
    return service.buscar_por_id(id)


@router.put(
    "/{id}",
    summary="Atualiza um aluno e o login dele",
    responses={
        400: {"model": ErroDTO, "description": "Campo inválido, e-mail em uso ou turma travada"},
        401: {"model": ErroDTO, "description": "Sem token válido"},
        403: {"model": ErroDTO, "description": "Não é o professor da turma"},
        404: {"model": ErroDTO, "description": "Aluno ou turma não encontrados"},
    },
)
def atualizar(
    id: int,
    request: AlunoRequestDTO,
    usuario: UsuarioLogado,
    service: Annotated[AlunoService, Depends()],
) -> AlunoResponseDTO:
    return service.atualizar(id, request, usuario)


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove um aluno sem entregas, com o login dele",
    responses={
        400: {"model": ErroDTO, "description": "Aluno com entregas"},
        401: {"model": ErroDTO, "description": "Sem token válido"},
        403: {"model": ErroDTO, "description": "Não é o professor da turma"},
        404: {"model": ErroDTO, "description": "Aluno não encontrado"},
    },
)
def remover(
    id: int,
    usuario: UsuarioLogado,
    service: Annotated[AlunoService, Depends()],
) -> None:
    service.remover(id, usuario)

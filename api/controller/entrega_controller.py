# CAMADA: Controller
# RESPONSABILIDADE: receber as requisições de /entregas, repassar ao
#                   EntregaService e devolver o DTO com o status certo. Nenhuma
#                   regra é decidida aqui.
# ROTAS ATENDIDAS: POST e GET /entregas, GET e DELETE /entregas/{id},
#                  PUT /entregas/{id}/reenvio e PUT /entregas/{id}/correcao.
# SITUAÇÃO: implementada.
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from api.dto.entrega_correcao_request_dto import EntregaCorrecaoRequestDTO
from api.dto.entrega_filtro_dto import EntregaFiltroDTO
from api.dto.entrega_reenvio_request_dto import EntregaReenvioRequestDTO
from api.dto.entrega_request_dto import EntregaRequestDTO
from api.dto.entrega_response_dto import EntregaResponseDTO
from api.dto.erro_dto import ErroDTO
from api.dto.pagina_response_dto import PaginaResponseDTO
from api.seguranca.guardiao import UsuarioLogado
from api.service.entrega_service import EntregaService

router = APIRouter(prefix="/entregas", tags=["Entregas"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Registra a entrega de um aluno (R1, R2 e R3)",
    responses={
        400: {"model": ErroDTO, "description": "Campo inválido ou regra R1, R2 ou R3 violada"},
        401: {"model": ErroDTO, "description": "Sem token válido"},
        403: {"model": ErroDTO, "description": "Não é o próprio aluno"},
        404: {"model": ErroDTO, "description": "Atividade ou aluno não encontrado"},
    },
)
def registrar(
    request: EntregaRequestDTO,
    usuario: UsuarioLogado,
    service: Annotated[EntregaService, Depends()],
) -> EntregaResponseDTO:
    return service.registrar(request, usuario)


@router.get("", summary="Lista as entregas")
def listar(
    filtro: Annotated[EntregaFiltroDTO, Query()],
    service: Annotated[EntregaService, Depends()],
) -> PaginaResponseDTO[EntregaResponseDTO]:
    return service.listar(filtro)


@router.get(
    "/{id}",
    summary="Busca uma entrega pelo id",
    responses={404: {"model": ErroDTO, "description": "Entrega não encontrada"}},
)
def buscar_por_id(id: int, service: Annotated[EntregaService, Depends()]) -> EntregaResponseDTO:
    return service.buscar_por_id(id)


@router.put(
    "/{id}/reenvio",
    summary="Troca o link de uma entrega ainda não corrigida (R2 e R3)",
    responses={
        400: {"model": ErroDTO, "description": "Campo inválido ou regra R2 ou R3 violada"},
        401: {"model": ErroDTO, "description": "Sem token válido"},
        403: {"model": ErroDTO, "description": "Não é o próprio aluno"},
        404: {"model": ErroDTO, "description": "Entrega não encontrada"},
    },
)
def reenviar(
    id: int,
    request: EntregaReenvioRequestDTO,
    usuario: UsuarioLogado,
    service: Annotated[EntregaService, Depends()],
) -> EntregaResponseDTO:
    return service.reenviar(id, request, usuario)


@router.put(
    "/{id}/correcao",
    summary="Lança a nota de uma entrega (R4)",
    responses={
        400: {"model": ErroDTO, "description": "Campo inválido ou regra R4 violada"},
        401: {"model": ErroDTO, "description": "Sem token válido"},
        403: {"model": ErroDTO, "description": "Não é o professor da turma"},
        404: {"model": ErroDTO, "description": "Entrega não encontrada"},
    },
)
def corrigir(
    id: int,
    request: EntregaCorrecaoRequestDTO,
    usuario: UsuarioLogado,
    service: Annotated[EntregaService, Depends()],
) -> EntregaResponseDTO:
    return service.corrigir(id, request, usuario)


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove uma entrega ainda não corrigida (R3)",
    responses={
        400: {"model": ErroDTO, "description": "Regra R3 violada"},
        401: {"model": ErroDTO, "description": "Sem token válido"},
        403: {"model": ErroDTO, "description": "Não é o próprio aluno"},
        404: {"model": ErroDTO, "description": "Entrega não encontrada"},
    },
)
def remover(
    id: int,
    usuario: UsuarioLogado,
    service: Annotated[EntregaService, Depends()],
) -> None:
    service.remover(id, usuario)

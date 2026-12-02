# CAMADA: Controller
# RESPONSABILIDADE: receber o pedido de estatísticas e repassar ao EstatisticasService.
# ROTAS ATENDIDAS: GET /turmas/{id}/estatisticas.
# SITUAÇÃO: implementada.
from typing import Annotated

from fastapi import APIRouter, Depends

from api.dto.erro_dto import ErroDTO
from api.dto.estatisticas_response_dto import EstatisticasResponseDTO
from api.seguranca.guardiao import UsuarioLogado
from api.service.estatisticas_service import EstatisticasService

router = APIRouter(prefix="/turmas", tags=["Estatísticas"])


@router.get(
    "/{id}/estatisticas",
    summary="Mostra as entregas no prazo, atrasadas, pendentes e perdidas de uma turma",
    responses={
        401: {"model": ErroDTO, "description": "Sem token válido"},
        403: {"model": ErroDTO, "description": "Não é o professor da turma"},
        404: {"model": ErroDTO, "description": "Turma não encontrada"},
    },
)
def calcular(
    id: int,
    usuario: UsuarioLogado,
    service: Annotated[EstatisticasService, Depends()],
) -> EstatisticasResponseDTO:
    return service.calcular(id, usuario)

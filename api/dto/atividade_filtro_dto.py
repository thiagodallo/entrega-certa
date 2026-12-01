# CAMADA: DTO
# RESPONSABILIDADE: filtros, ordenação e página da listagem de atividades.
# ROTAS ATENDIDAS: GET /atividades.
# SITUAÇÃO: implementada.
from datetime import date

from pydantic import Field

from api.dto.paginacao_dto import IdDeFiltro, PaginacaoDTO, TextoDeFiltro


class AtividadeFiltroDTO(PaginacaoDTO):
    sort: str = Field(default="id,asc", pattern=r"^(id|titulo|prazo|notaMaxima),(asc|desc)$")
    titulo: TextoDeFiltro | None = None
    turma_id: IdDeFiltro | None = None
    prazo_de: date | None = None
    prazo_ate: date | None = None

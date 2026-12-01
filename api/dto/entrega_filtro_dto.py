# CAMADA: DTO
# RESPONSABILIDADE: filtros, ordenação e página da listagem de entregas.
# ROTAS ATENDIDAS: GET /entregas.
# SITUAÇÃO: implementada.
from pydantic import Field

from api.dto.paginacao_dto import IdDeFiltro, PaginacaoDTO


class EntregaFiltroDTO(PaginacaoDTO):
    sort: str = Field(default="id,asc", pattern=r"^(id|entregueEm|nota),(asc|desc)$")
    atividade_id: IdDeFiltro | None = None
    aluno_id: IdDeFiltro | None = None
    turma_id: IdDeFiltro | None = None
    atrasada: bool | None = None
    corrigida: bool | None = None

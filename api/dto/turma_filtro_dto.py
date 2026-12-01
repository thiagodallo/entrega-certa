# CAMADA: DTO
# RESPONSABILIDADE: filtros, ordenação e página da listagem de turmas.
# ROTAS ATENDIDAS: GET /turmas.
# SITUAÇÃO: implementada.
from pydantic import Field

from api.dto.paginacao_dto import IdDeFiltro, PaginacaoDTO, TextoDeFiltro


class TurmaFiltroDTO(PaginacaoDTO):
    sort: str = Field(default="id,asc", pattern=r"^(id|nome|disciplina),(asc|desc)$")
    nome: TextoDeFiltro | None = None
    disciplina: TextoDeFiltro | None = None
    professor_id: IdDeFiltro | None = None
